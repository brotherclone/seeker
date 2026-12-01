# Mutating survivors

`seeker-mutate` turns the survivors of a finished debate run into the next round: new child ideas plus the survivors themselves, written as an ordinary `Generation` that `seeker-debate` debates and ranks.

```
uv run seeker-mutate debates/2026-11-14-round-1-literal.yaml --dry-run    # every planned draw and prompt; free
uv run seeker-mutate debates/2026-11-14-round-1-literal.yaml --out generations/2026-11-16-round-2-literal.yaml
uv run seeker-debate generations/2026-11-16-round-2-literal.yaml --out debates/2026-11-16-round-2-literal.yaml
uv run seeker-debate report debates/2026-11-16-round-2-literal.yaml
```

One command makes one round. A run whose tournament didn't finish (it stopped at the budget, ran with `--no-tournament`, or was skipped) is refused.

## Budget

Mutation checks the generation's recorded spend before each child's model call. Once the spend reaches the budget, mutation stops without making the call: it saves the generation with `stop_reason: budget` and exits with status 3, the same status as a debate stopped at its budget. The budget is `budget_usd` in `seeker.yaml` ($5 by default), or `--budget`. Mutation costs about $0.60, so only a low `--budget` or a scheduled round's shared cap stops it.

```
uv run seeker-mutate debates/2026-11-14-round-1-literal.yaml --out generations/round-2.yaml --budget 0.30   # stops early, exit 3
uv run seeker-mutate debates/2026-11-14-round-1-literal.yaml --out generations/round-2.yaml --budget 2      # resumes the missing children
```

A resume with more budget makes only the missing children and clears `stop_reason` when it finishes. `seeker-debate` refuses a generation that is still stopped at its budget, and names the command to resume it. The scheduled run (`docs/scheduling.md`) passes each round's mutation the whole cap for that trigger.

## What each survivor gets

For each survivor, in survivor order:

| Positions | Kind | What it is |
|---|---|---|
| 1-2 | `reworking` | The parent's own three cards. The mutator reads the parent's final statement, its critiques and the advocate's replies, and writes a *different* idea that answers the strongest objection. The second reworking is shown the first and must go elsewhere. |
| 3-4 | `card_swap` | One non-constraint card is replaced by a seeded card from the same deck, once per non-constraint axis. The draw keeps its shape and home field; if the replaced card was the only one listing the home field, the replacement lists it too. No swapped-in card is one already in round 1 or the plan. |

With three survivors that is 12 children. Then each survivor with a machine is **carried** (positions 13-15): copied with a `carried` lineage and no model call. A survivor without one, which is every survivor from before machines were required, is **retired** instead: its children are still made, it isn't carried, and the generation lists its parent-run position in `retired_parents`. When the survivor was revised, the revision's machine decides. Round 7, the first round after the change, carries no parent: round 6's three survivors are retired. `seeker-debate` copies their debates from the parent run instead of debating them again, so round 2 ranks 15 entrants and shows whether any child beat its parent. The exception is a carried idea whose prior art was never checked: its prosecution has no search report (every record before round 3), a search error, or a none-found from searches that returned nothing. `seeker-debate` debates that idea again, once, so a stale "no prior art found" cannot carry it through later rounds. The dry run names it, and the report marks it `carried #N, debated again`.

`mutation.reworkings` in `seeker.yaml` sets how many reworkings each parent gets (default 2).

## The mutator

`prompts/mutator.yaml`: Opus 5.5 at high effort, with the generator's persona and reading guidance, so the voice that wrote the round writes the next. Its output is checked exactly like the generator's: one sentence in the X/Y/Z form, one reading per card of the child's own draw, a machine checked locally and by the machinist, one retry, then a recorded failure. The mutated generation pins the machinist's digest as `check_role_digest`.

A reworking's prompt shows the parent's final machine (or that it has none) and marks the critiques that targeted it. The second reworking is shown the first one's statement and machine, and must change the subject, behavior or machine. A reworking that keeps the parent's machine with new meanings is rejected as a `reskin`.

## Lineage and reproducibility

- Every child `Idea` carries a `Lineage`: its parent's position in the parent run, its `MutationKind`, and for a swap the axis and the replaced card.
- The mutated `Generation` carries a `MutationOrigin`: the parent run's path and SHA-256, the mutation seed (default: the parent run's tournament seed; set it with `--seed`) and the round number.
- The draws are a pure function of the parent run, the seed and the decks. A resume with a different parent file, seed, mutator file, machinist file, model or deck set is refused, naming what changed. A resume retries failed children and skips the rest.
- `seeker-debate` checks the parent run against the pinned digest before copying carried debates. Carried debates are not charged to the new run. A carried idea debated again is charged, like a child.

## Cost

About $0.60 for 12 Opus mutator calls. Debating the 12 children costs about $1.40, and the two-order tournament about $1.50 (120 judge calls), so a round 2 is about $3.50 in all.
