from pathlib import Path

import pytest
from pydantic import ValidationError

from repopilot.config import Settings, get_settings


def test_default_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("REPOPILOT_PROFILE", raising=False)
    monkeypatch.delenv("REPOPILOT_EMBEDDER", raising=False)

    settings = Settings()

    assert settings.profile == "personal"
    assert settings.embedder == "local"
    assert settings.top_k == 5


def test_invalid_profile_raises(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("REPOPILOT_PROFILE", "staging")

    with pytest.raises(ValidationError):
        Settings()


def test_get_settings_is_cached(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second  # identity check (like `===` in JS)
    get_settings.cache_clear()
