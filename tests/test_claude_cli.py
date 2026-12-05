"""The claude -p backend: ClaudeCliModel against a fake CLI, ClaudeCli's environment, and config."""

import json
import os
import stat
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest

from seeker.config import (
    ClaudeNotExecutable,
    ClaudeNotFound,
    MissingApiKey,
    ModelBackend,
    SeekerConfig,
)
from seeker.models import (
    AnthropicModel,
    ApiKeyInUse,
    ClaudeCli,
    ClaudeCliModel,
    ModelCallFailed,
    RetryContext,
)
from seeker.models.claude_cli import SCRUBBED_ENV
from seeker.ontology import Usage
from tests.test_models import request

INIT = {"type": "system", "subtype": "init", "apiKeySource": "none", "model": "claude-haiku-5-5"}


def result(answer: object = None, **overrides: object) -> dict:
    event = {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": json.dumps(answer if answer is not None else {"statement": "ünïcode ok"}),
        "structured_output": answer if answer is not None else {"statement": "ünïcode ok"},
        "stop_reason": "tool_use",
        "terminal_reason": "completed",
        "usage": {"input_tokens": 4, "output_tokens": 233, "cache_read_input_tokens": 2225,
                  "cache_creation_input_tokens": 3962, "server_tool_use": {"web_search_requests": 0}},
        "modelUsage": {
            "claude-haiku-5-5": {"inputTokens": 13927, "outputTokens": 769, "cacheReadInputTokens": 2225,
                                 "cacheCreationInputTokens": 3962, "webSearchRequests": 1, "costUSD": 0.0126},
        },
    }
    event.update(overrides)
    return event


def search_events(tool_id: str = "toolu_1", *urls: str, error: bool = False) -> list[dict]:
    use = {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": tool_id, "name": "WebSearch", "input": {"query": "zoetrope"}},
    ]}}
    if error:
        outcome: object = "Error: search unavailable"
        block = {"type": "tool_result", "tool_use_id": tool_id, "is_error": True, "content": "search unavailable"}
    else:
        outcome = {"query": "zoetrope", "results": [
            "Some commentary between searches.",
            {"tool_use_id": "srvtoolu_1", "content": [{"title": f"Page {i}", "url": url} for i, url in enumerate(urls)]},
            {"tool_use_id": "srvtoolu_2", "content": {"type": "web_search_tool_result_error", "error_code": "max_uses_exceeded"}},
        ]}
        block = {"type": "tool_result", "tool_use_id": tool_id, "content": "Web search results for query: ..."}
    return [use, {"type": "user", "message": {"content": [block]}, "tool_use_result": outcome}]


class FakeCli(ClaudeCli):
    """Replays canned stream-json events and records what it was asked."""

    def __init__(self, events: list[object], failure: ModelCallFailed | None = None) -> None:
        super().__init__(Path("/fake/claude"))
        self.events, self.failure = events, failure
        self.calls: list[tuple[tuple[str, ...], str, tuple[tuple[str, str], ...]]] = []
        self.system_texts: list[str] = []
        self.read = 0

    def lines(self, arguments: tuple[str, ...], stdin: str, extra_env: tuple[tuple[str, str], ...]) -> Iterator[str]:
        self.calls.append((arguments, stdin, extra_env))
        system_file = Path(arguments[arguments.index("--system-prompt-file") + 1])
        self.system_texts.append(system_file.read_text(encoding="utf-8"))
        for event in self.events:
            self.read += 1
            yield (event if isinstance(event, str) else json.dumps(event)) + "\n"
        if self.failure is not None:
            raise self.failure


def argument(arguments: tuple[str, ...], flag: str) -> str:
    return arguments[arguments.index(flag) + 1]


