// Writes fixtures/broken: a copy of fixtures/real whose rounds/3.json fails the schema, for the
// "an export that fails the schema" state. Run by the Playwright web server before it starts.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const fixtures = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../fixtures");
const source = path.join(fixtures, "real");
const target = path.join(fixtures, "broken");
if (!fs.existsSync(path.join(source, "lineage.json"))) {
  console.error("no fixtures/real: run `make view-fixtures` in the repo root first");
  process.exit(1);
}
fs.rmSync(target, { recursive: true, force: true });
fs.cpSync(source, target, { recursive: true });
const file = path.join(target, "rounds/3.json");
const round = JSON.parse(fs.readFileSync(file, "utf8"));
round.round_status = "exploded";
fs.writeFileSync(file, JSON.stringify(round, null, 2));
console.log(`wrote ${path.relative(process.cwd(), target)}`);
