// Reads the round export from SEEKER_VIEW_DATA and validates every file against the JSON
// Schema generated from schema/seeker.yaml. The viewer reads nothing else on disk and
// computes nothing: every figure on screen is a field of these files.
import fs from "node:fs";
import path from "node:path";
import { cache } from "react";
import Ajv2019, { type ErrorObject, type ValidateFunction } from "ajv/dist/2019";
import addFormats from "ajv-formats";
import schema from "@/types/seeker.schema.json";
import type { LineageExport, RoundExport } from "@/types/export";

export const DATA_ENV = "SEEKER_VIEW_DATA";
export const EXPORT_COMMAND = "uv run seeker-view export";

export type Problem =
  | { kind: "unset" }
  | { kind: "missing"; folder: string }
  | { kind: "invalid"; file: string; error: string };

export type RoundLoad = { ok: true; round: RoundExport } | { ok: false; file: string; error: string };

export interface ExportData {
  folder: string;
  lineage: LineageExport;
  rounds: Map<number, RoundLoad>;
}

export type ExportLoad = { ok: true; data: ExportData } | { ok: false; problem: Problem };

const ajv = new Ajv2019({ allErrors: false, strict: false });
addFormats(ajv);
ajv.addSchema(schema, "seeker");
const validators = {
  lineage: ajv.getSchema("seeker#/$defs/LineageExport") as ValidateFunction<LineageExport>,
  round: ajv.getSchema("seeker#/$defs/RoundExport") as ValidateFunction<RoundExport>,
};

export function firstError(errors: ErrorObject[] | null | undefined): string {
  const error = errors?.[0];
  if (!error) return "does not match the schema";
  const where = error.instancePath || "/";
  const extra = error.params && "allowedValues" in error.params ? ` (${(error.params.allowedValues as string[]).join(", ")})` : "";
  return `${where} ${error.message ?? "is invalid"}${extra}`;
}

function readJson(file: string): { ok: true; value: unknown } | { ok: false; error: string } {
  try {
    return { ok: true, value: JSON.parse(fs.readFileSync(file, "utf8")) };
  } catch (error) {
    return { ok: false, error: error instanceof SyntaxError ? `not JSON: ${error.message}` : `unreadable: ${String(error)}` };
  }
}

function readRound(folder: string, n: number): RoundLoad {
  const file = path.join(folder, "rounds", `${n}.json`);
  const read = readJson(file);
  if (!read.ok) return { ok: false, file, error: read.error };
  if (!validators.round(read.value)) return { ok: false, file, error: firstError(validators.round.errors) };
  return { ok: true, round: read.value };
}

/** Reads and validates one export folder. Never throws for bad data: it returns the problem. */
export function readExport(folder: string | undefined): ExportLoad {
  if (!folder) return { ok: false, problem: { kind: "unset" } };
  const index = path.join(folder, "lineage.json");
  if (!fs.existsSync(index)) return { ok: false, problem: { kind: "missing", folder } };
  const read = readJson(index);
  if (!read.ok) return { ok: false, problem: { kind: "invalid", file: index, error: read.error } };
  if (!validators.lineage(read.value)) {
    return { ok: false, problem: { kind: "invalid", file: index, error: firstError(validators.lineage.errors) } };
  }
  const lineage = read.value;
  const rounds = new Map<number, RoundLoad>();
  for (const n of lineage.round_numbers ?? []) rounds.set(n, readRound(folder, n));
  return { ok: true, data: { folder, lineage, rounds } };
}

/** The export named by SEEKER_VIEW_DATA, read once per request. */
export const loadExport = cache((): ExportLoad => readExport(process.env[DATA_ENV]));

export function problemMessage(problem: Problem): string {
  switch (problem.kind) {
    case "unset":
      return `${DATA_ENV} is not set. Set it in viewer/.env.local to the folder \`${EXPORT_COMMAND}\` writes, then restart the viewer.`;
    case "missing":
      return `${DATA_ENV} names ${problem.folder}, which holds no lineage.json. Run \`${EXPORT_COMMAND}\`, then reload.`;
    case "invalid":
      return `${problem.file} does not match the export schema: ${problem.error}. Run \`${EXPORT_COMMAND}\` again.`;
  }
}
