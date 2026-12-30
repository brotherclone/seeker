/* Generated from schema/generated/seeker.schema.json by scripts/gen-types.mjs. Do not edit; run `npm run types`. */

/**
 * The creative fields Seeker draws ideas from. A card belongs to every field it lists; a card listing none is cross-cutting and applies to all fields. Cards spanning several fields are the bridges between literatures that literature-based discovery looks for.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "CreativeField".
 */
export type CreativeField = "music" | "visual-art" | "film" | "electronics" | "writing" | "comics" | "games";
/**
 * The score axis this verdict or rating is on.
 */
export type ScoreAxis = "novelty" | "feasibility" | "promise";
/**
 * The score axis this verdict or rating is on.
 */
export type ScoreAxis1 = "novelty" | "feasibility" | "promise";
/**
 * The score axis this verdict or rating is on.
 */
export type ScoreAxis2 = "novelty" | "feasibility" | "promise";
/**
 * Who or what added a work to the vault, so hand-captured works can be told apart from ones agents found or imported in bulk.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "CaptureSource".
 */
export type CaptureSource = "gabe" | "prosecutor" | "import";
/**
 * Which role in the pipeline this is.
 */
export type RoleName =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * How badly the critic says the idea fails.
 */
export type Severity = "fatal" | "serious" | "minor";
/**
 * Which part of the idea the critique says fails.
 */
export type CritiqueTarget = "subject" | "behavior" | "rationale" | "card_reading" | "machine" | "constraint";
/**
 * Which part of an idea a critique says fails. Naming the part keeps a critique from being a general complaint.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "CritiqueTarget".
 */
export type CritiqueTarget1 = "subject" | "behavior" | "rationale" | "card_reading" | "machine" | "constraint";
/**
 * What the advocate did with the idea.
 */
export type DefenseOutcome = "defended" | "revised" | "withdrawn";
/**
 * The critic role whose critique this reply answers.
 */
export type RoleName1 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * Whether the advocate concedes or rebuts the critique.
 */
export type DefenseMove = "concede" | "rebut";
/**
 * Which fault the finding names.
 */
export type MachineFault =
  "incoherent" | "not_load_bearing" | "trivial" | "human_executed" | "reskin" | "artifact_as_subject";
/**
 * Which role in the pipeline this is.
 */
export type RoleName2 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * Which role in the pipeline this is.
 */
export type RoleName3 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * Why a debate run stopped before or after finishing.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "StopReason".
 */
export type StopReason = "finished" | "budget" | "no_tournament";
/**
 * The score axis this verdict or rating is on.
 */
export type ScoreAxis3 = "novelty" | "feasibility" | "promise";
/**
 * How the advocate answers one critique.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DefenseMove".
 */
export type DefenseMove1 = "concede" | "rebut";
/**
 * What the advocate does with the idea after answering every critique.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DefenseOutcome".
 */
export type DefenseOutcome1 = "defended" | "revised" | "withdrawn";
/**
 * The creative fields Seeker draws ideas from. A card belongs to every field it lists; a card listing none is cross-cutting and applies to all fields. Cards spanning several fields are the bridges between literatures that literature-based discovery looks for.
 */
export type CreativeField1 = "music" | "visual-art" | "film" | "electronics" | "writing" | "comics" | "games";
/**
 * How much effort a model puts into a response, as the Claude API's output_config.effort. Higher effort is more thorough, slower and costlier.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Effort".
 */
export type Effort = "low" | "medium" | "high" | "xhigh" | "max";
/**
 * How the idea was made from its parent.
 */
export type MutationKind = "reworking" | "card_swap" | "carried";
/**
 * Which role in the pipeline this is.
 */
export type RoleName4 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * How the idea was made from its parent.
 */
export type MutationKind1 = "reworking" | "card_swap" | "carried";
/**
 * How freely the cards may be interpreted.
 */
export type Reading = "literal" | "loose" | "metaphorical";
/**
 * Which role in the pipeline this is.
 */
export type RoleName5 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * The creative fields Seeker draws ideas from. A card belongs to every field it lists; a card listing none is cross-cutting and applies to all fields. Cards spanning several fields are the bridges between literatures that literature-based discovery looks for.
 */
export type CreativeField2 = "music" | "visual-art" | "film" | "electronics" | "writing" | "comics" | "games";
/**
 * The agent roles in Seeker's pipeline. Each role is defined by a YAML file in prompts/. The generator states ideas; the critics, advocate and judge debate and rank them; the mutator breeds new ideas from the survivors.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "RoleName".
 */
export type RoleName6 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * What the advocate did with the idea.
 */
export type DefenseOutcome2 = "defended" | "revised" | "withdrawn";
/**
 * The agent roles in Seeker's pipeline. Each role is defined by a YAML file in prompts/. The generator states ideas; the critics, advocate and judge debate and rank them; the mutator breeds new ideas from the survivors.
 */
export type RoleName7 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * How badly the critic says the idea fails.
 */
export type Severity1 = "fatal" | "serious" | "minor";
/**
 * How freely the cards may be interpreted.
 */
export type Reading1 = "literal" | "loose" | "metaphorical";
/**
 * How the trigger ended.
 */
export type ScheduleOutcome = "advanced" | "budget" | "too_soon" | "awaiting_review" | "locked" | "failed";
/**
 * What the machinist found wrong with an idea's machine. A machine with any fault fails its check.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MachineFault".
 */
export type MachineFault1 =
  "incoherent" | "not_load_bearing" | "trivial" | "human_executed" | "reskin" | "artifact_as_subject";
/**
 * How an idea in a mutated generation relates to its parent.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MutationKind".
 */
export type MutationKind2 = "reworking" | "card_swap" | "carried";
/**
 * How freely the generator may interpret the cards it is dealt. Round 1 reads literally; round 2 varies only this setting.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Reading".
 */
export type Reading2 = "literal" | "loose" | "metaphorical";
/**
 * How freely the cards may be interpreted.
 */
export type Reading3 = "literal" | "loose" | "metaphorical";
/**
 * How much effort the model puts into each call of this role. This is the API's output_config.effort, which replaced sampling temperature.
 */
export type Effort1 = "low" | "medium" | "high" | "xhigh" | "max";
/**
 * The agent roles in Seeker's pipeline. Each role is defined by a YAML file in prompts/. The generator states ideas; the critics, advocate and judge debate and rank them; the mutator breeds new ideas from the survivors.
 */
