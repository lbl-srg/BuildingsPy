---
name: check-python-dependencies
description: >-
  Audit BuildingsPy Python dependencies for exact version pinning across
  pyproject.toml and uv.lock, minimum PyPI release age (default 3 days), and
  transitive PyPI + OSV/GHSA security advisories (including unfixed advisories).
  Use whenever adding, updating, or reviewing Python dependencies or virtual
  environments.
---

# Check Python Dependencies and Security Advisories

## Overview

BuildingsPy manages all core, development/packaging, build-system, and documentation dependencies using `uv` (`pyproject.toml` + `uv.lock` and `doc/pyproject.toml` + `doc/uv.lock`), never `pip`. Every dependency in `pyproject.toml` and `doc/pyproject.toml` is pinned to an exact version (`package==version`).

Dependency locations:
- `pyproject.toml` + `uv.lock`: `[build-system].requires`, `[project].dependencies`, and `[project.optional-dependencies].dev`
- `doc/pyproject.toml` + `uv.lock`: documentation build dependencies

## Steps

1. **Check pinning, `uv`-only usage, GitHub Action SHAs, lockfile sync, age, and PyPI + OSV/GHSA advisories**:
   ```bash
   make check-deps
   ```

2. **Sync virtual environments** (when dependency files changed):
   ```bash
   make venv
   make -C doc venv
   ```

3. **Run the standalone dependency age and PyPI + OSV/GHSA security report**:
   Run [check_dependencies.py](./scripts/check_dependencies.py) from the repository root:
   ```bash
   uv run --no-project python3 .agents/skills/check-python-dependencies/scripts/check_dependencies.py --min-age-days 3
   ```

4. **Resolve alerts**:
   - **Security advisory**: Upgrade/pin the affected package (direct or transitive) in `pyproject.toml` / `doc/pyproject.toml`, run `uv lock` (and `uv lock --project doc`), and verify zero advisories remain. If an upstream advisory has no patched release yet (`fixed_in=[]`), document a temporary time-bounded `[[ignore]]` entry in `.agents/skills/pin-dependencies/ignored-advisories.toml`.
   - **Package newer than 3 days**: Pin the package to the latest version at least 3 days old with zero advisories and re-run `uv lock`.
   - Re-run `make check-deps`, `make venv`, `make -C doc venv`, and `check_dependencies.py` until 0 alerts remain.