def test_request_shape_and_reply_mapping() -> None:
    cli = FakeCli([INIT, "not json at all", result()])
    reply = ClaudeCliModel(cli).reply(request())
    arguments, stdin, extra = cli.calls[0]
    assert arguments[0] == "-p"
    assert argument(arguments, "--output-format") == "stream-json"
    assert argument(arguments, "--model") == "claude-haiku-5-5"
    assert argument(arguments, "--effort") == "low"
    assert json.loads(argument(arguments, "--json-schema"))["additionalProperties"] is False
    assert argument(arguments, "--tools") == ""
    assert "--allowedTools" not in arguments and "--settings" not in arguments
    assert argument(arguments, "--setting-sources") == ""
    assert {"--strict-mcp-config", "--no-session-persistence", "--verbose"} <= set(arguments)
    assert "--bare" not in arguments  # --bare only authenticates with an API key
    assert cli.system_texts == ["You are a test."]
    assert stdin == "Say something."
    assert extra == (("CLAUDE_CODE_MAX_OUTPUT_TOKENS", "100"),)
    assert json.loads(reply.output_json) == {"statement": "ünïcode ok"}
    assert "ünïcode" in reply.output_json
    assert reply.usage == Usage(
        input_tokens=13927, output_tokens=769, cache_read_tokens=2225, cache_write_tokens=3962, web_search_requests=1
    )
    assert reply.search_results == () and reply.search_errors == ()


def test_usage_sums_every_model_and_falls_back_to_main_usage() -> None:
    two = result(modelUsage={
        "claude-opus-5-5": {"inputTokens": 100, "outputTokens": 50},
        "claude-haiku-5-5": {"inputTokens": 10, "outputTokens": 5, "webSearchRequests": 2},
    })
    assert ClaudeCliModel(FakeCli([INIT, two])).reply(request()).usage == Usage(
        input_tokens=110, output_tokens=55, cache_read_tokens=0, cache_write_tokens=0, web_search_requests=2
    )
    bare = result(modelUsage={})
    assert ClaudeCliModel(FakeCli([INIT, bare])).reply(request()).usage == Usage(
        input_tokens=4, output_tokens=233, cache_read_tokens=2225, cache_write_tokens=3962
    )


def test_null_token_counts_read_as_zero() -> None:
    event = result(modelUsage={"claude-haiku-5-5": {"inputTokens": 5, "outputTokens": 2, "cacheCreationInputTokens": None}})
    assert ClaudeCliModel(FakeCli([INIT, event])).reply(request()).usage.cache_write_tokens == 0


def test_answer_falls_back_to_result_text() -> None:
    event = result(structured_output=None, result='  {"statement": "from text"}  ')
    assert json.loads(ClaudeCliModel(FakeCli([INIT, event])).reply(request()).output_json) == {"statement": "from text"}


def test_retry_is_folded_into_one_message() -> None:
    cli = FakeCli([INIT, result()])
    retry = RetryContext(previous_output='{"statement": "a. b."}', feedback="two sentences")
    ClaudeCliModel(cli).reply(request(retry=retry))
    stdin = cli.calls[0][1]
    assert stdin.startswith("Say something.\n\n")
    assert stdin.index('{"statement": "a. b."}') < stdin.index("two sentences")


def test_searching_offers_web_search_and_collects_results_and_errors() -> None:
    cli = FakeCli([INIT, *search_events("toolu_1", "https://en.wikipedia.org/wiki/Zoetrope", "not a url"),
                   *search_events("toolu_2", error=True), result()])
    reply = ClaudeCliModel(cli).reply(request(max_searches=3))
    arguments = cli.calls[0][0]
    assert argument(arguments, "--tools") == "WebSearch"
    assert argument(arguments, "--allowedTools") == "WebSearch"
    assert argument(arguments, "--max-turns") == "7"
    hook = json.loads(argument(arguments, "--settings"))["hooks"]["PreToolUse"][0]
    assert hook["matcher"] == "WebSearch" and "-gt 3" in hook["hooks"][0]["command"]
    assert reply.result_urls == frozenset({"https://en.wikipedia.org/wiki/Zoetrope"})
    assert reply.search_results[0].title == "Page 0"
    assert [(e.error_code, e.error_message) for e in reply.search_errors] == [
        ("max_uses_exceeded", "max_uses_exceeded"),
        ("search_failed", "search unavailable"),
    ]


