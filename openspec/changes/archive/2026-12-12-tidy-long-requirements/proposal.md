# Proposal

## Why

`openspec validate --strict` flags 13 requirements in the main specs as longer than 500 characters. Strict validation fails on that warning. One requirement ("Search outcomes are recorded") was already flagged. Archiving `recheck-carried-prior-art`, `require-idea-machine` (#46) and `run-on-claude-cli` (#47) added the other 12, because their deltas were synced as written rather than split during archive. Each long requirement states more than one behavior, so a scenario can't name which rule it tests and a reader has to scan a paragraph to find one rule.

Until every main spec passes `--strict`, each archive has to choose between splitting by hand and leaving another warning, as `fix-round-resume`'s archive did.

## What Changes

- Split each flagged requirement into requirements that each state one behavior, and move each scenario to the requirement it tests. The wording of each rule is kept; it is only regrouped.
- Each flagged requirement is removed and replaced by new ones, and the part that keeps the original rule gets a new name. OpenSpec won't let a MODIFIED requirement drop a scenario, and won't let one delta remove and add the same name, so a split can't keep the old name. For example, "Survivors report" becomes "A finished run renders a survivors report" and "The report shows each entrant's lineage".
- Two requirements are rewritten rather than only split:
  - "Locations, prices and credentials come from config" keeps the config list, and says credentials never come from `seeker.yaml`. Its credential rules become three requirements: how the `claude` CLI is found, how the `claude-cli` backend avoids billing an API key, and where the `api` backend reads its key.
  - "The machinist checks every machine" keeps the check. The `MachineFault`s it lists are defined across several requirements: `incoherent`, `not_load_bearing` and `trivial` by "A machine must do the idea's work"; `human_executed` by "A person never runs the machine"; `reskin` by the existing "A machine must grow its source, not reskin it"; and `artifact_as_subject` by "A historical card is never the subject".
- Scenarios are moved but not changed. Three requirements need a scenario they don't have yet, and each is based on an existing test:
  - "The machinist sees the idea, its machine and its draw": `test_the_machinist_sees_the_idea_the_cards_and_the_reading`;
  - "A machine gives its substrate, states, signals and transitions": `test_a_well_formed_machine_has_no_problems`;
  - "A machine must do the idea's work": `test_rejecting_check_feedback_names_each_fault`.
- Every main spec passes `openspec validate --strict` afterwards. No rule is lost: across the five specs 13 requirements are replaced by 31, and 210 scenarios become 213.

## Capabilities

### Modified Capabilities

- `idea-debate`: critiques of the machine, prosecutor search, revisions, carried debates and search outcomes.
- `idea-generation`: the generation ontology, config and credentials, the machine's local checks, the machinist, and historical cards.
- `idea-mutation`: carried and retired parents.
- `idea-tournament`: the survivors report and lineage.
- `scheduled-run`: the LaunchAgent and the `claude` CLI.

## Impact

- **Agent roles, decks and engine stages:** none. This is a wording change to the specs; no code, role file, prompt or deck changes.
- **Ontology:** no class, slot or enum is added or altered. The machine classes move to their own requirement ("Machine ontology is published in the LinkML schema"), which names the same elements.
- **Reproducibility and resumability:** unchanged. No role digest or record shape changes.
- **Tests:** unchanged. Every scenario already maps to a test, including the two new ones named above.
