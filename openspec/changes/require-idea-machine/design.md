# Design

## Context

`IdeaDraft` (`seeker/generate/draft.py`) is the generator's structured output: statement, subject, behavior, rationale and card readings. `problems_for` checks it locally (one sentence, at most 60 words, the draw's cards in order) and the generator retries once with the problems as feedback. The mutator's children go through the same draft and checks. Critics, the advocate and the judge see the statement, parts and card readings, and nothing says what the thing does as a machine.

Evidence: round 4 (`generations/2026-11-24-round-4-literal.yaml`) has 14 ideas; 4 are zoetropes, and survivor #2 (`reports/2026-11-24-round-4-literal.md`) is a church zoetrope with one frame per memorial name, cranked by sidesmen. Survivor #1 is a Kriegsspiel requiem run by an umpire and a congregation. Both are carried by people; neither computes.

## Decisions

### 1. A machine is a small deterministic state machine, stated in the idea's own terms

Schema first (`schema/seeker.yaml`):

```yaml
  StateMachine:
    description: >-
      What the idea computes: the substrate that runs it, its states, the
      inputs that move it and the outputs it drives. A primitive machine
      counts; a person following rules does not.
    slots: [substrate, states, initial_state, inputs, outputs, transitions]
  MachineState:
    description: One state of an idea's machine, with what it means in the piece.
    slots: [state_name, meaning]
  MachineSignal:
    description: >-
      One input or output of an idea's machine: its name, and where it comes
      from (a sensor, a performer, a clock, a die) or what it drives.
    slots: [signal_name, meaning]
  Transition:
    description: >-
      One move of an idea's machine: from a state, on an input, to a state,
      with the outputs it emits.
    slots: [from_state, on_input, to_state, emits]
```

`MachineSignal` serves both inputs and outputs, so there is one signal class, not two. `meaning` carries the source for an input, the effect for an output and the sense of a state. Names are a new constrained type `MachineName` (lower snake case, at most 40 characters).

The machine is deterministic: at most one transition per state and input. Chance is an input (`die_roll`, `noise_sample`), which keeps Kriegsspiel's dice honest and the record checkable. Limits: 2 to 16 states, 1 to 12 inputs, 1 to 12 outputs, at most 48 transitions. Enough for a wavetable's table positions or a sequencer's steps, small enough for a critic to read.

`substrate` is free text (an RP2040 reading a capacitive strip, a Python process, a cam and ratchet), because what counts as a machine is the machinist's judgement, not a vocabulary's.

Alternative: a free-text "how it computes" paragraph. Rejected: it is as easy to fill with ritual as the rationale is, and nothing local can check it.

Alternative: a full Mealy or Moore machine with guards and variables. Rejected for now: guards make reachability undecidable to check locally, and a richer state can be stated as more states.

### 2. Two checks: structure locally, meaning by a role

Local (`StateMachine.problems`, no call): unique names; `initial_state` declared; every transition's states, input and emitted outputs declared; every state reachable from the initial state; every input on some transition; every output emitted somewhere; at most one transition per (state, input); the size limits. These join `IdeaDraft.problems_for`, so they share the generator's one retry.

By role (`machinist`, one call per well-formed draft): coherence, load-bearing, triviality, who runs it, reskin and artifact-as-subject are judgements no local rule makes. The machinist answers `MachineCheck`: `machine_passed`, `machine_findings` (each a `MachineFault` and a one-sentence `finding`), `model`, `usage`. A check passes exactly when it has no findings; the model's `machine_passed` is validated against that.

Sequence per draw: draft, local problems, check. The generator still makes at most two calls. The first answer that fails either check uses the retry, and the retry is checked again. If it fails, the `GenerationFailure` keeps the rejecting `MachineCheck`, so the findings and their cost stay on record.

Alternative: a fourth critic in the debate. Rejected: the debate then spends three critiques and a defense on ideas that should never have reached it, and the advocate could revise the machine away.

### 3. The reskin rule

A `reskin` is a machine whose states, inputs and transitions are a source mechanism's own, with only the meanings renamed. The source is usually a historical-artifact card, but can be any card's mechanism. To pass, the idea must do at least one of:
- add a dimension of states the source lacks;
- let an input choose among transitions the source runs in a fixed order.

