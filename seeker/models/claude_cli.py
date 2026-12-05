"""The default model: Claude through ``claude -p`` on the user's Claude subscription.

Each request runs one headless Claude Code process with no settings, no MCP servers, no
session file and, unless the request allows web searches, no tools. The answer shape is
given with ``--json-schema``; the process streams JSON events, which are parsed here and
never leave this module: the answer comes back as JSON text, search results as
``SearchResult``s and usage as ``Usage``.

The point of this backend is that it does not bill an API key. Claude Code prefers an API
key over the subscription login whenever one reaches it, so the credential variables are
removed from the child's environment, and the first event the process emits is checked:
if it reports any API key source, the process is stopped before its model request is sent.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import tempfile
import threading
from collections.abc import Iterator
from pathlib import Path

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_validator,
)

from seeker.models.base import (
    LanguageModel,
    ModelCallFailed,
    ModelReply,
    ModelRequest,
    SearchResult,
)
from seeker.ontology import SearchError, Usage

WEB_SEARCH = "WebSearch"
SUBSCRIPTION = "none"
SEARCH_FAILED = "search_failed"
SEARCH_LIMIT = "max_uses_exceeded"
STDERR_TAIL = 2000
TURNS_BEYOND_SEARCHES = 4
MAX_OUTPUT_ENV = "CLAUDE_CODE_MAX_OUTPUT_TOKENS"
SCRUBBED_ENV = (
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
)


class ApiKeyInUse(ModelCallFailed):
    """``claude -p`` would bill an API key instead of the subscription login."""

    def __init__(self, source: str) -> None:
        super().__init__(
            f"claude -p would bill an API key (source: {source}), so the call was stopped before it was sent. "
            "Seeker runs on your Claude subscription: sign in with `claude` then /login using your "
            "Claude account, or set CLAUDE_CODE_OAUTH_TOKEN from `claude setup-token` in .env. "
            "To bill the API key on purpose, set model_backend: api in seeker.yaml."
        )


# -- the stream-json edge -----------------------------------------------------------------
# Claude Code's event stream, parsed leniently: every field is optional and unknown fields are
# ignored, so a new CLI version adding fields never breaks a run. Plain JSON-like structures
# exist only here, at the CLI edge, as ``modelUsage`` (keyed by model id) and the answer.


class _Edge(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, populate_by_name=True)


class CliHit(_Edge):
    """One page a WebSearch returned."""

    url: str = ""
    title: str = ""


class CliSearchFailure(_Edge):
    """A search block whose content is an error object rather than a list of pages."""

    error_code: str = "unknown"


class CliSearchBlock(_Edge):
    """One server search inside a WebSearch call."""

    content: list[CliHit] | CliSearchFailure | str = ""


class CliSearchOutcome(_Edge):
    """A WebSearch tool's structured result: the query and its search blocks, which may be
    interleaved with plain text."""

    query: str = ""
    results: tuple[CliSearchBlock | str, ...] = ()


class CliText(_Edge):
    text: str = ""


class CliBlock(_Edge):
    """A content block of an assistant or user message."""

    type: str = ""
    id: str = ""
    name: str = ""
    tool_use_id: str = ""
    is_error: bool = False
    content: str | tuple[CliText, ...] | None = None

    @property
    def text(self) -> str:
        if isinstance(self.content, str):
            return self.content
        return "".join(part.text for part in self.content or ())


class CliMessage(_Edge):
    content: tuple[CliBlock, ...] | str = ()

    @property
    def blocks(self) -> tuple[CliBlock, ...]:
        return () if isinstance(self.content, str) else self.content


class CliModelUsage(_Edge):
    """One model's totals for the whole process, including calls made inside its tools."""

    input_tokens: int | None = Field(default=0, alias="inputTokens")
    output_tokens: int | None = Field(default=0, alias="outputTokens")
    cache_read_tokens: int | None = Field(default=0, alias="cacheReadInputTokens")
    cache_write_tokens: int | None = Field(default=0, alias="cacheCreationInputTokens")
    web_search_requests: int | None = Field(default=0, alias="webSearchRequests")

    def usage(self) -> Usage:
        return Usage(
            input_tokens=self.input_tokens or 0,
            output_tokens=self.output_tokens or 0,
            cache_read_tokens=self.cache_read_tokens or 0,
            cache_write_tokens=self.cache_write_tokens or 0,
            web_search_requests=self.web_search_requests or 0,
        )


