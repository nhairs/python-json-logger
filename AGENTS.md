# Python JSON Logger Agent Instructions

Before starting work, read and follow the [Generative AI Policy](docs/contributing/index.md#generative-ai-policy).
A human must supervise the work and take responsibility for the contribution.
Leave communication with maintainers to humans unless a policy exception applies.
Use the policy's disclosure template to declare AI use in issues and pull requests.

Read the [project overview](README.md) and follow the [contribution guide](docs/contributing/index.md).
Before writing Python, read the [style guide](docs/style-guide.md) and match local conventions.

## Repository layout

- `src/pythonjsonlogger/` contains the logging formatters and encoders.
- `tests/` covers library behavior, documentation examples, and tooling.
- `benchmarks/` compares formatter performance.
- `docs/` contains the MkDocs documentation.
- `scripts/` contains benchmark reporting, documentation, and release tools.

## Set up and check a change

Run these commands from the repository root with uv installed.
For local development, sync the development dependencies.

```sh
uv sync --group dev
```

For focused tests, pass a file or pytest node ID after `--`. This example
runs only the formatter tests on Python 3.13.

```sh
uvx tox -e py313 -- tests/test_formatters.py
```

Before submitting a pull request, run these checks and review any formatting changes.

```sh
uvx tox -e format
uvx tox -e lint
uvx tox
```

Before pushing, follow the [pull request checklist](docs/contributing/index.md#3-checklist)
for tests, docstring version markers, version changes, and [changelog](docs/changelog.md) entries.

## Maintain this guidance

Update this file in the same pull request as any change that affects how agents
work. If instructions conflict, check the maintained source and correct stale
guidance. Use the `agents-md` skill in lite mode when editing this file or its
supporting guidance.
