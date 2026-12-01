# Tasks

## 1. Schema

- [ ] 1.1 Add `MachineName`, `StateMachine`, `MachineState`, `MachineSignal`, `Transition`, `MachineCheck`, `MachineFinding` and `MachineFault` to `schema/seeker.yaml`, each slot with a description, examples and a slot URI (design decision 1).
- [ ] 1.2 Add `machinist` to `RoleName` and `machine` to `CritiqueTarget`. Add the optional slots `Idea.machine`, `Idea.machine_check`, `IdeaRevision.machine`, `IdeaRevision.machine_check`, `GenerationFailure.machine_check`, `Generation.check_role_digest` and `Generation.retired_parents`.
- [ ] 1.3 Regenerate SHACL and OWL into `schema/generated/`; `linkml-lint` passes. Verify every committed generation and debate record still validates.

## 2. Models

- [ ] 2.1 Mirror the new classes, enums and type in `seeker/ontology/` and extend the conformance test. Verify it passes before any behaviour changes.
- [ ] 2.2 Add `StateMachine.problems()` with every local rule (design decision 2). Verify each rule with one failing machine, and that one machine with three faults reports all three.
- [ ] 2.3 Add `MachineCheck` validation: passed exactly when there are no findings. Verify a contradictory answer is rejected.

## 3. Generation

- [ ] 3.1 Add `machine` to `IdeaDraft` and its strict output schema; join `StateMachine.problems()` to `problems_for`.
- [ ] 3.2 Write `prompts/machinist.yaml` (model, persona and guidance per design decision 7), carrying the zoetrope and wavetable example, the Kriegsspiel umpire as `human_executed`, and short examples of `not_load_bearing` and `trivial`.
- [ ] 3.3 Run the machinist after local checks, share the generator's one retry, add its usage to the idea or failure, and keep the rejecting check on a `GenerationFailure`. Verify with a scripted client: pass first time; reskin then pass; rejected twice; contradictory machinist answer.
- [ ] 3.4 Pin `check_role_digest` and refuse a resume when it changed.
- [ ] 3.5 Edit `prompts/generator.yaml`: machine rule, historical cards as mechanism or metaphor, new reading guidance (design decision 5), `max_output_tokens` 6000. Verify the literal prompt contains the rule and the mechanism wording.
- [ ] 3.6 Print rejected drafts in the summary; render the machinist's system prompt in `--dry-run`.

## 4. Mutation

- [ ] 4.1 Edit `prompts/mutator.yaml` as the generator; show the parent's machine and the critiques that targeted it in reworking prompts, and the first reworking's machine in the second's.
- [ ] 4.2 Run children through the same checks and pin `check_role_digest`.
- [ ] 4.3 Retire parents without a machine into `retired_parents`. Verify against round 4 (committed): 12 children, no carried parents, three retired. Then dry-run mutation on round 6 in the schedule workspace and check that it plans 12 children and retires its three survivors.

## 5. Debate and tournament

- [ ] 5.1 Show the machine (or that there is none) to the three critics; accept `machine` as a target only when there is one. Edit the critic prompts to say what a machine critique looks like.
- [ ] 5.2 Require a revision of an idea with a machine to restate it; check it locally and with the machinist; retry the defense once on failure. Edit `prompts/advocate.yaml`.
- [ ] 5.3 Show each final machine to the judge, never the machinist's findings. Edit `prompts/judge.yaml` so feasibility weighs building the machine. Verify no machinist name, model or persona reaches the judge.
- [ ] 5.4 Show each survivor's machine in the report. Verify round 4's report renders unchanged apart from "no machine".

## 6. Docs and vault

- [ ] 6.1 Update `docs/generating.md`, `docs/debating.md` and `docs/mutating.md`, and `docs/concept.md`'s idea form, with the machine and the reskin rule.
- [ ] 6.2 Vault: add the `Ontology/` notes for the new classes and enum and update `Idea`, `IdeaRevision`, `Generation`, `GenerationFailure`, `RoleName` and `CritiqueTarget` (design decision 8).
- [ ] 6.3 Vault: add `Decisions/2026-11-30 Require a state machine in every idea.md`, linking [[Seeker]], [[Idea]], [[StateMachine]] and this change.

## 7. Prove it

- [ ] 7.1 Run a 12-draw scratch generation on the Mac and read it: how many drafts the machinist rejected and for what, and whether any zoetrope idea is a reskin.
- [ ] 7.2 With Gabe's go-ahead, resume the paused schedule (`uv run seeker-schedule install`) after `workspace update` picks up the merged change. Compare round 7's survivors with round 6's.
