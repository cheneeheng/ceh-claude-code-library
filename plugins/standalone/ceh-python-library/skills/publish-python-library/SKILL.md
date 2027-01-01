---
name: publish-python-library
description: >-
  Load this skill when packaging, versioning, or publishing a Python library: build backend, src/
  layout, wheels, PyPI, the public API in __init__.py / __all__, deprecations, semver. Trigger on
  a build config or __all__ edit, a changed public signature, or a uv build run.
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Requires Python 3.12+ and the `uv` package manager on PATH, plus network access to PyPI for
  resolving dependencies and for `uv publish`. Nothing is assumed to be installed globally: build
  and publish run through `uv`, and the checks before the build use the project's `mypy` and
  `pytest` dev dependencies, which `uv sync` installs.
license: Apache-2.0
---

# Publish a Python Library

A library's outward surface is three things that change together: what the package exports, what
version number that earns, and how it is built and uploaded. The public API decides the version,
and the version decides the release. Done when `mypy` and `pytest` pass, the wheel and sdist build,
`uvx twine check` passes, and a TestPyPI install imports the public API.

## Procedure

1. Define the public surface in `__init__.py` / `__all__` and decide the semver level the change
   earns.
2. Deprecate a public symbol before removing it.
3. Set up an explicit build backend and the `src/` layout with `py.typed`.
4. Run `uv run mypy .` and `uv run pytest`. If either fails, stop before the build and report it.
5. Run `uv build` for a wheel and an sdist, then `uvx twine check dist/*`, then stop if the Stop
   conditions say so.
6. Publish to TestPyPI, install from it once, then publish to PyPI.

## Rules

### Define the public surface explicitly

The public API is exactly what `__init__.py` exports — nothing else is a contract.

```python
# src/your_library/__init__.py
from your_library.core import RetryPolicy, parse_duration

__all__ = ["RetryPolicy", "parse_duration"]
```

- Anything not in `__all__` (and any `_leading_underscore` name) is private — consumers must not rely on it, and you may change it freely.
- Keep the surface small. Every public symbol is a maintenance commitment.
- Re-export from a stable top-level path so internal module moves don't break consumers.

### Semantic versioning (driven by the public API)

The public API decides the level: a removed or renamed symbol, a changed signature, or changed
behavior consumers depend on is MAJOR, a new symbol or optional parameter is MINOR, anything with no
public effect is PATCH. In doubt between PATCH and MINOR, take MINOR. In doubt between MINOR and
MAJOR, follow the Stop conditions. Never re-use or lower a version.

### Deprecation before removal

Never remove or change a public symbol without a deprecation period.

```python
import warnings
from datetime import timedelta


def parse_length(text: str) -> timedelta:
    """Deprecated: use parse_duration()."""
    warnings.warn(
        "parse_length() is deprecated; use parse_duration(). Removed in 2.0.",
        DeprecationWarning,
        stacklevel=2,
    )
    return parse_duration(text)
```

- Emit `DeprecationWarning` with the replacement and the removal version.
- Keep the deprecated path working for at least one MINOR release.
- Remove it only in a MAJOR release, and document it in the changelog.

### Build system

Declare an explicit build backend in `pyproject.toml`. Default to **hatchling**; `uv_build` is fine if the project is uv-native.

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "your-library"
version = "1.2.0"
description = "One-line summary of what the library does."
readme = "README.md"
requires-python = ">=3.12"
license = "MIT"
authors = [{ name = "...", email = "..." }]
dependencies = []  # minimal — every dependency is imposed on consumers

[project.urls]
Homepage = "https://github.com/owner/your-library"
```

### src layout (mandatory)

```
your-library/
├── pyproject.toml
├── README.md
├── src/
│   └── your_library/
│       ├── __init__.py        # defines the public API (see Define the public surface above)
│       └── py.typed           # ship type information (PEP 561)
└── tests/
```

The `src/` layout prevents accidentally importing the working tree instead of the installed package —
tests run against the built/installed library, catching missing-data and packaging bugs before release.

Always ship `py.typed` so consumers get your type hints.

### Private text

The README, the docstrings, the changelog and the `pyproject.toml` metadata ship with the package. In
them, write only what a user of the package can have. Name no `.agents_workspace/` file, by path or by
stem, and give no figure, quote or decision that stands only there, because the workspace is private
and a published version cannot be taken back.

### Build and publish

```bash
uv run mypy .                 # stop here if it fails
uv run pytest                 # stop here if it fails
uv build                      # into an empty dist/: produces dist/*.whl and dist/*.tar.gz (wheel + sdist)
tar -tzf dist/*.tar.gz        # stop here if it lists .agents_workspace
uvx twine check dist/*        # validate metadata before upload
uv publish --publish-url https://test.pypi.org/legacy/   # TestPyPI dry run first
uv publish                    # then the real PyPI
```

- Always build **both** a wheel and an sdist: the wheel installs fast, and the sdist serves source
  builds and distro packagers.
- Hatchling packs every file `.gitignore` does not name, so a private `.agents_workspace/` that is
  ignored only in `.git/info/exclude`, or not at all, goes into the sdist. When the listing shows it,
  add `exclude = [".agents_workspace"]` under `[tool.hatch.build]`, empty `dist/` and build again.
- Publish to **TestPyPI** and install from it once before publishing to real PyPI.
- A version is published exactly once — PyPI rejects re-uploads. Bump the version to fix a bad release.

### No web dependencies

A library must not pull in application/web-server dependencies (`fastapi`, `uvicorn`, `asyncpg`, web
frameworks). If web behavior is needed, expose a clean API and let the consuming application wire the
transport. Optional integrations go under `[project.optional-dependencies]`, never the base set.

## Output

Reply with the version and the semver level it earned, the results of `mypy` and `pytest`, the files
in `dist/`, the result of `twine check`, and what was published where. When the run stopped only
because nobody authorized publishing, give the two `uv publish` commands for a person to run.

## Stop conditions

- `uv run mypy .` or `uv run pytest` fails → stop before `uv build` and report the failing command
  with its output.
- No human authorized publishing ahead of time → stop after `uv build` and `twine check`, before
  `uv publish` to TestPyPI or PyPI, and report. A published version cannot be taken back or
  uploaded again.
- The bump level is unclear between MINOR and MAJOR → state the breaking candidate and ask the
  user. With no human to answer, take MAJOR and say why.
