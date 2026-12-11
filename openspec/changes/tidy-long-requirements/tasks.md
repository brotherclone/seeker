# Tasks

## 1. Check the delta

- [ ] 1.1 Run `openspec validate tidy-long-requirements --strict` and verify it passes.
- [ ] 1.2 For each of the 13 REMOVED requirements, check that every sentence of its text appears in one of its replacements, unchanged except for the edits named in design decision 3.
- [ ] 1.3 Check that every scenario of the 13 appears in exactly one ADDED requirement, unchanged. Check that each of the three new scenarios matches the test named for it in design decision 4.

## 2. Sync

- [ ] 2.1 Sync the delta into `openspec/specs/`, putting each group of ADDED requirements where its REMOVED requirement stood (design decision 2).
- [ ] 2.2 Run `openspec validate <spec> --strict` for every main spec and verify all 10 pass. Verify that none of the 13 old names appears in `openspec/specs/`.

## 3. Docs and vault

- [ ] 3.1 Vault: add `Decisions/2026-12-10 Split long requirements.md`, linking [[Seeker]] and `tidy-long-requirements`. Verify it links back to `Seeker.md`.
- [ ] 3.2 Run the full test suite and verify it still passes. Nothing in the code changes, so this only confirms the specs and tests still agree.
