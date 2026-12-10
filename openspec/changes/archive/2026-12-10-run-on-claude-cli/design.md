# Design

## Context

Every role calls `LanguageModel.reply(ModelRequest) -> ModelReply`. Until now the only real implementation was `AnthropicModel`, which uses `output_config.format` for JSON-schema output, a cached system block, `effort`, `max_tokens`, and for the prosecutor the server-side web search tool with `max_uses`. Four commands built it: `seeker-generate`, `seeker-debate`, `seeker-mutate` and the scheduled trigger.

Curious Librarian's `librarian/llm.py` already runs `claude -p --output-format json --json-schema ... --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence` from an empty folder. That is the starting point.

## Decisions

### 1. One process per request, stream-json

`claude -p --output-format stream-json --verbose` emits the init event before any model request, then every assistant and user message, then the result. Streaming is what makes the API-key guard possible (decision 2), and it carries the WebSearch tool's structured results (decision 4). The result event's `structured_output` is the answer; its `result` text is the fallback. The answer is returned as JSON text, as before, and parsed by each role's draft class.

Alternative: `--output-format json`, as Curious Librarian does. Simpler, but it returns only after the call is billed, and it has no search results.

### 2. Never bill a key by accident

Claude Code prefers `ANTHROPIC_API_KEY` over the subscription login, and reports which it used as `apiKeySource` in the init event (`none` for the subscription). So the child's environment drops `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX` and `CLAUDE_CODE_USE_FOUNDRY`, and if the init event still reports any other source, the process is killed before its request. `--bare` is not used: it authenticates only with an API key.

### 3. Map each request field

| `ModelRequest` | `claude -p` |
|---|---|
| `model` | `--model` (full id) |
| `system` | `--system-prompt-file`, in a per-call temporary folder |
| `prompt` | stdin |
| `output.json_schema_text` | `--json-schema` |
| `effort` | `--effort` (same five levels) |
| `max_tokens` | `CLAUDE_CODE_MAX_OUTPUT_TOKENS` in the child's environment |
| `retry` | appended to the prompt: the rejected answer, then the feedback |
| `max_searches` | `--tools WebSearch`, a PreToolUse cap hook, `--max-turns` searches + 4 |
| `search_tool` | not mappable: Claude Code chooses its own search tool version |

A retry can't be a separate assistant turn, because each process starts a fresh conversation. Folding it into one message keeps the same information in the same order.

### 4. Search results, errors and the cap

The WebSearch tool's `tool_use_result` holds `results`, a list of server searches each with `content` as a list of `{title, url}` or an error object. Those become `SearchResult`s and `SearchError`s, so `ProsecutorDraft.evidence_problems` and `SearchReport` work unchanged. A WebSearch tool result marked `is_error` becomes a `SearchError` with code `search_failed`.

`max_searches` has no CLI flag. A PreToolUse hook passed with `--settings` (flag settings still load with `--setting-sources ""`) counts WebSearch calls in the call's temporary folder and refuses each past the limit with exit code 2. The refusal reaches the model as the tool's error and is recorded as `max_uses_exceeded`, the code the API used. The cap counts WebSearch calls; one call may run more than one server search, and `web_search_requests` records the real count.

### 5. Usage from `modelUsage`

The result's `usage` covers the main conversation only. `modelUsage` totals every model the process called, including Claude Code's own call behind WebSearch, with web-search requests. `ClaudeCliModel` sums it into one `Usage`, which the price table prices at the role's model as before. It falls back to `usage` when `modelUsage` is absent.

### 6. Backend choice is config, and only config

`SeekerConfig.model_backend` (`claude-cli` default, or `api`) and `SeekerConfig.language_model()` replace the four `AnthropicModel(api_key=config.api_key())` calls. `api_key()` is read only for the API backend. `claude_binary()` resolves the CLI and raises `ClaudeNotFound` before any call, so a dry run still needs neither.

### 7. The LaunchAgent

The plist's `PATH` gains the folder of the `claude` found at install time, so an npm-installed CLI also finds `node`. Under launchd the subscription login is read from the login Keychain, as the API key was. `CLAUDE_CODE_OAUTH_TOKEN` in `.env` (from `claude setup-token`) is passed to the child when the Keychain can't be used. No key or token is written into the plist.

## Obsidian notes

- `Decisions/2026-12-04 Run on claude -p.md`: this decision, linking [[Seeker]], [[Usage]], [[SearchReport]], [[SearchError]] and this change.
- No `Ontology/` note changes, since no class changes.

## Risks

- **CLI drift.** The stream-json shape is Claude Code's, not a versioned API. Every field is parsed leniently, and `SEEKER_LIVE=1 uv run pytest tests/test_claude_cli.py` runs one real search call.
- **Subscription limits.** A run that hits the plan's usage limit fails its call like any other `ModelCallFailed`, and the run resumes on the next trigger.