The worked case, in Gabe's words and the call's: a zoetrope is a ring counter, N frames advanced by rotation, no branching. A soldier on the strip instead of a horse is a reskin. A drum holding a table of strips, with an input (a dancer's distance, a performer's pressure) choosing which strip the slit reads while rotation steps the frames, adds a second axis of states. That is what a wavetable synth does to a single-cycle waveform, and it passes. The machinist's prompt carries this example.

### 4. People may drive a machine but not be it

`human_executed` rejects a machine whose transitions a person carries out by following rules: an event score, a liturgy, an umpire. These are the mid-century projects Gabe isn't after (Fluxus scores and Cardew's Scratch Orchestra already did them, well). People can still be inputs, and a performance is fine when a machine runs underneath it.

### 5. Historical cards: mechanism or metaphor

Generator and mutator system prompts gain a rule: a historical-artifact card gives a mechanism, an encoding or a metaphor to build with, and is never the subject. No rebuilding, restaging, screening or performing it. Reading guidance changes per reading:
- `literal`: the card means the artifact's actual mechanism. Oramics is an optical waveform drawn on film and read by a photocell; a zoetrope is a slit sampling a rotating strip.
- `loose`: the mechanism's principle, carried into other material.
- `metaphorical`: what it evokes, but the machine is still the real thing being built.

The machinist enforces this with `artifact_as_subject`. No local rule tries to match card names in the subject: "a zoetrope-like sampler" is fine, "a church zoetrope" is not, and only reading tells them apart.

### 6. Old ideas: optional slot, carried parents retired

`Idea.machine` and `Idea.machine_check` are optional in the schema so rounds 1 to 4 still load. New generations require them: the generator and mutator never record an idea without a passed check.

A parent without a machine is not carried (`Generation.retired_parents` lists it). Carrying it would put an unchecked, uncomputational idea back in the tournament every round, the same trap `recheck-carried-prior-art` closed for prior art. Its reworkings and card swaps are still made from it, so the lineage keeps its cards and debate.

Alternative: ask the machinist or mutator to write a machine for the old parent. Rejected: that is a new idea wearing the old one's ratings.

### 7. Roles, models and personas

| Role | Model | Change |
| --- | --- | --- |
| generator | `claude-opus-5-5`, effort high | Machine in the rules and output; historical-card rule; new reading guidance; `max_output_tokens` 4000 → 10000 (6000 cut off a draft in the first scratch run) |
| mutator | `claude-opus-5-5`, effort high | Same as the generator; sees the parent's machine and its critiques |
| machinist (new) | `claude-sonnet-5-5`, effort medium, 2000 tokens, no search | Persona: a firmware engineer who has written the state machines inside drum machines, lift controllers and Eurorack modules, reads an automaton the way a session player reads a chart, and doesn't care whether an idea is good, only whether it computes and what it adds to the machine it came from |
| prosecutor, skeptic, taste critic | unchanged | See the machine; may target it |
| advocate | unchanged | A revision restates the machine; it is checked |
| judge | unchanged | Sees each machine; the feasibility axis weighs building it |

### 8. Obsidian notes

New: `Ontology/StateMachine.md`, `Ontology/MachineState.md`, `Ontology/MachineSignal.md`, `Ontology/Transition.md`, `Ontology/MachineCheck.md`, `Ontology/MachineFinding.md`, `Ontology/MachineFault.md`, `Decisions/2026-11-30 Require a state machine in every idea.md`. Updated: `Ontology/Idea.md`, `IdeaRevision.md`, `Generation.md`, `GenerationFailure.md`, `RoleName.md`, `CritiqueTarget.md`, and `Seeker.md` links.

## Risks

- **Fewer ideas per round.** Some draws may fail twice. The failure records say why, and a draw that can't yield a machine is information too. If failures pass about a third of a round, revisit the limits or the deck before relaxing the rule.
- **Machines as decoration.** An idea could bolt a trivial counter onto a ritual. `not_load_bearing` and `trivial` exist for exactly that; the machinist's prompt gives both a short example.
- **The machinist's own bias.** It may pass everything. The generate and mutate summaries print how many drafts it rejected, so a round where it rejected none is visible, and it can be tightened like any role.