class CliServerTools(_Edge):
    web_search_requests: int | None = 0


class CliTokens(_Edge):
    """The result event's ``usage``: the main conversation only, used when ``modelUsage`` is absent."""

    input_tokens: int | None = 0
    output_tokens: int | None = 0
    cache_read_input_tokens: int | None = 0
    cache_creation_input_tokens: int | None = 0
    server_tool_use: CliServerTools | None = None

    def usage(self) -> Usage:
        searches = self.server_tool_use.web_search_requests if self.server_tool_use is not None else 0
        return Usage(
            input_tokens=self.input_tokens or 0,
            output_tokens=self.output_tokens or 0,
            cache_read_tokens=self.cache_read_input_tokens or 0,
            cache_write_tokens=self.cache_creation_input_tokens or 0,
            web_search_requests=searches or 0,
        )


class CliEvent(_Edge):
    """One line of ``--output-format stream-json``."""

    type: str = ""
    subtype: str = ""
    api_key_source: str | None = Field(default=None, alias="apiKeySource")
    message: CliMessage | None = None
    tool_use_result: CliSearchOutcome | str | None = None
    is_error: bool = False
    result: str | None = ""
    errors: tuple[JsonValue, ...] = ()
    structured_output: JsonValue = None
    stop_reason: str | None = None
    terminal_reason: str = ""
    usage: CliTokens | None = None
    model_usage: tuple[CliModelUsage, ...] = Field(default=(), alias="modelUsage")

    @field_validator("model_usage", mode="before")
    @classmethod
    def _per_model(cls, value: object) -> object:
        """``modelUsage`` is keyed by model id; only the entries matter, since they are summed."""
        return tuple(value.values()) if isinstance(value, dict) else value

    @property
    def is_init(self) -> bool:
        return self.type == "system" and self.subtype == "init"

    @property
    def is_result(self) -> bool:
        return self.type == "result"

    def total_usage(self) -> Usage:
        if self.model_usage:
            return Usage.total(tuple(entry.usage() for entry in self.model_usage))
        return self.usage.usage() if self.usage is not None else Usage.zero()

    def answer_json(self) -> str:
        """The structured answer as JSON text; the final text when the CLI gave no structured output."""
        if self.structured_output is not None:
            return json.dumps(self.structured_output, ensure_ascii=False)
        return (self.result or "").strip()

    def failure(self) -> str:
        detail = "; ".join(str(error) for error in self.errors) or self.result or self.terminal_reason or "no detail"
        return f"{self.subtype or 'error'}: {detail}"[:STDERR_TAIL]


class CliTranscript(BaseModel):
    """What one process said, gathered from its events in order."""

    model_config = ConfigDict(frozen=True)

    searches: tuple[str, ...] = Field(default=(), description="Tool-use ids of the WebSearch calls.")
    results: tuple[SearchResult, ...] = ()
    errors: tuple[SearchError, ...] = ()
    final: CliEvent | None = None

    def take(self, event: CliEvent) -> CliTranscript:
        if event.is_result:
            return self.model_copy(update={"final": event})
        blocks = event.message.blocks if event.message is not None else ()
        if event.type == "assistant":
            ids = tuple(block.id for block in blocks if block.type == "tool_use" and block.name == WEB_SEARCH)
            return self.model_copy(update={"searches": self.searches + ids})
        if event.type != "user":
            return self
        searched = [block for block in blocks if block.type == "tool_result" and block.tool_use_id in self.searches]
        if not searched:
            return self
        results, errors = list(self.results), list(self.errors)
        for block in searched:
            if block.is_error:
                message = block.text.strip() or SEARCH_FAILED
                code = SEARCH_LIMIT if SEARCH_LIMIT in message else SEARCH_FAILED
                errors.append(SearchError(error_code=code, error_message=message))
        if isinstance(event.tool_use_result, CliSearchOutcome):
            for search in event.tool_use_result.results:
                if isinstance(search, str):
                    continue
                if isinstance(search.content, CliSearchFailure):
                    code = search.content.error_code
                    errors.append(SearchError(error_code=code, error_message=code))
                elif isinstance(search.content, list):
                    for hit in search.content:
                        try:
                            results.append(SearchResult(url=hit.url, title=hit.title))
                        except ValidationError:
                            continue
        return self.model_copy(update={"results": tuple(results), "errors": tuple(errors)})