export type RoleName8 =
  "generator" | "prosecutor" | "skeptic" | "taste_critic" | "advocate" | "judge" | "mutator" | "machinist";
/**
 * Which version of the web search tool a role is offered. The version decides whether the model reads results directly or through code it writes.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SearchTool".
 */
export type SearchTool = "basic" | "filtered";
/**
 * How freely the cards may be interpreted.
 */
export type Reading4 = "literal" | "loose" | "metaphorical";
/**
 * Where the round stands, inferred from its records.
 */
export type RoundStatus = "complete" | "running" | "stopped_at_cap";
/**
 * Where one round of a lineage stands, as read from its records. Inferred, never stored by the engine.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "RoundStatus".
 */
export type RoundStatus1 = "complete" | "running" | "stopped_at_cap";
/**
 * How one trigger of the scheduled run ended.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ScheduleOutcome".
 */
export type ScheduleOutcome1 = "advanced" | "budget" | "too_soon" | "awaiting_review" | "locked" | "failed";
/**
 * The separate axes ideas are judged on. Each axis keeps its own rating; they are never blended into one score.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ScoreAxis".
 */
export type ScoreAxis4 = "novelty" | "feasibility" | "promise";
/**
 * How badly a critic says an idea fails. Critics set it themselves, so the judge never sees it.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Severity".
 */
export type Severity2 = "fatal" | "serious" | "minor";
/**
 * Who or what added the work to the vault.
 */
export type CaptureSource1 = "gabe" | "prosecutor" | "import";
/**
 * What form the work takes.
 */
export type WorkKind =
  | "piece"
  | "recording"
  | "instrument"
  | "software"
  | "game"
  | "publication"
  | "performance"
  | "installation"
  | "paper"
  | "product"
  | "other";
/**
 * What sort of thing a captured work is. Coarse on purpose: the cards a work links say what it is about, the kind says what form it takes.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "WorkKind".
 */
export type WorkKind1 =
  | "piece"
  | "recording"
  | "instrument"
  | "software"
  | "game"
  | "publication"
  | "performance"
  | "installation"
  | "paper"
  | "product"
  | "other";

/**
 * Every deck a run draws from. Card ids are unique across the whole set and the set must include the required starting axes: technique, medium, historical-artifact, constraint and domain.
 */
export interface Seeker {
  /**
   * Every deck in the set, one per axis.
   *
   * @minItems 1
   */
  decks: [Deck, ...Deck[]];
}
/**
 * All the cards on one axis of the morphological box, loaded from one file in decks/. Axes are independent, so cards from different decks combine freely.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Deck".
 */
export interface Deck {
  /**
   * The axis this deck holds; must match the deck file's name.
   */
  axis: string;
  /**
   * The cards on this axis, in a meaningful order.
   *
   * @minItems 1
   */
  cards: [Card, ...Card[]];
  /**
   * One line on what the axis contributes to a draw.
   */
  description: string;
  /**
   * Human-readable name, as it should appear in prompts and reports.
   */
  name: string;
}
/**
 * One topic card, the atom of a draw. A draw takes one card from each of several decks and asks whether the collision is a real idea.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Card".
 */
export interface Card {
  /**
   * The creative fields the card belongs to. Empty means cross-cutting: the card applies to every field.
   */
  fields?: CreativeField[] | null;
  /**
   * The card's stable identifier, unique across the deck set.
   */
  id: string;
  /**
   * Human-readable name, as it should appear in prompts and reports.
   */
  name: string;
  /**
   * Optional clarification of what the card means or excludes.
   */
  note?: string | null;
  /**
   * Other names for the card in specialist literatures, used to expand prior-art searches. Must not repeat the name or each other, case-insensitively.
   */
  synonyms?: string[] | null;
  /**
   * Free-form labels outside the creative-field vocabulary.
   */
  tags?: string[] | null;
}
/**
 * On one axis: how often the idea shown as A won, and how often a pair's two orders disagreed.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "AxisBias".
 */
export interface AxisBias {
  /**
   * Comparisons won by the idea shown first, as A.
   */
  a_wins: number;
  axis_name: ScoreAxis;
  /**
   * Comparisons with a verdict on this axis.
   */
  judged: number;
  /**
   * Pairs judged in both orders. Absent when each pair was judged once.
   */
  pairs?: number | null;
  /**
   * Pairs whose two orders named different winners. Absent when each pair was judged once.
   */
  splits?: number | null;
}
/**
 * An idea's place on one score axis among its round's rated ideas. Ranks are never combined across axes or compared across rounds.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "AxisRank".
 */
export interface AxisRank {
  axis_name: ScoreAxis1;
  /**
   * The idea's 1-based place on this axis among the round's rated ideas.
   */
  rank: number;
  /**
   * How many of the round's ideas were rated on this axis.
   */
  rated_count: number;
}
/**
 * The judge's verdict on one score axis of one comparison.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "AxisVerdict".
 */
export interface AxisVerdict {
  axis_name: ScoreAxis2;
  /**
   * The judge's one-sentence reason for the verdict.
   */
  ruling: string;
  /**
   * The position of the idea that won on this axis.
   */
  winner: number;
}
/**
 * How the generator interpreted one drawn card. Under a metaphorical reading this is the only record of what a card was taken to mean.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "CardReading".
 */
export interface CardReading {
  /**
   * The card being interpreted, referenced by card id.
   */
  card: string;
  /**
   * One line on how the card was taken in this idea.
   */
  interpretation: string;
}
/**
 * How one carried parent's children did against it within one round.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ChildYield".
 */
export interface ChildYield {
  /**
   * How many of those children have a higher promise rating than the parent in this same round. Ladders reset each round, so this never compares across rounds.
   */
  beat_parent: number;
  /**
   * The parent's non-carried children in this round.
   */
  children: number;
  /**
   * The parent idea's position in the parent debate run.
   */
  parent_position: number;
}
/**
 * One piece of prior-art evidence: a web page the prosecutor's searches returned, or a work already in the vault's catalog.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Citation".
 */
