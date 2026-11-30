import fs from "node:fs";
import path from "node:path";

/** viewer/fixtures/<case>, written by `make view-fixtures` from the repo root. */
export function fixture(name: string): string {
  const folder = path.resolve(__dirname, "../fixtures", name);
  if (!fs.existsSync(path.join(folder, "lineage.json"))) {
    throw new Error(`no fixture ${name}: run \`make view-fixtures\` in the repo root first`);
  }
  return folder;
}