def test_the_search_cap_hook_refuses_past_the_limit(tmp_path: Path) -> None:
    command = json.loads(ClaudeCliModel.search_cap(2, tmp_path / "it's searches"))["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    runs = [subprocess.run(["/bin/sh", "-c", command], capture_output=True, text=True, check=False) for _ in range(3)]
    assert [run.returncode for run in runs] == [0, 0, 2]
    assert "max_uses_exceeded" in runs[2].stderr and "at most 2" in runs[2].stderr


def test_a_refused_search_is_a_max_uses_error() -> None:
    events = search_events("toolu_1", "https://en.wikipedia.org/wiki/Zoetrope")[:1] + [
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "toolu_1", "is_error": True,
            "content": "PreToolUse:WebSearch hook error: Search limit reached (max_uses_exceeded): at most 1"}]}},
    ]
    reply = ClaudeCliModel(FakeCli([INIT, *events, result()])).reply(request(max_searches=1))
    assert [e.error_code for e in reply.search_errors] == ["max_uses_exceeded"]


def test_results_of_other_tools_are_ignored() -> None:
    other = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "toolu_9", "name": "StructuredOutput"}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "toolu_9", "is_error": True,
                                                    "content": [{"type": "text", "text": "schema mismatch"}]}]},
         "tool_use_result": "Output does not match the schema"},
    ]
    reply = ClaudeCliModel(FakeCli([INIT, *other, result()])).reply(request(max_searches=1))
    assert reply.search_errors == () and reply.search_results == ()


@pytest.mark.parametrize("source", ["ANTHROPIC_API_KEY", "apiKeyHelper", "/login managed key"])
def test_an_api_key_stops_the_call_before_it_is_sent(source: str) -> None:
    cli = FakeCli([{**INIT, "apiKeySource": source}, result()])
    with pytest.raises(ApiKeyInUse, match=source):
        ClaudeCliModel(cli).reply(request())
    assert cli.read == 1  # nothing after the init event was read


@pytest.mark.parametrize(
    ("final", "match"),
    [
        (result(subtype="error_max_turns", is_error=True, result="", errors=["reached max turns"]), "error_max_turns: reached max turns"),
        (result(is_error=True, result="API Error: overloaded"), "overloaded"),
        (result(structured_output=None, result="   "), "no answer"),
    ],
)
def test_unusable_results_fail(final: dict, match: str) -> None:
    with pytest.raises(ModelCallFailed, match=match):
        ClaudeCliModel(FakeCli([INIT, final])).reply(request())


def test_no_result_and_process_failures_fail() -> None:
    with pytest.raises(ModelCallFailed, match="without a result"):
        ClaudeCliModel(FakeCli([INIT])).reply(request())
    with pytest.raises(ModelCallFailed, match="exited with status 1"):
        ClaudeCliModel(FakeCli([INIT], ModelCallFailed("claude -p exited with status 1: boom"))).reply(request())
    error = result(is_error=True, subtype="error_during_execution", result="Credit balance is too low")
    with pytest.raises(ModelCallFailed, match="Credit balance"):
        ClaudeCliModel(FakeCli([INIT, error], ModelCallFailed("exited with status 1"))).reply(request())


# --- the real process, with a stand-in executable ------------------------------------------


def stand_in(tmp_path: Path, body: str) -> Path:
    script = tmp_path / "claude"
    script.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script


