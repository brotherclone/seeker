// One `next start` per export fixture, each with its own SEEKER_VIEW_DATA, since the viewer
// reads exactly one folder. Run `npm run build` first; the servers serve that build.
import path from "node:path";

export const FIXTURES = [
  "real", "withdrawn", "role-failure", "stopped-at-cap", "running", "review-pending", "twenty-rounds", "broken", "unset",
] as const;
export type Fixture = (typeof FIXTURES)[number];

const BASE_PORT = 3900;

export function port(fixture: Fixture): number {
  return BASE_PORT + FIXTURES.indexOf(fixture);
}

export function url(fixture: Fixture, route = "/"): string {
  return `http://127.0.0.1:${port(fixture)}${route}`;
}

export function folder(fixture: Fixture): string {
  return path.resolve(__dirname, "../fixtures", fixture);
}
