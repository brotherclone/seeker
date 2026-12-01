# Spec Delta

## ADDED Requirements

### Requirement: A trigger that writes round outputs refreshes the round export
After a trigger records `advanced` or `budget`, it SHALL run the round export into the configured views folder. The export does not change the `ScheduledRun` record's outcome. If the export fails, the trigger SHALL keep its outcome and exit status, and its vault note SHALL include the export's error. A trigger that writes no outputs SHALL not export.

#### Scenario: Morning after a round
- **WHEN** the 02:00 trigger advances round 5
- **THEN** `rounds/5.json` exists in the views folder, and the vault note says the export was refreshed

#### Scenario: Export fails
- **WHEN** a trigger advances round 5 and the export then fails on an unreadable record
- **THEN** the `ScheduledRun` is still `advanced`, the command exits zero, and the vault note names the export error

#### Scenario: Too soon
- **WHEN** a trigger records `too_soon`
- **THEN** no export runs
