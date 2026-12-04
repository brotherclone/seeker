# Spec Delta

## MODIFIED Requirements

### Requirement: The prosecutor's web search is capped and metered
The prosecutor SHALL use web search at most `max_searches` times per idea. On the `api` backend, it SHALL use the tool version its role file names in `search_tool`; on the `claude-cli` backend, it SHALL use Claude Code's WebSearch tool, whose version Claude Code chooses, and a search past the limit SHALL be refused and recorded as a `SearchError` with `error_code` `max_uses_exceeded`. The searches made SHALL be recorded in the critique's `Usage` as `web_search_requests`. A role with `max_searches` 0 SHALL NOT be offered the tool. The prosecutor role file SHALL set `search_tool: basic`.

#### Scenario: Searches are counted
- **WHEN** the prosecutor runs two web searches for an idea
- **THEN** its critique's usage shows `web_search_requests: 2`

#### Scenario: Cap is enforced
- **WHEN** the prosecutor role sets `max_searches: 3`
- **THEN** no prosecutor call is sent with a search limit above 3

#### Scenario: Cap is enforced under claude -p
- **WHEN** the prosecutor role sets `max_searches: 3` on the `claude-cli` backend and the model asks for a fourth WebSearch
- **THEN** the fourth is refused, the model answers from the results it has, and the critique's `SearchReport` holds a `SearchError` with `error_code` `max_uses_exceeded`

#### Scenario: Tool version follows the role file
- **WHEN** the prosecutor role sets `search_tool: basic` on the `api` backend
- **THEN** every prosecutor call offers the basic web search tool, with no code-execution filtering
