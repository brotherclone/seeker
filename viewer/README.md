# Seeker round viewer

A local, read-only Next.js app for reading Seeker's lineage: the overview (`/`), one round (`/round/<n>`), one idea's whole debate (`/round/<n>/idea/<pos>`) and the review screen (`/review`).

It renders the JSON that `uv run seeker-view export` writes (see `../docs/viewing.md`). Every figure on screen is a field of that export, validated against `../schema/generated/seeker.schema.json`. The viewer computes no metric, writes no file, and has no control that runs, edits or approves anything. Signing off stays a terminal command, which the review screen shows with a copy button.

## Setup

Use Node 22 (`.nvmrc`) and npm.

```
cd viewer
npm ci
cp .env.local.example .env.local
```

Then set these in `.env.local`:

- `SEEKER_VIEW_DATA`: the folder the export writes. That's `paths.views` in the schedule workspace's `seeker.yaml`, usually `~/Sites/seeker-schedule/views`. Use an absolute path.
- `ADOBE_KIT_ID` (optional): the Adobe Fonts web kit for Arno Pro and Galix Mono. Without it, the viewer uses Source Serif 4 and IBM Plex Mono. The CSS family names are assumed to be `arno-pro` and `galix-mono`. If the kit uses different names, change them in `src/styles/tokens.css`.

Export, then start the app:

```
uv run seeker-view export     # from the repo root
npm run dev                   # http://localhost:3000
```

Pages read the export when they're served, so reload after a new export. The scheduled job refreshes the export after every round, and `seeker-schedule approve` refreshes it after a sign-off.

If `SEEKER_VIEW_DATA` is unset or has no `lineage.json`, every route shows one message saying what to do. If a round file fails the schema, that round's pages name the file and the first error, and the other rounds still render.

## Types

`src/types/export.ts` is generated from the JSON Schema. A copy of the schema sits beside it, and the loader validates with that copy. After `make schema` changes the schema, run:

```
npm run types
```

`npm test` fails if either generated file is stale.

## Fixtures

The tests read `viewer/fixtures/<case>/`. Each case is real output of the exporter. The folder is git-ignored and rebuilt from the repo root with:

```
make view-fixtures
```

The cases are `real` (rounds 1–4), `withdrawn`, `role-failure`, `stopped-at-cap`, `running`, `review-pending` and `twenty-rounds`. See `../tests/view_fixtures.py`. The Playwright run also derives `broken` from `real`.

To look at a case: `SEEKER_VIEW_DATA=$PWD/fixtures/twenty-rounds npm run dev`.

## Tests

```
npm test                       # Vitest: loader, validation, formatting, component snapshots
npm run lint:colors            # no colour value outside src/styles/tokens.css
npm run build                  # Playwright serves this build
npx playwright install chromium
npm run e2e                    # every route of every fixture, 1440 and 390 px, both themes
```

`npm run e2e` starts one `next start` per fixture, on ports 3900–3908. It checks:
- each screen's required content;
- that nothing scrolls sideways at 390 px except the tree;
- 4.5:1 text contrast with axe;
- that the severity glyphs stay distinguishable in greyscale;
- that the copy button puts the exact sign-off command on the clipboard;
- that browsing leaves the export unchanged.

## Rules

- Never combine ratings. Novelty, feasibility and promise stay three numbers, and lists sort by promise alone.
- Never compare ratings across rounds. Trends use within-round measures from the export.
- Every colour is a token in `src/styles/tokens.css`. Components use CSS modules, with no Tailwind and no component library.
- Anything that looks like a metric belongs in the exporter (`seeker/view/`), not here.

## Adding dependencies

npm 10.9 fails to resolve Vitest 4's optional peer dependencies ("Cannot read properties of null (reading 'edgesOut')"). `npm ci` from the lock file works, but to add or upgrade a package, use npm 11:

```
npx -y npm@11 install <package>
```
