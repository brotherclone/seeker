# Spec Delta

## ADDED Requirements

### Requirement: The LaunchAgent is written from config
`seeker-schedule install` SHALL write and load a per-user LaunchAgent that runs `seeker-schedule run` through `uv run` daily at `schedule.hour` (default 2). It runs from the configured schedule workspace when one is set, else from the repository root. Its stdout and stderr SHALL go to the configured logs folder. Every path in the plist SHALL be worked out at install time from config and the `uv` on `PATH`. `uninstall` SHALL unload and remove it.

#### Scenario: Install
- **WHEN** Gabe runs `uv run seeker-schedule install` with no workspace configured
- **THEN** a LaunchAgent firing daily at 02:00 is loaded, its plist names the repo root, `uv` and the logs folder, its `PATH` holds the folder of `claude`, and it holds no API key or login token

#### Scenario: Install with a workspace
- **WHEN** a schedule workspace is configured and exists, and Gabe runs `uv run seeker-schedule install` from the main checkout
- **THEN** the plist's working directory, `--project` and `SEEKER_CONFIG` name the workspace, and its logs go to the workspace's logs folder

#### Scenario: Workspace configured but missing
- **WHEN** a schedule workspace is configured but the folder is not a git worktree of this repository
- **THEN** `install` refuses, names the path, suggests `seeker-schedule workspace create`, and leaves any loaded agent unchanged

#### Scenario: Moved config
- **WHEN** `seeker.yaml` sets a different logs folder and `install` runs again
- **THEN** the reinstalled plist uses the new folder, with no code change

### Requirement: The LaunchAgent finds the claude CLI
On the `claude-cli` backend, `install` SHALL find the `claude` that a run would use and put its folder on the agent's `PATH`. It SHALL refuse when no `claude` is found.

#### Scenario: Install without the CLI
- **WHEN** the backend is `claude-cli` and no `claude` executable is found
- **THEN** `install` refuses, explaining where the CLI is looked for, and writes no plist

## REMOVED Requirements

### Requirement: The LaunchAgent is installed from config
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "The LaunchAgent is written from config" and the requirements added after it in this delta. No behavior changes.
