# Design

## Context

`openspec validate --strict` warns when a requirement's text (everything before its first scenario) is longer than 500 characters, and strict mode fails on any warning. Thirteen main-spec requirements are over the limit:
- **idea-debate:** 5;
- **idea-generation:** 5;
- **idea-mutation:** 1;
- **idea-tournament:** 1;
- **scheduled-run:** 1.

They range from 516 characters ("Critiques name a specific failure") to 1,303 ("The machinist checks every machine").

The delta in `specs/` was generated from the current main specs by a script that copies each scenario verbatim by name. The result was checked by syncing it into a scratch copy of `openspec/`:
- all 10 main specs pass `--strict`;
- every scenario of the 13 requirements lands in exactly one new requirement;
- no old name survives anywhere in the synced specs.

## Goals / Non-Goals

**Goals:**
- Every main spec passes `openspec validate --strict`.
- Each requirement states one behavior, and each scenario sits under the rule it tests.
- No rule is weakened or dropped.

**Non-Goals:**
- No change to code, role files, prompts, decks, the LinkML schema or tests.
- No rewording beyond what splitting needs. Each rule keeps its sentences.
- Requirements under 500 characters are left alone, even ones close to the limit (e.g. "A machine must grow its source, not reskin it" at 453).

## Decisions

### 1. Remove and re-add, rather than modify

OpenSpec refuses a MODIFIED requirement that drops one of its current scenarios. It also refuses a delta that names the same requirement in both ADDED and REMOVED. So a split that moves scenarios can't keep the old name. Each of the 13 is REMOVED, with a reason and migration note, and replaced by ADDED requirements. The part that keeps the original rule gets a new name close to the old one.

Alternative: MODIFIED, leaving every scenario on the original requirement and giving each split-off rule a copy of a scenario. Rejected: duplicated scenarios drift, and the long requirement would still hold scenarios for rules it no longer states.

### 2. Where the split-off requirements go

When syncing, each group of new requirements replaces the old requirement in place, in the delta's order, not appended at the end of the spec. That keeps related rules together, for example the machine's three local-check requirements.

### 3. Splits that are more than a cut

- **Config and credentials.** "Locations, prices and credentials come from config" becomes:
  - "Locations and prices come from config": the config list, plus "No API key or login token SHALL come from `seeker.yaml`", which keeps the "Key in seeker.yaml is refused" scenario;
  - "The claude CLI is found before any call";
  - "The claude-cli backend never bills an API key";
  - "The api backend reads its key from the environment".
- **Machinist faults.** The fault list moves out of "The machinist checks every machine" (now "Every machine gets a machinist check"):
  - `incoherent`, `not_load_bearing` and `trivial` go to "A machine must do the idea's work";
  - `human_executed` goes to "A person never runs the machine";
  - `reskin` was already defined by "A machine must grow its source, not reskin it";
  - `artifact_as_subject` moves to "A historical card is never the subject", which states it as a rule ("SHALL fail the machinist's check with an `artifact_as_subject` finding").
- **Ontology.** `Generation.retired_parents` moves from the generation ontology requirement to "Machine ontology is published in the LinkML schema". Its slot exists because parents without machines are retired, and the move keeps the generation requirement under 500 characters.

### 4. Three new scenarios, all based on existing tests

Three split-off requirements had no scenario of their own:

| Requirement | Scenario | Test |
|---|---|---|
| A machine gives its substrate, states, signals and transitions | Well-formed machine | `tests/test_machine_models.py::test_a_well_formed_machine_has_no_problems` |
| The machinist sees the idea, its machine and its draw | Machinist prompt | `tests/test_generator.py::test_the_machinist_sees_the_idea_the_cards_and_the_reading` |
| A machine must do the idea's work | Findings name their faults | `tests/test_machine_models.py::test_rejecting_check_feedback_names_each_fault` |

The definitions of `incoherent`, `not_load_bearing` and `trivial` are guidance the machinist model applies, so no deterministic test checks them one by one. The scenario tests what is deterministic: each finding's fault and text reach the retry.

## Obsidian notes

- `Decisions/2026-12-10 Split long requirements.md`: the decision to remove and re-add, linking [[Seeker]] and this change.
- No `Ontology/` notes change, since no class, slot or enum changes.

## Risks / Trade-offs

- **Renamed requirements.** Anyone who knows a requirement by its old name, for example "Survivors report", won't find it. Nothing in `docs/`, `README.md`, `tests/`, `seeker/`, `prompts/` or the vault refers to any of the 13 by name.
- **Hand sync.** `openspec archive` would append ADDED requirements at the end of each spec. The in-place placement in decision 2 is applied by hand at archive time, and then checked by running `--strict` on every main spec.
