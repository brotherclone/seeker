# Spec Delta

## MODIFIED Requirements

### Requirement: Locations, prices and credentials come from config
Seeker SHALL read from the repository's `seeker.yaml`, resolving relative paths against it:
- the decks, batches, generations, debates, reports and vault locations;
- the model price table, including the per-search price;
- the run budget `budget_usd` (default 5.00);
- `mutation.reworkings` (default 2);
- `model_backend` (default `claude-cli`) and `claude_cli` (the CLI's location and per-call timeout).

With `model_backend: claude-cli`, every model call SHALL run through `claude -p` on the Claude subscription login. The `claude` executable SHALL come from `CLAUDE_BIN` in the environment or the git-ignored `.env`, else `claude_cli.binary`, else `PATH`, else the usual install folders. A missing CLI SHALL be reported before any call is made. The child process SHALL NOT receive `ANTHROPIC_API_KEY` or any other credential that routes the call to an API key or another provider, and a call whose process reports an API key source SHALL be stopped before its request is sent.

With `model_backend: api`, the API key SHALL come from `ANTHROPIC_API_KEY` in the environment, the Keychain or the git-ignored `.env`, never from `seeker.yaml`. A missing key SHALL be reported before any call is made. An API key's presence SHALL NOT select the API backend.

#### Scenario: Missing CLI
- **WHEN** a generation runs on the `claude-cli` backend and no `claude` executable is found
- **THEN** it fails with an error explaining where the CLI is looked for, and no call is made

#### Scenario: Key set, subscription used
- **WHEN** `ANTHROPIC_API_KEY` is set and `seeker.yaml` sets no `model_backend`
- **THEN** calls run through `claude -p`, and its process's environment has no `ANTHROPIC_API_KEY`

#### Scenario: CLI would bill a key
- **WHEN** the `claude -p` process's init event reports an `apiKeySource` other than `none`
- **THEN** the process is stopped before its model request, and the call fails naming the source

#### Scenario: Missing key on the API backend
- **WHEN** a generation runs with `model_backend: api` and no API key
- **THEN** it fails with an error explaining where the key is read from, and no call is made

#### Scenario: Key in seeker.yaml is refused
- **WHEN** `seeker.yaml` contains an `api_key` entry
- **THEN** loading the config fails, saying keys belong in the environment or `.env`

#### Scenario: Budget default
- **WHEN** `seeker.yaml` sets no `budget_usd`
- **THEN** the loaded config's budget is 5.00

#### Scenario: Mutation default
- **WHEN** `seeker.yaml` has no `mutation` section
- **THEN** the loaded config asks for 2 reworkings per parent
