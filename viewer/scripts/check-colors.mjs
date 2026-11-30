// Fails when a colour value appears outside src/styles/tokens.css: every colour is a token.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../src");
const allowed = path.join(root, "styles/tokens.css");
const cssColour = /#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(|\boklch\(/;
const quotedHex = /["'`]#[0-9a-fA-F]{3,8}["'`]|\b(?:rgba?|hsla?)\(/;
const found = [];

function walk(folder) {
  for (const entry of fs.readdirSync(folder, { withFileTypes: true })) {
    const file = path.join(folder, entry.name);
    if (entry.isDirectory()) walk(file);
    else if (file !== allowed && /\.(css|tsx?|svg)$/.test(file) && !file.endsWith("export.ts")) {
      const pattern = file.endsWith(".css") || file.endsWith(".svg") ? cssColour : quotedHex;
      fs.readFileSync(file, "utf8").split("\n").forEach((line, i) => {
        if (pattern.test(line)) found.push(`${path.relative(root, file)}:${i + 1}: ${line.trim()}`);
      });
    }
  }
}

walk(root);
if (found.length) {
  console.error(`colour values outside tokens.css:\n${found.join("\n")}`);
  process.exit(1);
}
console.log("no colour values outside tokens.css");