export interface Citation {
  /**
   * A captured work cited as prior art, referenced by work id.
   */
  cited_work?: string | null;
  /**
   * The cards of the idea's draw that the cited work already embodies, referenced by card id.
   */
  embodied_cards?: string[] | null;
  /**
   * One sentence on how close the cited work is to the idea.
   */
  relevance: string;
  /**
   * The work's title as its creators give it.
   */
  title: string;
  /**
   * Where the work can be found or was captured from.
   */
  url?: string | null;
}
/**
 * One blind pairwise judgment between two debated ideas, with a winner on each score axis.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Comparison".
 */
export interface Comparison {
  /**
   * True when the judge gave no valid answer even after a retry; ratings are unchanged.
   */
  failed?: boolean | null;
  /**
   * The position of the idea shown to the judge as A.
   */
  first: number;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * The position of the idea shown to the judge as B.
   */
  second: number;
  usage: Usage;
  /**
   * One verdict per score axis; empty when the comparison failed.
   *
   * @maxItems 3
   */
  verdicts?: [] | [AxisVerdict] | [AxisVerdict, AxisVerdict] | [AxisVerdict, AxisVerdict, AxisVerdict] | null;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * One critic's attack on one idea, naming the part that fails, how badly, and the failure in one sentence.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Critique".
 */
export interface Critique {
  /**
   * The reasoning behind a critique or a reply.
   */
  argument: string;
  /**
   * The evidence a prior-art critique rests on.
   */
  citations?: Citation[] | null;
  /**
   * The specific failure, in one sentence that says something the idea's statement does not.
   */
  failure: string;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * True when the prosecutor searched and found no prior art. Such a critique carries no citations and is minor.
   */
  none_found?: boolean | null;
  role_name: RoleName;
  /**
   * What the role's web searches returned, failures included. Present on critiques, and on debate failures, from roles that search; absent on others and on records written before search outcomes were recorded.
   */
  search?: SearchReport | null;
  severity: Severity;
  target: CritiqueTarget;
  /**
   * The card whose reading fails, when the target is a card reading.
   */
  target_card?: string | null;
  usage: Usage1;
}
/**
 * What one critique's web searches returned: how many results came back and every search that failed. A none_found with no results or with errors is unverified.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SearchReport".
 */
export interface SearchReport {
  /**
   * Search results returned across the critique's calls, counted as returned, not as distinct URLs.
   */
  results_returned: number;
  /**
   * Every search that failed during the critique's calls.
   */
  search_errors?: SearchError[] | null;
}
/**
 * One web search that failed during a critique's calls, by its code and what it said.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SearchError".
 */
export interface SearchError {
  /**
   * The search tool's error code, such as max_uses_exceeded, or search_code_failed when code running the searches stopped with an error.
   */
  error_code: string;
  /**
   * What the failure said: the error code again for a tool error, or the code's stderr for a failed search script.
   */
  error_message: string;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage1 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * One idea's round of debate: the critiques it faced, the advocate's defense, and the statement that goes on to compete.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Debate".
 */
export interface Debate {
  /**
   * For a debate copied from the parent run with a carried idea, the position it had in the parent run.
   */
  carried_from?: number | null;
  /**
   * The critiques the idea faced, in role order. Fewer than three means a critic failed and is recorded as a debate failure.
   *
   * @minItems 1
   * @maxItems 3
   */
  critiques: [Critique] | [Critique, Critique] | [Critique, Critique, Critique];
  defense: Defense;
  /**
   * The statement that competes, the revision's when the idea was revised.
   */
  final_statement: string;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
}
/**
 * The advocate's answer to the critiques.
 */
export interface Defense {
  /**
   * The Claude model the role runs on.
   */
  model: string;
  outcome: DefenseOutcome;
  /**
   * One reply per critique, in critique order.
   *
   * @minItems 1
   * @maxItems 3
   */
  replies: [Reply] | [Reply, Reply] | [Reply, Reply, Reply];
  /**
   * The restated idea, present exactly when the outcome is revised.
   */
  revision?: IdeaRevision | null;
  usage: Usage3;
}
/**
 * The advocate's answer to one critique.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Reply".
 */
export interface Reply {
  answers: RoleName1;
  /**
   * The reasoning behind a critique or a reply.
   */
  argument: string;
  move: DefenseMove;
}
/**
 * An idea restated by the advocate to survive its critiques, in the same one-sentence form and from the same draw.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "IdeaRevision".
 */
export interface IdeaRevision {
  /**
   * The Y of the statement, meaning what the thing does.
   */
  behavior: string;
  /**
   * What the idea computes. Required of new ideas; absent on ideas recorded before machines were required.
   */
  machine?: StateMachine | null;
  /**
   * The machinist's check of the machine.
   */
  machine_check?: MachineCheck | null;
  /**
   * The Z of the statement, meaning why the idea works or matters, as a real reason rather than a restatement.
   */
  rationale: string;
  /**
   * The idea as one sentence of the form "a/an X that does Y because Z", at most 60 words.
   */
  statement: string;
  /**
   * The X of the statement, meaning the thing being made.
   */
  subject: string;
}
/**
 * What an idea computes: the substrate that runs it, its states, the inputs that move it and the outputs it drives. A primitive machine counts; a person following rules does not.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "StateMachine".
 */
export interface StateMachine {
  /**
   * The state the machine starts in; one of its states.
   */
  initial_state: string;
  /**
   * What moves the machine, 1 to 12, each saying where it comes from.
   *
   * @minItems 1
   * @maxItems 12
   */
  inputs:
    | [MachineSignal]
    | [MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ];
  /**
   * What the machine drives, 1 to 12, each saying what it drives.
   *
   * @minItems 1
   * @maxItems 12
   */
  outputs:
    | [MachineSignal]
    | [MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal, MachineSignal]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ]
    | [
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal,
        MachineSignal
      ];
  /**
   * The machine's states, 2 to 16.
   *
   * @minItems 2
   * @maxItems 16
   */
  states:
    | [MachineState, MachineState]
    | [MachineState, MachineState, MachineState]
    | [MachineState, MachineState, MachineState, MachineState]
    | [MachineState, MachineState, MachineState, MachineState, MachineState]
    | [MachineState, MachineState, MachineState, MachineState, MachineState, MachineState]
    | [MachineState, MachineState, MachineState, MachineState, MachineState, MachineState, MachineState]
    | [MachineState, MachineState, MachineState, MachineState, MachineState, MachineState, MachineState, MachineState]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ]
    | [
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState,
        MachineState
      ];
  /**
   * What carries out the machine's transitions, mechanical, electrical or software.
   */
  substrate: string;
  /**
   * The machine's moves, at most one per state and input, at most 48.
   *
   * @minItems 1
   * @maxItems 48
   */
  transitions: [Transition, ...Transition[]];
}
/**
 * One input or output of an idea's machine: its name, and where it comes from (a sensor, a performer, a clock, a die) or what it drives.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MachineSignal".
 */
