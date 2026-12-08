# Proposal

## Why

The process works and the viewer works, but the ideas are not what Seeker is for. Seeker is meant to propose new creative-tech ideas. Rounds 1 to 4 propose mid-century art projects instead: rituals, screenings and re-stagings in which a historical artifact is the subject and a person carries the piece.

Round 4 shows it plainly. Four of its fourteen statements are zoetropes, and one of those is survivor #2: a church zoetrope whose walk cycle has one frame per name on a parish memorial. The rest of the round is mostly Kriegsspiel requiems and single-take films. None of them computes anything. Rounds 5 and 6 didn't change that: round 6's survivors #1 and #2 are still the Kriegsspiel requiem and the church zoetrope, and Gabe's sign-off note on it reads "the ideas don't exhibit any tech for the creative tech - these are very historical". A zoetrope is a ring counter: one fixed cycle of frames, advanced by rotation, with no branching. Giving it a new subject (a soldier, a singing mouth, a century of newspapers) changes the picture on the strip and leaves the machine exactly as it was in 1834.

Two things cause this:
- The historical-artifact deck invites it. The generator reads a card like `zoetrope` or `Kriegsspiel` as the thing to make, and its literal reading guidance says so ("Oramics means Daphne Oram's drawn-sound machine").
- Nothing in the idea's shape asks what the thing does as a machine. "A/an X that does Y because Z" is satisfied by a rite performed by a congregation as easily as by an instrument.

Gabe's ask (voice call, 2026-11-30): something computational should be required of every idea, "even if it's something that's like a primitive machine", a state machine behind everything it proposes. A zoetrope with a new subject is not the hope. A zoetrope given a second axis of states is, the way a wavetable synth turns one looped waveform into a table you move through.

## What Changes

- **Every idea carries a machine.** `Idea` gains a `StateMachine`: what carries out the transitions (its `substrate`), its states and initial state, its inputs and where they come from, its outputs and what they drive, and its transitions. The generator and mutator must fill it in. The statement stays "a/an X that does Y because Z", and Y must be what the machine does.
- **The machine is checked locally first.** Before any further call, the draft's machine must be well formed: at least two states, every state reachable, every name declared, every input used, every output emitted, at most one transition per state and input (randomness enters as an input, such as a die roll). Problems go back to the model with the existing one retry.
- **A new role, the machinist, judges every machine.** A well-formed machine is then read by the `machinist` role, which passes it or names its faults:
  - `incoherent`: the transitions do not do what the states and outputs say;
  - `not_load_bearing`: take the machine away and the idea is unchanged, so Y does not come from it;
  - `trivial`: an on/off switch or a fixed sequence that no input changes;
  - `human_executed`: a person carries out the transitions, as in an event score. People may supply inputs; a machine, mechanical, electrical or software, must run the transitions;
  - `reskin`: the machine is a source mechanism's own state machine with a new subject. The idea must grow the state space (add a dimension of states) or let inputs drive transitions the source never had. The worked case is the zoetrope: a new subject on the strip is a reskin; a second axis of frames chosen by an input, as a wavetable synth's table position moves through stored waveforms, is not;
  - `artifact_as_subject`: the idea's subject is a historical-artifact card itself, rebuilt, re-staged, screened or performed.
  A rejected idea is retried once with the findings, then recorded as a `GenerationFailure` that keeps them.
- **Historical cards are mechanism or metaphor, never the subject.** The generator's and mutator's prompts say so for every reading. At `literal`, a historical card means the artifact's actual mechanism (Oramics: an optical waveform drawn on film and read by a photocell), not its story or its look.
- **The debate and the judge see the machine.** Critics see it, `CritiqueTarget` gains `machine`, an advocate's revision must carry a machine that passes the same checks, and the tournament judge sees each idea's machine. The survivors report shows each survivor's machine.
- **Carried parents need a machine.** A survivor without one (every survivor before this change) is not carried into the next round. Its children still are made, now with machines, and the generation records the parent as retired.

### Optional, not in this change

Pair each historical-artifact card with a modern primitive: a new deck of sensors, models and protocols (a capacitive strip, a small on-device classifier, OSC, MIDI 2.0 property exchange, a LoRa link), and a draw rule that a draw with a historical card also draws a primitive. That would push the collision toward new hardware and software directly, but it changes the draw shape, the deck set digest and batch reproducibility, so it belongs in its own change if the machine requirement alone isn't enough.

## Capabilities

### Modified Capabilities

- `idea-generation`: ideas carry a checked state machine; the machinist role; historical cards as mechanism or metaphor.
- `idea-debate`: critics see the machine and can target it; revisions keep a checked machine.
- `idea-tournament`: the judge sees the machine; the report shows it.
- `idea-mutation`: children carry checked machines; parents without one are retired, not carried.

## Impact

- **Agent roles:** generator, mutator, advocate, the three critics and the judge get prompt edits; `machinist` is new. Every role digest changes.
- **Engine stages:** generation and mutation (machine and check), debate (critics, revisions), tournament (judge prompt), report.
- **Ontology:** new classes `StateMachine`, `MachineState`, `MachineSignal`, `Transition`, `MachineCheck` and `MachineFinding`; new enum `MachineFault`; new type `MachineName`; `RoleName` gains `machinist`; `CritiqueTarget` gains `machine`. `Idea`, `IdeaRevision` and `GenerationFailure` gain optional slots, `Generation` gains `check_role_digest` and `retired_parents`.
- **Reproducibility:** the machinist's role digest is pinned on each `Generation` next to the generator's. Older records still load: their ideas simply have no machine.
- **Resumability:** a generation or mutation started before this change can't be resumed after it, because the generator and mutator digests change; the existing mismatch rule refuses it. A debate of an older generation still runs, and its ideas show no machine.
- **Lineage:** the head is now round 6 (signed off 2026-11-30), and its top two survivors are still the Kriegsspiel requiem and the church zoetrope. Round 7, the first round made under this change, carries no parent, because round 6's survivors have no machine. The requiem and the zoetrope live on only through their children.
- **Scheduled runs:** they're paused (2026-11-30) over idea quality and cost. This change is proved by a scratch generation (task 7.1) before they resume.
- **Cost:** one machinist call per idea, two when retried, on `claude-sonnet-5-5`, plus a longer generator answer. Small against a round's $3 to $4.