# -- the process ------------------------------------------------------------------------


class ClaudeCli:
    """Runs ``claude`` with a given argument list and streams its stdout lines.

    The child's environment is this process's, minus every variable that would route the call
    to an API key or another provider, plus ``extra``. It runs in an empty temporary folder so
    no project CLAUDE.md is picked up. Tests substitute a fake with the same ``lines`` method."""

    def __init__(self, binary: Path, timeout_seconds: int = 1800, oauth_token: str | None = None) -> None:
        self.binary = binary
        self.timeout_seconds = timeout_seconds
        self.oauth_token = oauth_token

    def environment(self, extra: tuple[tuple[str, str], ...]) -> tuple[tuple[str, str], ...]:
        """The child's variables as name/value pairs; a later pair wins over an earlier one."""
        kept = tuple((name, value) for name, value in os.environ.items() if name not in SCRUBBED_ENV)
        token = (
            (("CLAUDE_CODE_OAUTH_TOKEN", self.oauth_token),)
            if self.oauth_token and "CLAUDE_CODE_OAUTH_TOKEN" not in os.environ
            else ()
        )
        return kept + token + extra

    def lines(self, arguments: tuple[str, ...], stdin: str, extra_env: tuple[tuple[str, str], ...]) -> Iterator[str]:
        """Yield the process's stdout lines. Closing the iterator early kills the process. A
        non-zero exit, a timeout or a missing binary raises ModelCallFailed after the last line."""
        with tempfile.TemporaryDirectory(prefix="seeker-claude-") as neutral, tempfile.TemporaryFile("w+") as stderr:
            try:
                process = subprocess.Popen(
                    [str(self.binary), *arguments],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=stderr,
                    text=True,
                    encoding="utf-8",
                    cwd=neutral,
                    env=dict(self.environment(extra_env)),
                )
            except OSError as exc:
                raise ModelCallFailed(f"cannot run {self.binary}: {exc.strerror or exc}") from exc
            stopped = threading.Event()

            def stop() -> None:
                stopped.set()
                process.kill()

            timer = threading.Timer(self.timeout_seconds, stop)
            timer.start()
            try:
                try:
                    process.stdin.write(stdin)
                    process.stdin.close()
                except BrokenPipeError:
                    pass
                yield from process.stdout
                code = process.wait()
            finally:
                timer.cancel()
                if process.poll() is None:
                    process.kill()
                    process.wait()
            if stopped.is_set():
                raise ModelCallFailed(f"claude -p was stopped after {self.timeout_seconds} s")
            if code != 0:
                stderr.seek(0)
                tail = stderr.read()[-STDERR_TAIL:].strip()
                raise ModelCallFailed(f"claude -p exited with status {code}: {tail or 'no output on stderr'}")


