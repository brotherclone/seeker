# Spec Delta

## ADDED Requirements

### Requirement: Signing off the head refreshes the round export
After `seeker-schedule approve` writes a `ReviewSignOff`, it SHALL run the round export into the configured views folder. The export SHALL run after the sign-off is written, so the export's schedule snapshot includes it. If the export fails, the sign-off SHALL stay written, the command SHALL exit zero, and it SHALL print the export error and the `uv run seeker-view export` retry command to stderr. A refused approval SHALL not export.

#### Scenario: Sign-off shows in the viewer
- **WHEN** Gabe approves the round 6 head at a review point
- **THEN** the views folder's `lineage.json` has `review_pending` false, and `approve` prints that the export was refreshed

#### Scenario: Export fails after sign-off
- **WHEN** Gabe approves the head and the export then fails on an unreadable record
- **THEN** the `ReviewSignOff` file exists, `approve` exits zero, and stderr names the export error and the retry command

#### Scenario: Refused approval
- **WHEN** Gabe approves a run that is not the lineage head
- **THEN** no sign-off is written and no export runs
