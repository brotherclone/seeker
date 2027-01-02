## MODIFIED Requirements

### Requirement: Lineage links reach the root and mark held survivors
Each `IdeaEntry` with a `Lineage` SHALL have a `LineageLink` to its parent's round and position. Each survivor SHALL name its root ancestor: its family's founder, a round-1 idea or a fresh idea of a later round. A fresh survivor is its own root. A carried survivor SHALL name the earliest round of its carried chain as held since.

#### Scenario: Survivors since round 2
- **WHEN** rounds 1 to 4 are exported
- **THEN** every survivor from round 2 on has round 1 position 10 as its root ancestor, and round-4 position 14 has been held since round-2 position 3

#### Scenario: Fresh survivor
- **WHEN** round 13's fresh position 16 survives and rounds 1 to 14 are exported
- **THEN** in round 13 it is its own root and has no `LineageLink`, and its round-14 children name round 13 position 16 as their root ancestor
