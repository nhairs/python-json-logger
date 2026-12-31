"""Assess Python support for a release using PyPI Stats and endoflife.date."""

import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
import json
from pathlib import Path
import re
import tomllib
from typing import TypeAlias
from urllib.request import urlopen

DOWNLOADS = "https://pypistats.org/api/packages/python-json-logger/python_minor"
LIFECYCLE = "https://endoflife.date/api/v1/products/python"
PROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"
Version: TypeAlias = tuple[int, int]


def _load(path: Path | None, url: str) -> dict:
    try:
        if path is not None:
            return json.loads(path.read_bytes())
        with urlopen(url, timeout=30) as response:
            return json.load(response)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path or url}: {error}") from error
    except (OSError, ValueError, HTTPException) as error:
        raise ValueError(f"Cannot read {path or url}: {error}") from error


def _version(value: str) -> Version:
    if not re.fullmatch(r"[0-9]+\.[0-9]+", value):
        raise ValueError(f"Expected a Python minor version, got {value!r}")
    major, minor = value.split(".")
    return int(major), int(minor)


def _downloads(data: dict, today: date) -> tuple[date, Counter[str]]:
    if data["package"] != "python-json-logger" or data["type"] != "python_minor_downloads":
        raise ValueError("Expected python-json-logger downloads by Python minor version")

    daily: dict[date, Counter[str]] = {}
    for row in data["data"]:
        day = date.fromisoformat(row["date"])
        category = row["category"]
        if category in (None, "null"):
            category = "Unknown"
        else:
            _version(category)
        count = row["downloads"]
        if type(count) is not int or count < 0:
            raise ValueError(f"Invalid download count for {category} on {day}: {count!r}")
        if day > today:
            raise ValueError(f"Future download date: {day}")
        if day == today:
            continue
        counts = daily.setdefault(day, Counter())
        if category in counts:
            raise ValueError(f"Duplicate downloads for {category} on {day}")
        counts[category] = count

    if not daily:
        raise ValueError("No complete download days")
    end = max(daily)
    totals: Counter[str] = Counter()
    for offset in range(90):
        day = end - timedelta(days=offset)
        if day not in daily:
            raise ValueError(f"Missing downloads for {day} in the latest 90 days ending {end}")
        totals.update(daily[day])
    if not totals.total():
        raise ValueError("Zero downloads in the latest 90 days")
    return end, totals


def _lifecycle(data: dict, today: date) -> dict[str, str]:
    product = data["result"]
    if product["name"] != "python":
        raise ValueError("Expected Python lifecycle data")
    stages: dict[str, str] = {}
    for release in product["releases"]:
        version = release["name"]
        _version(version)
        start = date.fromisoformat(release["releaseDate"])
        end = date.fromisoformat(release["eolFrom"])
        bugfix_end = release["eoasFrom"]
        security = date.fromisoformat(bugfix_end) if bugfix_end is not None else end
        if version in stages or not start <= security <= end or start == end:
            raise ValueError(f"Duplicate release or inconsistent dates for Python {version}")
        if today < start:
            stages[version] = "Prerelease"
        elif today >= end:
            stages[version] = "EOL"
        elif today >= security:
            stages[version] = "Security"
        else:
            stages[version] = "Bugfix"
    if not stages:
        raise ValueError("No Python releases")
    return stages


def _report(downloads: dict, lifecycle: dict, today: date, requires_python: str) -> str:
    end, counts = _downloads(downloads, today)
    stages = _lifecycle(lifecycle, today)
    total = counts.total()
    rows = [
        f"Python support assessment: {today}",
        f"Downloads: {end - timedelta(days=89)} to {end} (90 days, {total:,} total)",
        "",
        "Python     Downloads    Share   Upstream     Security   Features",
    ]
    supported: list[str] = []
    # Include supported releases even when they have no recorded downloads.
    versions = set(counts) - {"Unknown"}
    versions.update(version for version, stage in stages.items() if stage != "EOL")
    ordered = sorted(versions, key=_version, reverse=True)
    if "Unknown" in counts:
        ordered.append("Unknown")
    for version in ordered:
        count = counts[version]
        stage = stages.get(version, "Unknown")
        if stage in ("Bugfix", "Security"):
            features = "MUST"
        elif stage == "EOL" and count * 20 > total:
            features = "SHOULD"
        else:
            features = "—"
        if features == "—":
            security = "No"
        else:
            security = "Yes"
            supported.append(version)
        rows.append(
            f"{version:<8} {count:>11,} {count / total:>8.2%}   {stage:<12} {security:<10} {features}"
        )

    if not supported:
        raise ValueError("No supported Python versions found in the lifecycle data")
    minimum = min(supported, key=_version)
    configured = re.fullmatch(r">=\s*([0-9]+\.[0-9]+)", requires_python.strip())
    if not configured:
        raise ValueError(
            f"Expected a single minimum in project.requires-python, got {requires_python!r}"
        )
    rows.append("")
    rows.append(f"Recommended minimum Python: {minimum}")
    rows.append(f"Configured minimum Python:  {configured[1]}")
    if minimum == configured[1]:
        rows.append("No changes recommended.")
    else:
        rows.append("Minimum differs. Review project.requires-python.")
    return "\n".join(rows)


def main() -> None:
    """Print the assessment or exit with a diagnostic before printing any report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--downloads", type=Path, help="local PyPI Stats JSON")
    parser.add_argument("--lifecycle", type=Path, help="local endoflife.date Python JSON")
    args = parser.parse_args()
    try:
        downloads = _load(args.downloads, DOWNLOADS)
        lifecycle = _load(args.lifecycle, LIFECYCLE)
        project = tomllib.loads(PROJECT.read_text(encoding="utf-8"))
        today = datetime.now(timezone.utc).date()
        report = _report(downloads, lifecycle, today, project["project"]["requires-python"])
    except KeyError as error:
        parser.error(f"Missing required field {error} in JSON or pyproject.toml")
    except (OSError, TypeError, ValueError, OverflowError) as error:
        parser.error(f"Cannot assess Python support: {error}")
    print(report)
    return


if __name__ == "__main__":
    main()