def test_cli_scrubs_api_credentials_and_runs_outside_the_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in SCRUBBED_ENV:
        monkeypatch.setenv(name, "leak")
    monkeypatch.setenv("KEEP_ME", "kept")
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    probe = stand_in(tmp_path, 'cat > /dev/null; env; echo "CWD=$(pwd)"; echo "ARGS=$*"\n')
    cli = ClaudeCli(probe, oauth_token="from-dotenv")
    lines = list(cli.lines(("-p", "--model", "x"), "prompt", (("CLAUDE_CODE_MAX_OUTPUT_TOKENS", "77"),)))
    seen = dict(line.rstrip("\n").split("=", 1) for line in lines if "=" in line)
    assert not set(SCRUBBED_ENV) & set(seen)
    assert seen["KEEP_ME"] == "kept"
    assert seen["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] == "77"
    assert seen["CLAUDE_CODE_OAUTH_TOKEN"] == "from-dotenv"
    assert Path(seen["CWD"]).resolve() != Path.cwd().resolve() and "seeker-claude-" in seen["CWD"]
    assert seen["ARGS"] == "-p --model x"


def test_cli_reports_exit_status_and_stderr(tmp_path: Path) -> None:
    failing = stand_in(tmp_path, 'cat > /dev/null; echo "not logged in" >&2; exit 3\n')
    with pytest.raises(ModelCallFailed, match="status 3: not logged in"):
        list(ClaudeCli(failing).lines(("-p",), "", ()))


def test_cli_times_out(tmp_path: Path) -> None:
    slow = stand_in(tmp_path, "exec sleep 30\n")
    cli = ClaudeCli(slow, timeout_seconds=1)
    with pytest.raises(ModelCallFailed, match="stopped after 1 s"):
        list(cli.lines(("-p",), "", ()))


def test_cli_missing_binary(tmp_path: Path) -> None:
    with pytest.raises(ModelCallFailed, match="cannot run"):
        list(ClaudeCli(tmp_path / "nope").lines(("-p",), "", ()))


# --- config ---------------------------------------------------------------------------------

MINIMAL = """\
paths: {decks: decks, batches: batches, generations: generations, prompts: prompts}
prices:
  as_of: 2026-11-12
  models:
    - {model: claude-haiku-5-5, input: 0.1, output: 0.5, cache_read: 0.01, cache_write: 0.125}
"""


def config_at(tmp_path: Path, extra: str = "") -> SeekerConfig:
    path = tmp_path / "seeker.yaml"
    path.write_text(MINIMAL + extra, encoding="utf-8")
    return SeekerConfig.load(path)


def test_claude_cli_is_the_default_even_with_an_api_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-would-bill")
    monkeypatch.setenv("CLAUDE_BIN", str(stand_in(tmp_path, "exit 0\n")))
    config = config_at(tmp_path)
    assert config.model_backend is ModelBackend.CLAUDE_CLI
    model = config.language_model()
    assert isinstance(model, ClaudeCliModel)
    assert model.cli.binary == tmp_path / "claude"


def test_api_backend_only_when_configured(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-on-purpose")
    config = config_at(tmp_path, "model_backend: api\n")
    assert isinstance(config.language_model(), AnthropicModel)


def test_api_backend_still_needs_its_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(MissingApiKey):
        config_at(tmp_path, "model_backend: api\n").language_model()


def test_claude_binary_sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CLAUDE_BIN", raising=False)
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setattr("seeker.config.CLAUDE_FALLBACKS", ())
    config = config_at(tmp_path)
    with pytest.raises(ClaudeNotFound, match="CLAUDE_BIN"):
        config.claude_binary()
    (tmp_path / "bin").mkdir()
    configured = stand_in(tmp_path / "bin", "exit 0\n")
    assert config_at(tmp_path, "claude_cli: {binary: bin/claude}\n").claude_binary() == configured
    (tmp_path / ".env").write_text(f"CLAUDE_BIN={configured}\nCLAUDE_CODE_OAUTH_TOKEN=tok\n", encoding="utf-8")
    model = config_at(tmp_path, "claude_cli: {binary: /nowhere/claude, timeout_seconds: 60}\n").language_model()
    assert model.cli.binary == configured and model.cli.timeout_seconds == 60 and model.cli.oauth_token == "tok"
    monkeypatch.setenv("PATH", str(tmp_path / "bin") + os.pathsep + os.environ["PATH"])
    (tmp_path / ".env").unlink()
    assert config_at(tmp_path).claude_binary() == configured


def test_a_named_claude_must_be_executable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    plain = tmp_path / "claude"
    plain.write_text("#!/bin/sh\n", encoding="utf-8")
    plain.chmod(0o644)
    monkeypatch.setenv("CLAUDE_BIN", str(plain))
    with pytest.raises(ClaudeNotExecutable, match="not executable"):
        config_at(tmp_path).claude_binary()


@pytest.mark.skipif(os.environ.get("SEEKER_LIVE") != "1", reason="live claude -p smoke test; set SEEKER_LIVE=1")
def test_live_claude_cli_smoke(monkeypatch: pytest.MonkeyPatch) -> None:
    """One real claude -p call with web search, so CLI or stream changes show up here."""
    monkeypatch.delenv("CLAUDE_BIN", raising=False)
    model = SeekerConfig.load().language_model()
    assert isinstance(model, ClaudeCliModel)
    reply = model.reply(
        request(
            prompt="Search the web once for the Wikipedia article on the zoetrope, then answer with its title.",
            max_tokens=800,
            max_searches=1,
        )
    )
    assert json.loads(reply.output_json)["statement"]
    assert reply.usage.output_tokens > 0
    assert reply.search_results
