# Python JSON Logger Agent Instructions

Before starting work, read and follow the [Generative AI Policy](docs/contributing.md#generative-ai-policy).
A human must supervise the work and take responsibility for the contribution.
Leave communication with maintainers to humans unless a policy exception applies.
Use the policy's disclosure template to declare AI use in issues and pull requests.

Read the [project overview](README.md) and follow the [contribution guide](docs/contributing.md).
Before writing Python, read the [style guide](docs/style-guide.md) and match local conventions.

## Repository layout

- `src/pythonjsonlogger/` contains the logging formatters and encoders.
- `tests/` covers library behavior, documentation examples, and tooling.
- `benchmarks/` compares formatter performance.
- `docs/` contains the MkDocs documentation.
- `scripts/` contains benchmark reporting, documentation, and release tools.

## Set up and check a change

From the repository root with uv installed, sync the development dependencies
and run focused tests in the local Python environment. This example runs only
the formatter tests.

```sh
uv sync --group dev
uv run pytest tests/test_formatters.py
```

Before submitting a pull request, format the code, run lint checks, and run
the test matrix defined in [tox.ini](tox.ini). Review any formatting changes.

```sh
uvx tox -e format
uvx tox -e lint
uvx tox
```

The default test matrix excludes benchmarks. Use a focused microbenchmark to
evaluate a specific optimization. Run the full benchmark suite only on request
or to regenerate results after a performance change.

```sh
uvx tox -m benchmark
```

Before pushing, follow the [pull request checklist](docs/contributing.md#3-checklist)
for tests, docstrings, version changes, and [changelog](docs/changelog.md) entries.

## Maintain this guidance

Update this file in the same pull request as any change that affects how agents
work. If instructions conflict, check the maintained source and correct stale
guidance. Use the `agents-md` skill in lite mode when editing this file or its
supporting guidance.
