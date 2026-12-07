"""DescribedStrEnum.from_text: the one lenient lookup, used when reading hand-written notes."""

import pytest

from seeker.ontology import CaptureSource, CreativeField, WorkKind


def test_from_text_ignores_case_and_whitespace() -> None:
    assert WorkKind.from_text(" Installation ") is WorkKind.INSTALLATION


def test_from_text_matches_an_alias() -> None:
    assert WorkKind.from_text("RPG") is WorkKind.GAME
    assert WorkKind.from_text("Board Game") is WorkKind.GAME


def test_from_text_misses_unknown_text() -> None:
    assert WorkKind.from_text("zine-ish") is None


def test_from_text_on_enums_without_aliases() -> None:
    assert CaptureSource.from_text("Gabe") is CaptureSource.GABE
    music = CreativeField.from_text("MUSIC")
    assert music is not None and music.value == "music"


def test_construction_stays_strict() -> None:
    with pytest.raises(ValueError):
        WorkKind("Installation")
    with pytest.raises(ValueError):
        WorkKind("rpg")


def test_members_without_aliases_have_none() -> None:
    assert WorkKind.OTHER.aliases == ()
    assert WorkKind.GAME.aliases[0] == "rpg"
