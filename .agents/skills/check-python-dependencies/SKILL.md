---
name: check-python-dependencies
description: >-
  Audit BuildingsPy Python dependencies for exact version pinning, consistency
  across pyproject.toml and requirements files, minimum PyPI release age
  (default 3 days), and security advisories (OSV and PyPI). Use whenever adding,
  updating, or reviewing Python dependencies or virtual environments.
---

# Check Python Dependencies and Security Advisories

## Overview

BuildingsPy pins all core, development/packaging, build-system, and documentation dependencies to exact versions (`package==version`), and also pins transitive dependencies in `pyproject.toml` and `requirements.txt` whenever needed to avoid security advisories or unvetted newly published releases (< 3 days old).

Dependency locations:
- `pyproject.toml`: `[build-system].requires`, `[project].dependencies`, and `[project.optional-dependencies].dev`
- `requirements.txt`: must contain the exact union of `[project].dependencies` and `[project.optional-dependencies].dev`
- `doc/requirements.txt`: documentation build dependencies (installed after `../requirements.txt` by `doc/Makefile`)
- `Makefile`, `doc/Makefile`, `.travis.yml`: pinned `pip==...` version

## Steps

1. **Check pinning and file consistency**:
   ```bash
   make check-deps
   ```

2. **Sync virtual environments** (when dependency files changed):
   ```bash
   make venv
   make -C doc venv
   ```

3. **Run the dependency age and security advisory audit**:
   Run [check_dependencies.py](./scripts/check_dependencies.py) from the repository root:
   ```bash
   python3 .agents/skills/check-python-dependencies/scripts/check_dependencies.py --min-age-days 3
   ```
   This script inspects:
   - All pinned packages in `pyproject.toml`, `requirements.txt`, `doc/requirements.txt`, and `pip` in `Makefile`
   - All installed packages in `.venv` and `doc/.venv`
   - Fresh `pip install --dry-run --ignore-installed --report -` resolutions for `.`, `requirements.txt`, and `requirements.txt` + `doc/requirements.txt` (catching newly released unpinned transitive packages)
   - PyPI upload timestamps (`upload_time_iso_8601`) and both **PyPI** (`vulnerabilities`) and **OSV** (`https://api.osv.dev/v1/querybatch`) security advisories

4. **Resolve alerts**:
   - **Security advisory**: Upgrade/pin the affected package (direct or transitive) to a patched version that is at least 3 days old and has zero advisories.
   - **Package newer than 3 days**: Pin the direct or transitive dependency in both `pyproject.toml` (`dependencies` for core transitive packages, `optional-dependencies.dev` for dev/packaging transitive packages) and `requirements.txt` (and align `doc/requirements.txt` if the same package appears there) to the latest version at least 3 days old with zero advisories.
   - Re-run `make check-deps`, `make venv`, `make -C doc venv`, and `check_dependencies.py` until 0 alerts remain.
