SCHEMA := schema/seeker.yaml
GEN := schema/generated

.PHONY: setup schema lint test validate view-fixtures

setup:
	uv sync

schema:
	mkdir -p $(GEN)
	uv run gen-shacl $(SCHEMA) > $(GEN)/seeker.shacl.ttl
	uv run gen-owl $(SCHEMA) > $(GEN)/seeker.owl.ttl
	uv run gen-json-schema $(SCHEMA) > $(GEN)/seeker.schema.json

lint:
	uv run linkml-lint $(SCHEMA)

validate:
	uv run seeker-decks validate
	uv run linkml-validate -s $(SCHEMA) -C Deck decks/*.yaml

test:
	uv run pytest

# The round viewer's fixtures: synthetic cases plus real rounds 1-4, exported by the real
# exporter (tests/view_fixtures.py). Derived and git-ignored; rebuild after a schema change.
view-fixtures:
	rm -rf viewer/fixtures
	uv run python -m tests.view_fixtures viewer/fixtures