class ClaudeCliModel(LanguageModel):
    """Answers a ModelRequest with one ``claude -p`` process on the subscription login.

    The system prompt goes in a file, the user prompt on stdin, the answer shape as
    ``--json-schema``. Effort maps to ``--effort`` and the output token limit to
    ``CLAUDE_CODE_MAX_OUTPUT_TOKENS``. A request that allows searches gets Claude Code's
    WebSearch tool, capped at ``max_searches`` calls by a PreToolUse hook that refuses the next
    one (recorded as a ``max_uses_exceeded`` SearchError, as the API reports it). Claude Code
    picks its own search tool version, so ``search_tool`` only says whether to search. A retry sends the
    rejected answer and the feedback after the prompt in the same message, since each process
    starts a fresh conversation. Usage is the process's total across every model it called,
    web searches included."""

    def __init__(self, cli: ClaudeCli) -> None:
        self.cli = cli

    def reply(self, request: ModelRequest) -> ModelReply:
        with tempfile.TemporaryDirectory(prefix="seeker-call-") as folder:
            transcript = self._run(request, Path(folder))
        final = transcript.final
        if final is None:
            raise ModelCallFailed(f"claude -p ended without a result for {request.output.name}")
        if final.is_error or final.subtype != "success":
            raise ModelCallFailed(f"no usable answer for {request.output.name} ({final.failure()})")
        text = final.answer_json()
        if not text:
            raise ModelCallFailed(f"model returned no answer for {request.output.name} ({final.terminal_reason})")
        return ModelReply(
            output_json=text,
            usage=final.total_usage(),
            stop_reason="end_turn",
            search_results=transcript.results,
            search_errors=transcript.errors if request.max_searches else (),
        )

    def _run(self, request: ModelRequest, folder: Path) -> CliTranscript:
        transcript = CliTranscript()
        stream = self.cli.lines(self.arguments(request, folder), self.prompt(request), self.environment(request))
        try:
            for line in stream:
                event = self._event(line)
                if event is None:
                    continue
                if event.is_init and event.api_key_source not in (None, SUBSCRIPTION):
                    raise ApiKeyInUse(event.api_key_source)
                transcript = transcript.take(event)
        except ModelCallFailed as exc:
            final = transcript.final
            if final is not None and (final.is_error or final.subtype != "success") and not isinstance(exc, ApiKeyInUse):
                raise ModelCallFailed(f"no usable answer for {request.output.name} ({final.failure()})") from exc
            raise
        finally:
            close = getattr(stream, "close", None)
            if close is not None:
                close()
        return transcript

    @staticmethod
    def _event(line: str) -> CliEvent | None:
        """The parsed event; None for a line that isn't one. A result event that can't be read
        is an error, since it holds the answer."""
        line = line.strip()
        if not line.startswith("{"):
            return None
        try:
            return CliEvent.model_validate_json(line)
        except ValidationError as exc:
            if '"type":"result"' in line.replace(" ", ""):
                raise ModelCallFailed(f"unreadable claude -p result: {exc.errors()[0]['msg']}") from exc
            return None

    @staticmethod
    def search_cap(limit: int, counter: Path) -> str:
        """``--settings`` JSON with a PreToolUse hook that counts WebSearch calls in ``counter`` and
        refuses each one past ``limit``; the refusal reaches the model as the tool's error."""
        count = shlex.quote(str(counter))
        refusal = shlex.quote(
            f"Search limit reached ({SEARCH_LIMIT}): at most {limit} web searches. Answer from the results you have."
        )
        command = (
            f"n=$(cat {count} 2>/dev/null || echo 0); n=$((n+1)); echo $n > {count}; "
            f"if [ $n -gt {limit} ]; then echo {refusal} >&2; exit 2; fi"
        )
        hook = {"matcher": WEB_SEARCH, "hooks": [{"type": "command", "command": command}]}
        return json.dumps({"hooks": {"PreToolUse": [hook]}})

    @classmethod
    def arguments(cls, request: ModelRequest, folder: Path) -> tuple[str, ...]:
        """The CLI arguments. Writes the system prompt into ``folder``, which also holds the
        search counter, so it must outlive the call."""
        system_file = folder / "system.md"
        system_file.write_text(request.system, encoding="utf-8")
        tools: tuple[str, ...] = ("--tools", "")
        turns = TURNS_BEYOND_SEARCHES
        if request.max_searches:
            tools = (
                "--tools", WEB_SEARCH,
                "--allowedTools", WEB_SEARCH,
                "--settings", cls.search_cap(request.max_searches, folder / "searches"),
            )  # fmt: skip
            turns += request.max_searches
        return (
            "-p",
            "--output-format", "stream-json",
            "--verbose",
            "--model", str(request.model),
            "--effort", request.effort.value,
            "--system-prompt-file", str(system_file),
            "--json-schema", request.output.json_schema_text,
            *tools,
            "--max-turns", str(turns),
            "--strict-mcp-config",
            "--setting-sources", "",
            "--no-session-persistence",
        )  # fmt: skip

    @staticmethod
    def prompt(request: ModelRequest) -> str:
        """The single user message. On a retry, the rejected answer and the feedback follow the prompt."""
        if request.retry is None:
            return request.prompt
        return (
            f"{request.prompt}\n\n"
            f"Your previous answer was:\n\n{request.retry.previous_output}\n\n"
            f"{request.retry.feedback}"
        )

    @staticmethod
    def environment(request: ModelRequest) -> tuple[tuple[str, str], ...]:
        return ((MAX_OUTPUT_ENV, str(request.max_tokens)),)
