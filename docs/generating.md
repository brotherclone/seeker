# Generating ideas

The generator role turns each draw of a batch into one idea: a single sentence of the form "a/an X that does Y because Z", how each of the three cards was read, and the state machine behind it.

```
uv run seeker-generate run --seed 7 --dry-run          # see exactly what the model would see; free
uv run seeker-generate run --seed 7 --scratch          # a real run, written to generations/scratch/
uv run seeker-generate run --batch batches/2026-11-04-round-1.yaml --label round-1-literal
```

## Readings

`--reading` sets how freely the cards may be interpreted. It's the one variable round 2 changes.

| Reading | Cards mean… |
|---|---|
| `literal` (default) | exactly what they name |
| `loose` | their spirit as well as their letter |
| `metaphorical` | something they evoke, and the card readings say what |

Only the chosen reading's guidance reaches the prompt. To compare readings fairly, run the same `--batch` file once per reading.

## The machine

Every idea carries a `StateMachine`. Y must be what the machine does. A primitive machine counts; a person following rules doesn't. The machine has:
- a `substrate`: what runs the transitions, such as a cam and ratchet, a circuit, an RP2040 or a Python process;
- 2 to 16 states, each with what it means in the piece, and an initial state;
- 1 to 12 inputs, each saying where it comes from (a sensor, a performer, a clock, a die);
- 1 to 12 outputs, each saying what it drives;
- its transitions, at most 48: from a state, on an input, to a state, emitting outputs.

It's checked twice before the idea is recorded:
1. **Locally, with no call.** Names are unique, every name used is declared, every state is reachable from the initial state, every input fires something, every output is emitted, and there's at most one transition per state and input. Chance enters as an input (`die_roll`), never as two transitions. Every problem is reported at once, and the answer uses the generator's one retry.
2. **By the machinist** (`prompts/machinist.yaml`, Sonnet 5.5 at medium effort, no search). It passes the machine or names its faults: `incoherent`, `not_load_bearing`, `trivial`, `human_executed`, `reskin` or `artifact_as_subject`. A rejection uses the same one retry, with the findings as feedback. A draft rejected twice becomes a `GenerationFailure` that keeps the rejecting `MachineCheck`.

**The reskin rule.** When the machine comes from a card's mechanism, the idea must grow it: add a dimension of states the source lacks, or let an input choose among transitions the source runs in a fixed order. A zoetrope is a ring counter. A zoetrope with a soldier on the strip instead of a horse is the same ring counter, so it's a reskin. A drum of strips where rotation steps the frame and a sensor picks the strip adds a second axis of states, the way a wavetable synth moves through stored waveforms, so it passes.

**Historical cards are mechanism or metaphor, never the subject.** An idea doesn't rebuild, re-stage, screen or perform a historical artifact. At `literal`, the card means the artifact's actual mechanism (Oramics: an optical waveform drawn on film and read by a photocell), not its story or look.

The summary lists every draft the machinist rejected, with its findings, and counts them. A run where it rejected nothing is visible that way. `--dry-run` also prints the machinist's system prompt.

## The role file

`prompts/generator.yaml` is the generator, validated as a `Role`:
- the model;
- the persona;
- the standing rules;
- one guidance text per reading;
- the token limit and effort (`low` to `max`; the generator uses `high`).

Edit it freely. Every generation records the file's SHA-256, so each result can be traced to the exact prompt that produced it. Use `--dry-run` to see the rendered prompts before spending anything.

## Records and resume

| Flag | Writes to | Git |
|---|---|---|
| `--label NAME` | `generations/<date>-<NAME>.yaml` | commit it (experiment log) |
| `--out PATH` | anywhere | your call |
| `--scratch` | `generations/scratch/<date>-<seed>-<reading>.yaml` | ignored |

A record embeds the whole draw batch and pins:
- the reading;
- the model;
- the role-file digest, and the machinist's as `check_role_digest`;
- the git commit, marked `-dirty` if there were uncommitted changes.

It's rewritten after every draw. If a run is interrupted, rerun the same command: it picks up the record and generates only the missing positions. If the batch, reading, model, role file or machinist file differ, the rerun is refused rather than mixing inputs. A generation started before machines were required can't be resumed.

If an answer is invalid (two sentences, too long, wrong cards), the model is asked once more with the problems listed. If it fails again, the draw is recorded as a failure and the batch moves on. A resume retries failed draws.

## Cost

Every idea and failure records the tokens its calls used, including the retry and the machinist's checks, split into input, output, cache-read and cache-write tokens. Each recorded `MachineCheck` holds the usage of every machinist call made for its draw. The record's `estimated_cost_usd` prices those checks at the machinist's model, and the rest at the generator's, with the table in `seeker.yaml`.

Prices are data, so update them there when they change. A role whose model has no price is refused before any call is made. The system prompt is cached, so draws 2 to 12 mostly read it from the cache.

A 12-draw batch on Opus was estimated at around $0.15 before machines; the machine roughly doubles the generator's answer, and the machinist adds one Sonnet call per idea (two when it rejects).

## The model backend

Every role calls Claude through `claude -p` on the Claude subscription you are logged in to (`model_backend: claude-cli`, the default). Install Claude Code and run `claude` once to log in with your Claude account. Each call is one headless process run in an empty temporary folder, with no settings, plugins, hooks, MCP servers or saved session, and no tools except web search for the prosecutor. The answer shape is passed with `--json-schema`, the role's effort with `--effort`, and its output limit as `CLAUDE_CODE_MAX_OUTPUT_TOKENS`.

Claude Code bills an API key in preference to your login whenever one reaches it. So `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and the Bedrock, Vertex and Foundry switches are removed from the process's environment, and if Claude Code still reports an API key (for example a Claude Code login to a Console account), the call is stopped before its request is sent and fails with `ApiKeyInUse`.

- **Finding `claude`:** `CLAUDE_BIN` in the environment or `.env`, else `claude_cli.binary` in `seeker.yaml`, else `PATH`, else `~/.local/bin`, `~/.claude/local` and Homebrew.
- **Logging in without the Keychain:** put `CLAUDE_CODE_OAUTH_TOKEN=...` from `claude setup-token` in `.env`. It is passed to the process only.
- **Cost:** recorded usage and `estimated_cost_usd` are still priced from the table in `seeker.yaml`, now counting every model call the process made, the web search's own included. Nothing is billed per token, but `budget_usd` still caps how much of the subscription one run uses.
- **Differences from the API:** the search tool version (`search_tool`) can't be chosen, since Claude Code picks its own, and `max_searches` is not a hard limit: the prosecutor's call gets a turn limit of its searches plus four. A retry sends the rejected answer and the feedback after the prompt in one message.

To bill the API on purpose, set `model_backend: api`. Then set `ANTHROPIC_API_KEY`, or put `ANTHROPIC_API_KEY=...` in `.env` next to `seeker.yaml` (git-ignored), or in the Keychain. Never put the key in `seeker.yaml`: the config refuses it.
