# Tasks

## 1. The model

- [x] 1.1 Add `ClaudeCliModel` and `ClaudeCli` in `seeker/models/claude_cli.py` (design decisions 1, 3 and 5). Verify against a fake CLI: the argument list, stdin, the output-token variable, the reply's JSON and usage, and the retry folded into one message.
- [x] 1.2 Guard against API billing (decision 2). Verify that each non-subscription `apiKeySource` stops the call after the init event, and that a stand-in executable sees none of the scrubbed variables and runs outside the repo.
- [x] 1.3 Read search results and errors, and cap searches with the hook (decision 4). Verify the hook's exit codes with `/bin/sh`, and that a refused search is a `max_uses_exceeded` `SearchError`.
- [x] 1.4 Live check on haiku: one search call (`SEEKER_LIVE=1`), and every answer shape (`IdeaDraft`, `MachinistAnswer`, `ProsecutorDraft` with search, `DefenseDraft`, `JudgmentDraft`) accepted by `--json-schema`.

## 2. Config and commands

- [x] 2.1 Add `model_backend`, `claude_cli`, `claude_binary()` and `language_model()` to `SeekerConfig` (decision 6). Verify that `claude-cli` is the default with a key set, `api` only when configured, and the binary's sources in order.
- [x] 2.2 Build the model with `config.language_model()` in `seeker-generate`, `seeker-debate`, `seeker-mutate` and the scheduled trigger. The suite sets `CLAUDE_BIN` to a missing file so no test reaches the real CLI; the missing-key tests become missing-CLI tests.
- [x] 2.3 Put the CLI's folder on the LaunchAgent's `PATH`, and refuse `install` without a CLI on the `claude-cli` backend (decision 7).

## 3. Docs and vault

- [x] 3.1 Update `seeker.yaml`, `README.md`, `docs/generating.md` and `docs/scheduling.md`.
- [x] 3.2 Vault: add `Decisions/2026-12-04 Run on claude -p.md`.
- [x] 3.3 On the Mac: `claude` logged in to the Claude account, `uv run seeker-schedule install` again, and the next trigger's run record shows a cost with no API-key usage on the Console. Done: reinstalled 2026-12-08; the 12-09 and 12-10 triggers recorded est. $5.00 and $4.42, and Gabe approved archiving on 2026-12-10.
