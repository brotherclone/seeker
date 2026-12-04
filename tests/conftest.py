"""Suite-wide isolation: tests never read Gabe's real macOS Keychain, never run the real
claude CLI, and never follow a schedule workspace set in his shell."""

import pytest

from seeker.config import Keychain


@pytest.fixture(autouse=True)
def no_real_keychain(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Keychain, "get", lambda self: None)


@pytest.fixture(autouse=True)
def no_real_schedule_workspace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SEEKER_SCHEDULE_WORKSPACE", raising=False)


@pytest.fixture(autouse=True)
def no_real_claude(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """CLAUDE_BIN names a file that does not exist, so building the real model fails with
    ClaudeNotFound instead of spending subscription usage. Tests that need a claude set their own."""
    monkeypatch.setenv("CLAUDE_BIN", str(tmp_path_factory.getbasetemp() / "no-claude-here" / "claude"))
