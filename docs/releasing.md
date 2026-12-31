# Release checklist

## Prepare the release

1. Run the [Python support assessment](#check-python-support) and review the minimum version.
2. Set `project.version` in `pyproject.toml`.
3. Update the base-version section in `docs/changelog.md`. Use `UNRELEASED` for
   development and prerelease versions, or `YYYY-MM-DD` for a final release.
4. Merge the release commit into `main`.
5. Tag that commit with `v` followed by the exact project version, then push the tag.

For example, version `4.3.0rc1` uses the `4.3.0` changelog section and this tag.

```shell
git tag v4.3.0rc1
git push origin v4.3.0rc1
```

## Check Python support

From the repository root, run the assessment with Python 3.11 or later.

```shell
python scripts/check_python_support.py
```

The script fetches daily downloads from PyPI Stats and release dates from
endoflife.date. It uses the latest 90 consecutive days ending before today
in UTC. Check the dates in the report for any delay in the download data.

For offline use, save both JSON responses on a connected machine and copy
them to the repository root.

```shell
curl -fsSL https://pypistats.org/api/packages/python-json-logger/python_minor -o downloads.json
curl -fsSL https://endoflife.date/api/v1/products/python -o python.json
python scripts/check_python_support.py --downloads downloads.json --lifecycle python.json
```

Review the recommended minimum against `project.requires-python`, the
[security policy](security.md), and the
[feature compatibility requirements](contributing.md#versioning-and-breaking-compatibility).
The report includes unknown downloads in the total. It uses the exact share
to decide whether an end-of-life version exceeds 5%, even when the table
rounds the share to 5.00%. Prereleases and versions with unknown status
are excluded from the recommendation.

## Approve publication

When the Release workflow requests approval, review the release notes and
built distributions in its `release-bundle` artifact, then approve the `pypi`
deployment.

## Handle a failed release

Cancel stale runs waiting for approval before starting a replacement.

If any file reached PyPI, preserve the original bundle and publication evidence
from the workflow artifacts. Inspect PyPI and GitHub to establish what was
published before recovering manually. A failed publishing job cannot reuse an
earlier attempt's bundle through **Re-run failed jobs**. Prepare a new version
if the original distribution bytes are unavailable.

See the [nopt documentation](https://pypi.org/project/nopt/0.2.0/) for supported
versions, release policy, and recovery limits.
