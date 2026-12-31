# Contributing

Contributions are welcome!

## Code of Conduct

In general we follow the [Python Software Foundation Code of Conduct](https://policies.python.org/python.org/code-of-conduct/). Please note that we are not affiliated with the PSF.


## Generative AI Policy

`python-json-logger` is a well trusted and popular package. The continued quality, stability, and stewardship of the package is a responsibility that the maintainers take seriously.

Low effort submissions actively work against the maintainers. Every issue and pull request is considered and reviewed by the maintainers, taking a non-trivial amount of time and effort.

The use of AI tools is allowed with the following conditions:

**Human Supervision and Responsibility**: AI tools must be under supervision of a real human who takes legal and technical responsibility for all contributions made.

This means no fully autonomous systems.

**Quality**: Ensure that your submission is actually valuable to the project and meets quality expectations. If you cannot explain and defend the changes you submit, do not submit them.

**Human Communication**: Interactions with the maintainers must be by humans. [Don't be a meat-proxy](https://gruhn.me/blog/2026-08-03/).

AI tools are cheap, if the maintainers want to talk to an AI tool they will use their own.

The only exceptions to this is when a human is interacting with their own AI tools on their own pull requests, or the AI tools of the maintainers. Abuse of this exception will lead to banning.

**AI Disclosure**: The use of AI tools **must** be declared.

For issues and pull requests you should append a disclosure similar to the following template:

```md
## AI Disclosure

This <issue,pull-request> was created using: <list of tools and models e.g. 'Hermes, OpenAI models, Calude models, and Deepseek models.>.
```

**Violations**: Low quality submissions may be closed without discussion. Repeat offenders will be blocked from the project.

## Pull Request Process

**0. Before you begin**

If you're not familiar with contributing to open source software, [start by reading this guide](https://opensource.guide/how-to-contribute/).

Be aware that anything you contribute will be licenced under [the project's licence](https://github.com/nhairs/python-json-logger/blob/main/LICENSE). If you are making a change as a part of your job, be aware that your employer might own your work and you'll need their permission in order to licence the code.

### 1. Find something to work on

Where possible it's best to stick to established issues where discussion has already taken place. Contributions that haven't come from a discussed issue are less likely to be accepted.

The following are things that can be worked on without an existing issue:

- Updating documentation. This includes fixing in-code documentation / comments, and the overall docs.
- Small changes that don't change functionality such as refactoring or adding / updating tests.

### 2. Fork the repository and make your changes

#### Coding Style

Before writing any code, please familiarize yourself with our [Python Style Guide](../style-guide.md). This document outlines our coding conventions, formatting expectations, and common patterns used in the project. Adhering to this guide is crucial for maintaining code consistency and readability.

While the style guide covers detailed conventions, always try to match the style of existing code in the module you are working on, especially regarding local patterns and structure.

#### Development Setup

All development tooling can be installed (usually into a virtual environment) using `uv` with the `dev` dependency group:

```shell
uv sync --group dev
```

Before creating your pull request you'll want to format your code and run the linters and tests:

```shell
# Format
black src tests

# Lint
pylint --output-format=colorized src
pyrefly check src tests

# Tests
pytest
```

The above commands (`black`, `pylint`, `pyrefly `, `pytest`) should all be run before submitting a pull request.

#### GitHub Actions workflow linting

Pull-request CI checks every workflow in `.github/workflows` with `actionlint`.
To run the same check locally, download the archive for your platform from the
[actionlint v1.7.12 release](https://github.com/rhysd/actionlint/releases/tag/v1.7.12).
Verify its SHA-256 digest against the release's `actionlint_1.7.12_checksums.txt`
file, then extract the binary and add it to your `PATH`.

Run this command from the repository root.

```shell
actionlint -shellcheck= -pyflakes=
```

These flags disable the optional ShellCheck and Pyflakes integrations in both
local runs and CI.

#### Documentation preview

If making changes to the documentation you can preview the changes locally using `mkdocs`. Changes to the `README.md` can be previewed using a tool like [`grip`](https://github.com/joeyespo/grip) (installable via `pip install grip`).

```shell
mkdocs serve
# For README preview (after installing grip):
# grip
```

To check the documentation locally with the same migration notices hidden as in the publishing workflow, run the following command. Strict mode still fails on build warnings.

```shell
NO_MKDOCS_2_WARNING=1 DISABLE_MKDOCS_2_WARNING=true uv run mkdocs build --strict
```

!!! note
    In general we will always squash merge pull requests so you do not need to worry about a "clean" commit history.

### 3. Checklist

Before pushing and creating your pull request, you should make sure you've done the following:

- Updated any relevant tests.
- Formatted your code and run the linters and tests.
- Updated the version in `pyproject.toml` according to sematic versioning. In general using a `.devN` suffix is acceptable; the development version only needs to be updated if a release has been published under the existing development version.
  This is not required for changes that do no affect the code such as documentation.
- Add details of the changes to the change log (`docs/change-log.md`), creating a new section if needed, and adding youself to the "thanks" section. Changes to documention content should not be added (but changes to documentation tooling should).
- Add a version note to the affected docstring only when the public API changes, including changes to public behavior.
  Omit implementation details. Use the [style guide's version markers](../style-guide.md#docstrings).
  Use the first [changelog](../changelog.md) release that includes the change, including the planned release for unreleased work.
  Write `major.minor` (for example, `4.2` for `4.2.0`). Include the patch number only for fixes first released in a nonzero patch (for example, `3.2.1`).

**4. Create your pull request**

When creating your pull request be aware that the title and description will be used for the final commit so pay attention to them.

Your pull request description should include the following:

- Why the pull request is being made
- Summary of changes
- How the pull request was tested - especially if not covered by unit testing.

Once you've submitted your pull request make sure that all CI jobs are passing. Pull requests with failing jobs will not be reviewed.

### 5. Code review

Your code will be reviewed by a maintainer.

If you're not familiar with code review start by reading [this guide](https://google.github.io/eng-practices/review/).

!!! tip "Remember you are not your work"

    You might be asked to explain or justify your choices. This is not a criticism of your value as a person!

    Often this is because there are multiple ways to solve the same problem and the reviewer would like to understand more about the way you solved.

## Common Topics

### Adding a new encoder

New encoders may be added depending on their popularity. Only encoders [in the top 1000 packages](https://hugovk.github.io/top-pypi-packages/) or with monthly downloads exceeding 10M/month will be considered.

You must open an issue before creating a pull request.

For examples of how to support a third-party encoder see `orjson.py` and `msgspec.py`.

The following encoders have been considered and rejected:

- [simplejson](https://github.com/simplejson/simplejson) - as of 2026-03-29 is ranked ~370 with ~55M downloads / month. Due to errors when handling `bytes` objects and lack of interest from the community ([see comment for more details](https://github.com/nhairs/python-json-logger/pull/64#issuecomment-4149326316)).
- [ultrajson](https://github.com/ultrajson/ultrajson) (`usjon`) - as of 2026-03-29 is ranked ~630 with ~27 downloads / month. Due to errors when handling `bytes` objects and lack of interest from the community ([see comment for more details](https://github.com/nhairs/python-json-logger/pull/64#issuecomment-4149326316)). Additionally it is in maintenance mode.
- [python-rapidjson](https://github.com/python-rapidjson/python-rapidjson) - as of 2026-03-22 is ranked ~1800 with ~4.5M downloads / month.
- [pysimdjson](https://github.com/TkTech/pysimdjson) - as of 2026-03-22 is ranked ~4200 with >1M downloads / month.
- [yapic.json](https://github.com/zozzz/yapic.json) - as of 2026-03-22 is not in top 15K packages.
- [cysimdjson](https://github.com/TeskaLabs/cysimdjson) - as of 2026-03-22 is not in top 15K packages.

### Versioning and breaking compatibility

This project uses semantic versioning.

In general backwards compatibility is always preferred. This library is widely used and not particularly sophisticated and as such there must be a good reason for breaking changes.

Feature changes MUST be compatible with all [security supported versions of Python](https://endoflife.date/python) and SHOULD be compatible with all unsupported versions of Python where [recent downloads over the last 90 days exceeds 5% of all downloads](https://pypistats.org/packages/python-json-logger).

In general, only the latest `major.minor` version of Python JSON Logger is supported. Bug fixes and feature backports requiring a version branch may be considered but must be discussed with the maintainers first.

See also [Security Policy](../security.md).

### Spelling

The original implementation of this project used US spelling so it will continue to use US spelling for all code.

Documentation is more flexible and may use a variety of English spellings.

### Contacting the Maintainers

In general it is preferred to keep communication to GitHub, e.g. through comments on issues and pull requests. If you do need to contact the maintainers privately, please do so using the email addresses in the maintainers section of the `pyproject.toml`.
