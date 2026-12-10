# Proposal

## Why

Every Seeker call bills the Anthropic API key. Gabe sees about $10 a day on the Seeker key since the schedule resumed, and wants Seeker on his Claude subscription instead, through `claude -p`, as Curious Librarian already is.

Calling `claude -p` is not enough on its own. Claude Code bills an API key in preference to the subscription login whenever one reaches it, and Seeker's environment, `.env` and Keychain are exactly where that key lives. A quiet fallback to the key would put the bill back with nothing to show for it.

## What Changes

- **`claude -p` is the default backend.** A new `ClaudeCliModel` answers every `ModelRequest` with one headless Claude Code process: `--json-schema` for the answer shape, `--effort` for the role's effort, `CLAUDE_CODE_MAX_OUTPUT_TOKENS` for its `max_tokens`, a system prompt file, the prompt on stdin, and `--output-format stream-json`. It runs with no settings sources, no MCP servers, no saved session, no tools unless the role searches, and in an empty temporary folder.
- **An API key can't sneak back in.** `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and the Bedrock, Vertex and Foundry switches are removed from the child's environment. If the process still reports an API key source in its first event, it is killed before its model request is sent and the call fails with `ApiKeyInUse`.
- **The API is opt-in.** `model_backend: api` in `seeker.yaml` keeps the existing `AnthropicModel`. Only that setting picks it, never the presence of a key.
- **The prosecutor still searches, capped.** It gets Claude Code's `WebSearch` tool. A PreToolUse hook refuses calls past `max_searches`, recorded as a `max_uses_exceeded` `SearchError`, as the API reported it. Results and errors are read from the event stream into `SearchResult`s and `SearchError`s, so citation checks and search health work unchanged.
- **Finding the CLI.** `CLAUDE_BIN` (environment or `.env`), else `claude_cli.binary`, else `PATH`, else the usual install folders. `seeker-schedule install` puts its folder on the LaunchAgent's `PATH`. `CLAUDE_CODE_OAUTH_TOKEN` in `.env` is passed to the process for a login without the Keychain.

## Capabilities

### Modified Capabilities

- `idea-generation`: credentials and the model backend come from config; `claude -p` is the default.
- `idea-debate`: the prosecutor's search cap and tool version under `claude -p`.
- `scheduled-run`: the run needs a Claude Code login, not an API key; the LaunchAgent finds `claude`.

## Impact

- **Agent roles and stages:** every role (generator, machinist, prosecutor, skeptic, taste critic, advocate, judge, mutator) and every stage, through the one `LanguageModel` boundary. No role file changes, so no role digest changes.
- **Ontology:** no class, slot or enum added or altered. `ModelBackend` and `ClaudeCliConfig` are config, like `PriceTable`, and are not in the schema. `Usage`, `SearchResult` and `SearchError` are filled as before.
- **Code:** `seeker/models/claude_cli.py` (new), `seeker/models/__init__.py`, `seeker/config.py`, the four commands that built `AnthropicModel`, `seeker/schedule/launchd.py`, `seeker.yaml`.
- **Reproducibility:** records keep the model id, role digest and usage. Usage now counts every model call the process made, including Claude Code's own web-search call, so it is a fuller account than before. `search_tool` is still recorded from the role file, but Claude Code picks the search tool version itself.
- **Resumability:** unchanged. A run started on the API resumes on `claude -p`, and the other way round.
- **Cost:** no per-token bill on the subscription. `estimated_cost_usd` and `budget_usd` keep their meaning, as list-price equivalents, and still cap how much of the subscription's usage one run takes.
