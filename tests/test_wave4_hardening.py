from __future__ import annotations

from pathlib import Path

import pytest

from townlight_access import main as mod


@pytest.mark.parametrize("blank", ["", "   ", "\t\n"])
def test_blank_db_url_treated_as_unconfigured(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, blank: str
) -> None:
    monkeypatch.setenv("TOWNLIGHT_ACCESS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("DATABASE_URL", blank)
    monkeypatch.setenv("TOWNLIGHT_ACCESS_REVIEW_DB_URL", blank)
    expected = f"sqlite:///{tmp_path.resolve() / 'townlight_access-reviews.db'}"
    assert mod._review_database_url() == expected


def test_db_url_strips_whitespace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("TOWNLIGHT_ACCESS_REVIEW_DB_URL", "  sqlite:///./test.db  ")
    result = mod._review_database_url()
    assert result is not None and result.strip() == result
