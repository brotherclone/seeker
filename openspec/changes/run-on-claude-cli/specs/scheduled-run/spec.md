# Spec Delta

## MODIFIED Requirements

### Requirement: The API key can come from the Keychain
On the `api` backend, the API key SHALL be read from `ANTHROPIC_API_KEY`, else the macOS Keychain generic password with service `seeker` and account `anthropic`, else `.env`. On the `claude-cli` backend, the run SHALL use the Claude Code login, and `CLAUDE_CODE_OAUTH_TOKEN` in `.env` SHALL be passed to the `claude -p` process when the environment has none. No key or token SHALL ever be written to the plist, the logs, any record or any note.

#### Scenario: Key only in the Keychain
- **WHEN** the backend is `api`, the environment and `.env` have no key, and the Keychain holds one
- **THEN** the run uses the Keychain key

#### Scenario: Login token only in .env
- **WHEN** the backend is `claude-cli` and `.env` holds `CLAUDE_CODE_OAUTH_TOKEN`
- **THEN** each `claude -p` process receives it, and it appears nowhere else

### Requirement: The LaunchAgent is installed from config
`seeker-schedule install` SHALL write and load a per-user LaunchAgent that runs `seeker-schedule run` through `uv run` daily at `schedule.hour` (default 2). It runs from the configured schedule workspace when one is set, else from the repository root. Its stdout and stderr SHALL go to the configured logs folder. Every path in the plist SHALL be worked out at install time from config, the `uv` on `PATH` and, on the `claude-cli` backend, the `claude` that a run would use, whose folder SHALL be on the agent's `PATH`. On the `claude-cli` backend, `install` SHALL refuse when no `claude` is found. `uninstall` SHALL unload and remove it.

#### Scenario: Install
- **WHEN** Gabe runs `uv run seeker-schedule install` with no workspace configured
- **THEN** a LaunchAgent firing daily at 02:00 is loaded, its plist names the repo root, `uv` and the logs folder, its `PATH` holds the folder of `claude`, and it holds no API key or login token

#### Scenario: Install without the CLI
- **WHEN** the backend is `claude-cli` and no `claude` executable is found
- **THEN** `install` refuses, explaining where the CLI is looked for, and writes no plist

#### Scenario: Install with a workspace
- **WHEN** a schedule workspace is configured and exists, and Gabe runs `uv run seeker-schedule install` from the main checkout
- **THEN** the plist's working directory, `--project` and `SEEKER_CONFIG` name the workspace, and its logs go to the workspace's logs folder

#### Scenario: Workspace configured but missing
- **WHEN** a schedule workspace is configured but the folder is not a git worktree of this repository
- **THEN** `install` refuses, names the path, suggests `seeker-schedule workspace create`, and leaves any loaded agent unchanged

#### Scenario: Moved config
- **WHEN** `seeker.yaml` sets a different logs folder and `install` runs again
- **THEN** the reinstalled plist uses the new folder, with no code change

### Requirement: Every trigger is recorded
Every trigger SHALL write a `ScheduledRun` record to the configured runs folder before it exits. The record holds its start and end times, its `ScheduleOutcome`, the head it started from, the files it wrote or resumed, its estimated cost and, for `failed`, the error message. A failure SHALL be recorded, not lost, and the command SHALL exit non-zero.

#### Scenario: Failure is recorded
- **WHEN** the `claude` CLI is missing at 02:00
- **THEN** a `ScheduledRun` with outcome `failed` and the missing-CLI message is written, and the command exits non-zero
