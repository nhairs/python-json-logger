"""Check routing of public documentation versions."""

from pathlib import Path
import runpy
from unittest.mock import patch

import pytest

pytest.importorskip("tomllib", reason="Documentation publishing uses Python 3.12")

PUBLISH = runpy.run_path(str(Path(__file__).parents[1] / "scripts" / "publish_docs.py"))


@pytest.mark.parametrize(
    "value,label,stable",
    [
        ("4.3.0", "4.3.0", True),
        ("4.3.0.post1", "4.3.0", True),
        ("4.3.0.dev1", "dev", False),
        ("4.3.0a1", "dev", False),
        ("4.3.0b1", "dev", False),
        ("4.3.0rc1", "dev", False),
    ],
)
def test_version_routing(value: str, label: str, stable: bool) -> None:
    assert PUBLISH["documentation_version"](value) == (label, stable)


@pytest.mark.parametrize("value", ["invalid", "4.3.0+local"])
def test_invalid_public_version(value: str) -> None:
    with pytest.raises(ValueError):
        PUBLISH["documentation_version"](value)


def test_publish_hides_migration_notices(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    Path("pyproject.toml").write_text('[project]\nversion = "4.3.0rc1"\n', encoding="utf-8")
    monkeypatch.setenv("DOCS_TEST", "preserved")
    with patch("subprocess.run") as run:
        PUBLISH["main"]()

    run.assert_called_once()
    assert run.call_args.args[0] == ["mike", "deploy", "dev"]
    env = run.call_args.kwargs["env"]
    assert env["DOCS_TEST"] == "preserved"
    assert env["NO_MKDOCS_2_WARNING"] == "1"
    assert env["DISABLE_MKDOCS_2_WARNING"] == "true"