export interface MachineSignal {
  /**
   * What a state is in the piece, where an input comes from, or what an output drives.
   */
  meaning: string;
  /**
   * The signal's name, unique among the machine's inputs and outputs.
   */
  signal_name: string;
}
/**
 * One state of an idea's machine, with what it means in the piece.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MachineState".
 */
export interface MachineState {
  /**
   * What a state is in the piece, where an input comes from, or what an output drives.
   */
  meaning: string;
  /**
   * The state's name, unique among the machine's states.
   */
  state_name: string;
}
/**
 * One move of an idea's machine: from a state, on an input, to a state, with the outputs it emits.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Transition".
 */
export interface Transition {
  /**
   * The outputs the transition emits, possibly none.
   */
  emits?: string[] | null;
  /**
   * The state the transition leaves.
   */
  from_state: string;
  /**
   * The input that fires the transition.
   */
  on_input: string;
  /**
   * The state the transition enters.
   */
  to_state: string;
}
/**
 * The machinist's answer on one machine: whether it passed, each fault found, and the model and tokens the check used.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MachineCheck".
 */
export interface MachineCheck {
  /**
   * Each fault the machinist found, empty when the machine passed.
   */
  machine_findings?: MachineFinding[] | null;
  /**
   * Whether the machine passed; true exactly when there are no findings.
   */
  machine_passed: boolean;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  usage: Usage2;
}
/**
 * One fault the machinist found in a machine, in one sentence.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MachineFinding".
 */
