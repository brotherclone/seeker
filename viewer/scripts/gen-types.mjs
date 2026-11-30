// Generates src/types/export.ts, and copies the schema the loader validates with, from the LinkML-generated JSON Schema (make schema).
// Run with `npm run types`; `npm run types -- --check` fails if the committed file is stale.
import { compile } from "json-schema-to-typescript";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const schemaPath = path.resolve(here, "../../schema/generated/seeker.schema.json");
const outPath = path.resolve(here, "../src/types/export.ts");
const schemaCopy = path.resolve(here, "../src/types/seeker.schema.json");

const schemaText = fs.readFileSync(schemaPath, "utf8");
const schema = JSON.parse(schemaText);
const body = await compile(schema, "Seeker", {
  unreachableDefinitions: true,
  additionalProperties: false,
  bannerComment:
    "/* Generated from schema/generated/seeker.schema.json by scripts/gen-types.mjs. Do not edit; run `npm run types`. */",
  format: true,
});

if (process.argv.includes("--check")) {
  const read = (p) => (fs.existsSync(p) ? fs.readFileSync(p, "utf8") : "");
  if (read(outPath) !== body || read(schemaCopy) !== schemaText) {
    console.error("src/types is stale: run `npm run types`");
    process.exit(1);
  }
  console.log("src/types is up to date");
} else {
  fs.writeFileSync(outPath, body);
  fs.writeFileSync(schemaCopy, schemaText);
  console.log(`wrote ${path.relative(process.cwd(), outPath)}`);
}
