"""Exercise the release support assessment without network access."""

from datetime import date, datetime, timedelta
import json
from pathlib import Path
import runpy
import sys

import pytest
from freezegun import freeze_time

pytest.importorskip("tomllib", reason="The release checklist uses Python 3.11 or later")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_python_support.py"
SUPPORT = runpy.run_path(str(SCRIPT))
TODAY = date(2026, 1, 1)


@pytest.fixture
def downloads() -> dict:
    return {
        "package": "python-json-logger",
        "type": "python_minor_downloads",
        "data": [
            {
                "date": str(TODAY - timedelta(days=offset)),
                "category": "3.10",
                "downloads": 0,
            }
            for offset in range(92)
        ],
    }


@pytest.fixture
def lifecycle() -> dict:
    release = {
        "name": "3.10",
        "releaseDate": "2021-10-04",
        "eoasFrom": "2023-04-05",
        "eolFrom": "2026-10-01",
    }
    return {
        "result": {
            "name": "python",
            "releases": [
                release,
                dict(release, name="3.9", eolFrom="2025-10-31"),
                dict(
                    release,
                    name="3.11",
                    releaseDate="2026-10-01",
                    eoasFrom=None,
                    eolFrom="2031-10-01",
                ),
            ],
        }
    }


@pytest.mark.parametrize(
    "day,stage",
    [
        ("2021-10-03", "Prerelease"),
        ("2021-10-04", "Bugfix"),
        ("2023-04-04", "Bugfix"),
        ("2023-04-05", "Security"),
        ("2026-09-30", "Security"),
        ("2026-10-01", "EOL"),
    ],
)
def test_lifecycle_boundaries(lifecycle: dict, day: str, stage: str) -> None:
    assert SUPPORT["_lifecycle"](lifecycle, date.fromisoformat(day))["3.10"] == stage
    return


@pytest.mark.parametrize("old_count,minimum", [(5000, "3.10"), (5001, "3.9")])
def test_support_threshold(downloads: dict, lifecycle: dict, old_count: int, minimum: str) -> None:
    rows = downloads["data"]
    rows[0]["downloads"] = 999999
    rows[91]["downloads"] = 999999
    rows[90]["downloads"] = 1
    rows.append(dict(rows[90], category="3.9", downloads=old_count))
    rows.append(dict(rows[90], category="null", downloads=90000 - old_count))
    rows.append(dict(rows[90], category="3.11", downloads=9999))
    report = SUPPORT["_report"](downloads, lifecycle, TODAY, ">=3.10")
    assert "2025-10-03 to 2025-12-31 (90 days, 100,000 total)" in report
    lines = [line.split() for line in report.splitlines()[4:8]]
    assert [line[0] for line in lines] == ["3.11", "3.10", "3.9", "Unknown"]
    assert lines[0][-3:] == ["Prerelease", "No", "—"]
    assert lines[1][-3:] == ["Security", "Yes", "MUST"]
    assert lines[2][2] == "5.00%"
    assert lines[2][-2:] == (["No", "—"] if old_count == 5000 else ["Yes", "SHOULD"])
    assert lines[3][1] == f"{90000 - old_count:,}"
    assert f"Recommended minimum Python: {minimum}" in report
    assert "Configured minimum Python:  3.10" in report
    assert ("Review project.requires-python" in report) == (minimum != "3.10")
    return


@pytest.mark.parametrize(
    "problem,diagnostic",
    [
        ("gap", "Missing downloads for 2025-12-30"),
        ("zero", "Zero downloads"),
        ("count", "Invalid download count"),
        ("json", "Invalid JSON in downloads.json"),
        ("lifecycle", "No Python releases"),
    ],
)
@freeze_time(datetime(2026, 1, 1))
def test_invalid_inputs(
    tmp_path: Path,
    downloads: dict,
    lifecycle: dict,
    problem: str,
    diagnostic: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture,
) -> None:
    rows = downloads["data"]
    rows.pop(0)
    rows.pop()
    if problem != "zero":
        rows[0]["downloads"] = 1
    if problem == "gap":
        rows.pop(1)
    if problem == "count":
        rows[0]["downloads"] = True
    if problem == "lifecycle":
        lifecycle["result"]["releases"].clear()
    (tmp_path / "downloads.json").write_text("!" if problem == "json" else json.dumps(downloads))
    (tmp_path / "python.json").write_text(json.dumps(lifecycle))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys, "argv", [str(SCRIPT), "--downloads", "downloads.json", "--lifecycle", "python.json"]
    )
    with pytest.raises(SystemExit) as error:
        SUPPORT["main"]()
    assert error.value.code != 0
    output = capsys.readouterr()
    assert diagnostic in output.err
    assert not output.out
    return


def test_failed_fetch(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    def fail(url: str, timeout: int) -> None:
        raise OSError("connection refused")

    main = SUPPORT["main"]
    monkeypatch.setattr(sys, "argv", [str(SCRIPT)])
    monkeypatch.setitem(main.__globals__, "urlopen", fail)
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code != 0
    output = capsys.readouterr()
    assert SUPPORT["DOWNLOADS"] in output.err
    assert "connection refused" in output.err
    assert not output.out
    return