export interface MachineFinding {
  fault: MachineFault;
  /**
   * The fault in this machine, in one sentence.
   */
  finding: string;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage2 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage3 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * A debate role that produced no valid answer for one idea, even after a retry.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DebateFailure".
 */
export interface DebateFailure {
  /**
   * When the advocate fails, the critiques it would have answered. The idea does not compete, but they are kept so every call made stays recorded.
   */
  discarded_critiques?: Critique[] | null;
  /**
   * Why a role produced no valid answer, even after a retry.
   */
  failure_reason: string;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  role_name: RoleName2;
  /**
   * What the role's web searches returned, failures included. Present on critiques, and on debate failures, from roles that search; absent on others and on records written before search outcomes were recorded.
   */
  search?: SearchReport | null;
  usage: Usage4;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage4 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * One debate over a recorded generation: its pinned inputs, every debate and failure, the tournament, and its usage and estimated cost.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DebateRun".
 */
export interface DebateRun {
  /**
   * The estimated spend at which the run stops cleanly, in US dollars.
   */
  budget_usd: number;
  /**
   * Digest of the works catalog when the run started. It may change during the run, because the prosecutor's finds are added to the catalog.
   */
  catalog_digest: string;
  /**
   * Roles that produced no valid answer, in position then role order.
   */
  debate_failures?: DebateFailure[] | null;
  /**
   * The finished debates, in position order.
   */
  debates?: Debate[] | null;
  /**
   * The total usage priced with the configured price table. It is an estimate, because prices change and are kept as data.
   */
  estimated_cost_usd: number;
  /**
   * SHA-256 of the generation record's bytes, so a changed input is caught on resume.
   */
  generation_digest: string;
  /**
   * The generation record debated, relative to the repository root when inside it.
   */
  generation_path: string;
  /**
   * The repository commit the generation ran from, when known.
   */
  git_commit?: string | null;
  /**
   * The digest of every debate role file the run used.
   *
   * @minItems 5
   * @maxItems 5
   */
  role_digests: [RoleDigest, RoleDigest, RoleDigest, RoleDigest, RoleDigest];
  /**
   * When the run first started.
   */
  started_at: string;
  /**
   * Why the run or mutation last stopped early or finished; absent while it is running, and on a generation that finished.
   */
  stop_reason?: StopReason | null;
  /**
   * The ranking of the debated ideas, once it has started.
   */
  tournament?: Tournament | null;
  /**
   * The integer that pairings, A/B order and objection order are derived from.
   */
  tournament_seed: number;
  usage: Usage5;
}
/**
 * The digest of one role file a run used.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "RoleDigest".
 */
export interface RoleDigest {
  /**
   * SHA-256 of the role file's bytes, so any prompt edit is visible.
   */
  role_digest: string;
  role_name: RoleName3;
}
/**
 * The ranking of a run's debated ideas: the comparisons made, the per-axis Elo ratings they produce, and the survivors.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Tournament".
 */
export interface Tournament {
  /**
   * True when every scheduled pair is judged twice, as A/B and then as B/A, so the judge's preference for one position cancels out. Absent in tournaments recorded before two-order judging, which means false.
   */
  both_orders?: boolean | null;
  /**
   * The comparisons made, in schedule order.
   */
  comparisons?: Comparison[] | null;
  /**
   * The positions of the ideas that competed, in position order.
   */
  entrants?: number[] | null;
  /**
   * The rating every entrant starts at, on every axis.
   */
  initial_rating: number;
  /**
   * How far one comparison moves a rating (the Elo K).
   */
  k_factor: number;
  /**
   * The most comparisons the tournament may schedule.
   */
  max_comparisons: number;
  /**
   * The most survivors one family may hold. Absent means no cap, as in tournaments recorded before families.
   */
  max_survivors_per_family?: number | null;
  /**
   * One rating per entrant per axis, recomputable from the comparisons.
   */
  ratings?: Rating[] | null;
  /**
   * True when fewer than two ideas could compete, so no comparison was made.
   */
  skipped?: boolean | null;
  /**
   * The positions of the top entrants by promise, best first.
   */
  survivors?: number[] | null;
}
/**
 * One idea's Elo rating on one score axis.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Rating".
 */
export interface Rating {
  axis_name: ScoreAxis3;
  /**
   * Comparisons lost on this axis.
   */
  losses: number;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * The Elo rating on this axis after every comparison so far.
   */
  rating: number;
  /**
   * Comparisons won on this axis.
   */
  wins: number;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage5 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * Every deck a run draws from. Card ids are unique across the whole set and the set must include the required starting axes: technique, medium, historical-artifact, constraint and domain.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DeckSet".
 */
export interface DeckSet {
  /**
   * Every deck in the set, one per axis.
   *
   * @minItems 1
   */
  decks: [Deck, ...Deck[]];
}
/**
 * The advocate's answer to every critique of one idea, and what became of the idea.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Defense".
 */
export interface Defense1 {
  /**
   * The Claude model the role runs on.
   */
  model: string;
  outcome: DefenseOutcome;
  /**
   * One reply per critique, in critique order.
   *
   * @minItems 1
   * @maxItems 3
   */
  replies: [Reply] | [Reply, Reply] | [Reply, Reply, Reply];
  /**
   * The restated idea, present exactly when the outcome is revised.
   */
  revision?: IdeaRevision | null;
  usage: Usage3;
}
/**
 * One collision: three cards, one from each of three axes, always including a constraint. The raw material the generator turns into a one-sentence idea.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Draw".
 */
export interface Draw {
  /**
   * The three axes the draw's cards come from, constraint first, then the other two in canonical order (technique, medium, historical-artifact, domain). This is the draw's shape.
   *
   * @minItems 3
   * @maxItems 3
   */
  axes: [string, string, string];
  /**
   * The drawn cards, referenced by card id, one per axis in the same order as axes.
   *
   * @minItems 3
   * @maxItems 3
   */
  drawn_cards: [string, string, string];
  home_field: CreativeField1;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
}
/**
 * A balanced set of draws produced from one seed and one deck set: shapes evenly represented, no card repeated, home fields rotating through the creative fields. Fully reproducible from its seed and deck-set digest. A mutated generation's batch is the exception: it is rebuilt from the generation's mutation origin, its seed is the mutation seed, and parent cards repeat by design.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DrawBatch".
 */
export interface DrawBatch {
  /**
   * Digest of the deck set the batch was drawn from. Replaying against decks with a different digest is an error.
   */
  deck_set_digest: string;
  /**
   * The draws in the batch, in position order.
   *
   * @minItems 1
   */
  draws: [Draw, ...Draw[]];
  /**
   * The non-negative integer the draw's random stream is derived from. The same seed, deck content and batch size always produce the same batch.
   */
  seed: number;
}
/**
 * One of an idea's cards, with the deck it came from and how it was read.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "DrawnCard".
 */
export interface DrawnCard {
  /**
   * The card being interpreted, referenced by card id.
   */
  card: string;
  /**
   * The axis, and so the deck, the card was drawn from.
   */
  card_axis: string;
  /**
   * The card's display name.
   */
  card_name: string;
  /**
   * One line on how the card was taken in this idea.
   */
  interpretation: string;
}
/**
 * A position that produced no idea, with the reason and the lineage it would have had.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "FailureEntry".
 */
export interface FailureEntry {
  /**
   * Where the idea came from in the previous round. Absent in round 1.
   */
  lineage_link?: LineageLink | null;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * Why no idea was recorded for this draw.
   */
  reason: string;
}
/**
 * An idea's parent in the previous round, and how it was made from it.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "LineageLink".
 */
export interface LineageLink {
  mutation_kind: MutationKind;
  /**
   * The parent idea's position in the parent debate run.
   */
  parent_position: number;
  /**
   * The round the parent idea competed in.
   */
  parent_round: number;
  /**
   * For a card swap, the parent's card that was replaced, referenced by card id.
   */
  replaced_card?: string | null;
  /**
   * For a card swap, the axis whose card was replaced.
   */
  swapped_axis?: string | null;
}
/**
 * The idea a family descends from: a round-1 idea, or a fresh idea of a later round, named by its generation's round and its position there.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Founder".
 */
export interface Founder {
  /**
   * The founding idea's position in its generation.
   */
  founder_position: number;
  /**
   * The round of the generation that holds the founding idea.
   */
  founder_round: number;
}
/**
 * The role that wrote a mutated generation's fresh ideas from new draws: the generator, pinned by model and role digest.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "FreshOrigin".
 */
export interface FreshOrigin {
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * SHA-256 of the role file's bytes, so any prompt edit is visible.
   */
  role_digest: string;
  role_name: RoleName4;
}
/**
 * One generator pass over a draw batch: the ideas and failures it produced, every input pinned (batch, reading, model, role digest, commit), and its token usage and estimated cost.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Generation".
 */
export interface Generation {
  /**
   * SHA-256 of the machinist's role file, pinned beside the generator's or mutator's. Absent on generations made before machines were required.
   */
  check_role_digest?: string | null;
  draw_batch: DrawBatch1;
  /**
   * The total usage priced with the configured price table. It is an estimate, because prices change and are kept as data.
   */
  estimated_cost_usd: number;
  /**
   * Draws that produced no valid idea, in position order.
   */
  failures?: GenerationFailure[] | null;
  /**
   * The generator role that wrote a mutated generation's fresh ideas. Absent when the generation has none.
   */
  fresh_origin?: FreshOrigin | null;
  /**
   * When the generation started.
   */
  generated_at: string;
  /**
   * The repository commit the generation ran from, when known.
   */
  git_commit?: string | null;
  /**
   * The ideas produced, in draw position order.
   */
  ideas?: Idea[] | null;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * The debate run this generation was bred from, when it is a mutated generation. Absent for generations drawn from a batch.
   */
  mutation?: MutationOrigin | null;
  reading: Reading;
  /**
   * Positions, in the parent debate run, of survivors not carried because they have no machine. Their children are still made.
   */
  retired_parents?: number[] | null;
  /**
   * SHA-256 of the role file's bytes, so any prompt edit is visible.
   */
  role_digest: string;
  role_name: RoleName5;
  /**
   * Why the run or mutation last stopped early or finished; absent while it is running, and on a generation that finished.
   */
  stop_reason?: StopReason | null;
  usage: Usage8;
}
/**
 * The batch the ideas were generated from, embedded so the record stands alone.
 */
export interface DrawBatch1 {
  /**
   * Digest of the deck set the batch was drawn from. Replaying against decks with a different digest is an error.
   */
  deck_set_digest: string;
  /**
   * The draws in the batch, in position order.
   *
   * @minItems 1
   */
  draws: [Draw, ...Draw[]];
  /**
   * The non-negative integer the draw's random stream is derived from. The same seed, deck content and batch size always produce the same batch.
   */
  seed: number;
}
/**
 * A draw for which no valid idea was produced, even after a retry.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "GenerationFailure".
 */
export interface GenerationFailure {
  /**
   * The machinist's check of the machine.
   */
  machine_check?: MachineCheck | null;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * Why no idea was recorded for this draw.
   */
  reason: string;
  usage: Usage6;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage6 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * One idea generated from one draw: a single sentence of the form "a/an X that does Y because Z", its three parts, and how each card was read.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Idea".
 */
export interface Idea {
  /**
   * The Y of the statement, meaning what the thing does.
   */
  behavior: string;
  /**
   * How the generator read each drawn card, in the draw's card order.
   *
   * @minItems 3
   * @maxItems 3
   */
  card_readings: [CardReading, CardReading, CardReading];
  /**
   * The founder of the family this idea belongs to. Absent on a founder itself (a round-1 idea or a fresh idea) and on ideas recorded before families, whose founder mutation traces through their lineage.
   */
  founder?: Founder | null;
  /**
   * Where the idea came from, when it belongs to a mutated generation. Absent for ideas generated straight from a draw.
   */
  lineage?: Lineage | null;
  /**
   * What the idea computes. Required of new ideas; absent on ideas recorded before machines were required.
   */
  machine?: StateMachine | null;
  /**
   * The machinist's check of the machine.
   */
  machine_check?: MachineCheck | null;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * The Z of the statement, meaning why the idea works or matters, as a real reason rather than a restatement.
   */
  rationale: string;
  /**
   * The idea as one sentence of the form "a/an X that does Y because Z", at most 60 words.
   */
  statement: string;
  /**
   * The X of the statement, meaning the thing being made.
   */
  subject: string;
  usage: Usage7;
}
/**
 * Where an idea in a mutated generation came from: its parent in the parent debate run, and how it was made from it.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Lineage".
 */
export interface Lineage {
  mutation_kind: MutationKind1;
  /**
   * The parent idea's position in the parent debate run.
   */
  parent_position: number;
  /**
   * For a card swap, the parent's card that was replaced, referenced by card id.
   */
  replaced_card?: string | null;
  /**
   * For a card swap, the axis whose card was replaced.
   */
  swapped_axis?: string | null;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage7 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * The debate run a mutated generation was bred from, pinned by path and digest, with the seed its card swaps came from and its round number.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "MutationOrigin".
 */
export interface MutationOrigin {
  /**
   * The integer the card swaps are drawn from.
   */
  mutation_seed: number;
  /**
   * SHA-256 of the parent run's bytes, so a changed parent is caught on resume and when its debates are carried.
   */
  parent_run_digest: string;
  /**
   * The parent debate run, relative to the repository root when inside it.
   */
  parent_run_path: string;
  /**
   * Which round of the loop this generation is. A generation drawn from a batch is round 1; each mutation adds one.
   */
  round: number;
}
/**
 * Tokens consumed by the model calls this record accounts for.
 */
export interface Usage8 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * One idea of a round as the viewer shows it: the generation's and the debate's records, plus its lineage, ranks and survival.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "IdeaEntry".
 */
export interface IdeaEntry {
  /**
   * The idea's place on each score axis, separately. Empty when the idea was not rated.
   */
  axis_ranks?: AxisRank[] | null;
  /**
   * The 0-based indexes of the round's comparisons this idea took part in.
   */
  comparison_indexes?: number[] | null;
  /**
   * For a carried idea, the earliest round of its carried chain: where it last competed as something new.
   */
  held_since?: RoundPosition | null;
  home_field: CreativeField2;
  /**
   * The idea's three cards, constraint first, each with its reading.
   */
  idea_cards?: DrawnCard[] | null;
  /**
   * The idea's debate as the debate run recorded it. Absent while the round's debate has not reached it.
   */
  idea_debate?: Debate | null;
  idea_record: Idea1;
  /**
   * Where the idea came from in the previous round. Absent in round 1.
   */
  lineage_link?: LineageLink | null;
  /**
   * The critics that gave no valid critique of this idea.
   */
  missing_roles?: RoleName6[] | null;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * The idea's rating on each score axis, kept separate. Empty when the idea was not rated.
   */
  ratings?: Rating[] | null;
  /**
   * The founder this idea descends from: a round-1 idea, or a fresh idea of a later round. A founder is its own root.
   */
  root_ancestor?: RoundPosition | null;
  /**
   * The idea's place among the round's survivors, when it survived.
   */
  survivor_rank?: number | null;
}
/**
 * One idea's address in a lineage, written III#13 for round 3 position 13.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "RoundPosition".
 */
export interface RoundPosition {
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * The round of the lineage, starting at 1 for the unmutated generation.
   */
  round_number: number;
}
/**
 * One idea generated from one draw: a single sentence of the form "a/an X that does Y because Z", its three parts, and how each card was read.
 */
export interface Idea1 {
  /**
   * The Y of the statement, meaning what the thing does.
   */
  behavior: string;
  /**
   * How the generator read each drawn card, in the draw's card order.
   *
   * @minItems 3
   * @maxItems 3
   */
  card_readings: [CardReading, CardReading, CardReading];
  /**
   * The founder of the family this idea belongs to. Absent on a founder itself (a round-1 idea or a fresh idea) and on ideas recorded before families, whose founder mutation traces through their lineage.
   */
  founder?: Founder | null;
  /**
   * Where the idea came from, when it belongs to a mutated generation. Absent for ideas generated straight from a draw.
   */
  lineage?: Lineage | null;
  /**
   * What the idea computes. Required of new ideas; absent on ideas recorded before machines were required.
   */
  machine?: StateMachine | null;
  /**
   * The machinist's check of the machine.
   */
  machine_check?: MachineCheck | null;
  /**
   * The draw's 1-based position within its batch.
   */
  position: number;
  /**
   * The Z of the statement, meaning why the idea works or matters, as a real reason rather than a restatement.
   */
  rationale: string;
  /**
   * The idea as one sentence of the form "a/an X that does Y because Z", at most 60 words.
   */
  statement: string;
  /**
   * The X of the statement, meaning the thing being made.
   */
  subject: string;
  usage: Usage7;
}
/**
 * A run's position bias per axis, plus the spread of its critics' severities and the advocate's outcomes.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "JudgeHealth".
 */
export interface JudgeHealth {
  /**
   * Position bias on each score axis, in axis order.
   */
  axis_biases?: AxisBias[] | null;
  /**
   * True when every scheduled pair is judged twice, as A/B and then as B/A, so the judge's preference for one position cancels out. Absent in tournaments recorded before two-order judging, which means false.
   */
  both_orders?: boolean | null;
  /**
   * How many of the run's own debates ended with each defense outcome.
   */
  outcome_counts?: OutcomeCount[] | null;
  /**
   * How the run's own prosecutions fared at web search. Absent when no prosecution recorded a search report, as in runs written before search outcomes were recorded.
   */
  search_health?: SearchHealth | null;
  /**
   * Each critic's count at each severity, in prosecutor, skeptic, taste critic order. Carried debates are left out.
   */
  severity_counts?: SeverityCount[] | null;
}
/**
 * How many debates ended with one defense outcome.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "OutcomeCount".
 */
export interface OutcomeCount {
  /**
   * How many there were.
   */
  count: number;
  outcome: DefenseOutcome2;
}
/**
 * How the run's own prosecutions fared at web search: how many got results, how many hit errors, and how many URLs they cited.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SearchHealth".
 */
export interface SearchHealth {
  /**
   * URL citations across the run's own prosecutions.
   */
  citation_count: number;
  /**
   * Prosecutor critiques in the run's own debates.
   */
  prosecutions: number;
  /**
   * Prosecutions that recorded at least one search error.
   */
  with_errors: number;
  /**
   * Prosecutions whose searches returned at least one result.
   */
  with_results: number;
}
/**
 * How many critiques one critic gave at one severity.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SeverityCount".
 */
export interface SeverityCount {
  /**
   * How many there were.
   */
  count: number;
  critic: RoleName7;
  severity: Severity1;
}
/**
 * The index of a lineage's export: its rounds, the schedule's state, and what a review would sign off.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "LineageExport".
 */
export interface LineageExport {
  /**
   * The head's debate run path, as seeker-schedule approve takes it.
   */
  approve_path: string;
  /**
   * When the export was written.
   */
  exported_at: string;
  /**
   * The repository commit the export ran from, when known.
   */
  git_commit?: string | null;
  /**
   * The round of the lineage head the export starts from.
   */
  head_round?: number | null;
  /**
   * The note of the most recent review sign-off, when there is one.
   */
  last_review_note?: string | null;
  reading: Reading1;
  /**
   * The lineage's exported rounds, oldest first.
   */
  round_numbers?: number[] | null;
  schedule_snapshot: ScheduleSnapshot;
}
/**
 * Where the scheduled run stands.
 */
export interface ScheduleSnapshot {
  /**
   * The most recent scheduled trigger. Absent when none is recorded.
   */
  last_run?: ScheduledRun | null;
  /**
   * The earliest time the cadence allows the next round. Absent when the next trigger is due.
   */
  next_due_at?: string | null;
  /**
   * The next round at which the schedule pauses for a review.
   */
  next_review_round: number;
  /**
   * True when the head is at a review point and no review sign-off approves it, so the schedule waits for Gabe.
   */
  review_pending: boolean;
  /**
   * The estimated spend of every scheduled trigger that is not discarded, in US dollars.
   */
  total_spent_usd: number;
}
/**
 * One trigger of the scheduled job: the lineage head it found, how it ended, the files it wrote and what it cost.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ScheduledRun".
 */
export interface ScheduledRun {
  /**
   * The estimated spend at which the run stops cleanly, in US dollars.
   */
  budget_usd: number;
  /**
   * Why this trigger's outputs were discarded.
   */
  discard_note?: string | null;
  /**
   * When Gabe discarded this trigger's outputs. A discarded record is skipped by the missing-output guard and by the cadence check.
   */
  discarded_at?: string | null;
  /**
   * When the trigger finished, whatever its outcome.
   */
  ended_at: string;
  /**
   * The total usage priced with the configured price table. It is an estimate, because prices change and are kept as data.
   */
  estimated_cost_usd: number;
  /**
   * What went wrong, for a failed trigger, or a problem that did not stop it, such as a vault note that could not be written.
   */
  failure_message?: string | null;
  /**
   * The round of the lineage head the trigger started from.
   */
  head_round?: number | null;
  /**
   * The lineage head the trigger started from, relative to the repository root when inside it. Absent when the trigger failed before finding one.
   */
  head_run_path?: string | null;
  schedule_outcome: ScheduleOutcome;
  /**
   * When the run first started.
   */
  started_at: string;
  /**
   * The generation, debate run and report files the trigger wrote or resumed, relative to the repository root when inside it.
   */
  written_paths?: string[] | null;
}
/**
 * The prompt text a role uses for one Reading setting.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ReadingGuidance".
 */
export interface ReadingGuidance {
  /**
   * The prompt text that tells the model how to read the cards at this setting.
   */
  guidance: string;
  reading: Reading3;
}
/**
 * Gabe's sign-off on a lineage head at a review point, pinned by the run's digest, which lets the scheduled run advance past it.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ReviewSignOff".
 */
export interface ReviewSignOff {
  /**
   * What the reviewer wanted remembered about the review, if anything.
   */
  review_note?: string | null;
  /**
   * SHA-256 of the signed-off run's bytes, so a sign-off stops counting if the run changes afterwards.
   */
  reviewed_run_digest: string;
  /**
   * The debate run signed off, relative to the repository root when inside it.
   */
  reviewed_run_path: string;
  /**
   * When the sign-off was recorded.
   */
  signed_at: string;
}
/**
 * One agent role in the pipeline, defined by a versioned YAML file in prompts/: its model, persona, standing instructions and per-reading guidance.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Role".
 */
export interface Role {
  effort: Effort1;
  /**
   * The most output tokens one call of this role may produce.
   */
  max_output_tokens: number;
  /**
   * The most web searches one call of this role may run. Zero means the role is not offered the search tool.
   */
  max_searches?: number | null;
  /**
   * The Claude model the role runs on.
   */
  model: string;
  /**
   * Who the role speaks as, which sets its taste and its blind spots.
   */
  persona: string;
  /**
   * Exactly one guidance text per Reading value.
   *
   * @minItems 3
   * @maxItems 3
   */
  reading_guidance: [ReadingGuidance, ReadingGuidance, ReadingGuidance];
  role_name: RoleName8;
  /**
   * Which web search tool version the role is offered. Set exactly when max_searches is above zero, so a role digest pins the tool version.
   */
  search_tool?: SearchTool | null;
  /**
   * The role's standing instructions and rules.
   */
  system_prompt: string;
}
/**
 * One round of a lineage, exported for the round viewer with every value it shows already derived.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "RoundExport".
 */
export interface RoundExport {
  /**
   * True when every scheduled pair is judged twice, as A/B and then as B/A, so the judge's preference for one position cancels out. Absent in tournaments recorded before two-order judging, which means false.
   */
  both_orders?: boolean | null;
  /**
   * The configured spend cap a round is held to, in US dollars.
   */
  cap_usd: number;
  /**
   * For each carried parent, how its children did. Empty in round 1.
   */
  child_yields?: ChildYield[] | null;
  /**
   * Of those children, how many have a higher promise rating than their parent in the same round. Absent in round 1 and in a round that is not complete.
   */
  children_beating?: number | null;
  /**
   * The non-carried children of the round's carried parents, summed over its child yields. Absent in round 1 and in a round that is not complete.
   */
  children_bred?: number | null;
  /**
   * The comparisons made, in schedule order.
   */
  comparisons?: Comparison[] | null;
  /**
   * The budget the debate run was given, which is what was left of the cap after the generation, in US dollars. Not the cap.
   */
  debate_budget_usd?: number | null;
  /**
   * The debate run's estimated cost, tournament included, in US dollars.
   */
  debate_cost_usd?: number | null;
  /**
   * Roles that produced no valid answer, in position then role order.
   */
  debate_failures?: DebateFailure[] | null;
  /**
   * When the round's debate run started. Absent before it has.
   */
  debated_at?: string | null;
  /**
   * When the generation started.
   */
  generated_at: string;
  /**
   * The generation's estimated cost, mutation included, in US dollars.
   */
  generation_cost_usd: number;
  /**
   * The round's judge health. Absent when it has no tournament yet.
   */
  judge_health?: JudgeHealth | null;
  reading: Reading4;
  /**
   * True when the round is a multiple of the schedule's review_every, so the lineage pauses after it for a review sign-off.
   */
  review_point: boolean;
  /**
   * What the round cost so far: its generation's estimated cost plus its debate run's, in US dollars, held against cap_usd.
   */
  round_cost_usd: number;
  /**
   * The round's generation failures, in position order.
   */
  round_failures?: FailureEntry[] | null;
  /**
   * Every idea of the round, in position order.
   */
  round_ideas?: IdeaEntry[] | null;
  /**
   * The round of the lineage, starting at 1 for the unmutated generation.
   */
  round_number: number;
  round_status: RoundStatus;
  /**
   * True when a review sign-off approves this round's debate run with its current bytes.
   */
  signed_off: boolean;
  /**
   * Every record the round was exported from, with its digest.
   */
  source_records?: SourceRecord[] | null;
  /**
   * The survivors that were not carried, so are new this round. Absent in round 1 and in a round that is not complete.
   */
  survivor_turnover?: number | null;
  /**
   * The positions of the top entrants by promise, best first.
   */
  survivors?: number[] | null;
}
/**
 * One record an export was made from, pinned by its digest.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "SourceRecord".
 */
export interface SourceRecord {
  /**
   * SHA-256 of the source record's bytes when it was exported.
   */
  record_digest: string;
  /**
   * A source record's path, relative to the configuration root.
   */
  record_path: string;
}
/**
 * Where the scheduled run stands when the export is made: the last trigger, when the next round is due, and whether a review waits.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "ScheduleSnapshot".
 */
export interface ScheduleSnapshot1 {
  /**
   * The most recent scheduled trigger. Absent when none is recorded.
   */
  last_run?: ScheduledRun | null;
  /**
   * The earliest time the cadence allows the next round. Absent when the next trigger is due.
   */
  next_due_at?: string | null;
  /**
   * The next round at which the schedule pauses for a review.
   */
  next_review_round: number;
  /**
   * True when the head is at a review point and no review sign-off approves it, so the schedule waits for Gabe.
   */
  review_pending: boolean;
  /**
   * The estimated spend of every scheduled trigger that is not discarded, in US dollars.
   */
  total_spent_usd: number;
}
/**
 * Token counts for one or more model calls, split the way they are billed.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Usage".
 */
export interface Usage9 {
  /**
   * Input tokens served from the prompt cache.
   */
  cache_read_tokens: number;
  /**
   * Input tokens written to the prompt cache.
   */
  cache_write_tokens: number;
  /**
   * Uncached input tokens billed at the model's input rate.
   */
  input_tokens: number;
  /**
   * Output tokens billed at the model's output rate.
   */
  output_tokens: number;
  /**
   * Web searches the model ran through the server-side search tool, billed per search on top of tokens. Absent in records written before searches existed, which means none.
   */
  web_search_requests?: number | null;
}
/**
 * A creative work, instrument, game, publication or paper that already exists, captured as a note in the Obsidian vault and linked to the cards it embodies. Works are Seeker's offline prior art: a draw whose cards a work already combines is not new.
 *
 * This interface was referenced by `Seeker`'s JSON-Schema
 * via the `definition` "Work".
 */
export interface Work {
  captured_by: CaptureSource1;
  /**
   * The date the work was added to the vault.
   */
  captured_on: string;
  /**
   * The cards the work embodies, referenced by card id. Empty until linked by hand or by card suggestions.
   *
   * @minItems 0
   */
  cards?: string[] | null;
  /**
   * The people or groups who made the work, as plain names. Notes may write them as wikilinks so they show up in the vault's graph.
   */
  creators?: string[] | null;
  /**
   * The creative fields the work belongs to, when known.
   */
  fields?: CreativeField[] | null;
  /**
   * The work's identifier, derived from its note's file name.
   */
  id: string;
  kind: WorkKind;
  /**
   * A short description of the work. Card suggestions search it along with the title and the note body.
   */
  summary?: string | null;
  /**
   * The work's title as its creators give it.
   */
  title: string;
  /**
   * Where the work can be found or was captured from.
   */
  url?: string | null;
  /**
   * The year the work was made, released or published, when known.
   */
  year?: number | null;
}
