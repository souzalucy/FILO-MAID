import re
import tomllib
from pathlib import Path

from filomaid.version import (
    APP_NAME,
    RELEASE_DATE,
    RELEASE_LABEL,
    VERSION,
    VERSION_PEP440,
    __version__,
)


def test_version_constants_and_pyproject_are_in_sync():
    assert APP_NAME == "FILO MAID"
    assert __version__ == VERSION
    assert VERSION == "1.1.0-alpha.1"
    assert VERSION_PEP440 == "1.1.0a1"
    assert RELEASE_LABEL == "alpha 1.1"
    assert RELEASE_DATE == "2026-12-19"
    normalized = re.sub(r"-alpha\.(\d+)$", r"a\1", VERSION)
    assert normalized == VERSION_PEP440
    pyproject = tomllib.loads(
        Path("pyproject.toml").read_text(encoding="utf-8")
    )
    assert pyproject["project"]["name"] == "filomaid"
    assert pyproject["project"]["version"] == VERSION_PEP440


def test_changelog_has_current_release():
    text = Path("CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{VERSION}]" in text
    assert "## [1.0.0-alpha.1]" in text
