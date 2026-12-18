# BuildingsPy Agent Guidelines

Follow these repository requirements on every task:

1. **Changelog (`buildingspy/CHANGES.txt`)**:
   - Any user-visible code change, bug fix, new feature, or dependency update **must** include an entry in `buildingspy/CHANGES.txt` (note: located inside `buildingspy/`, not the repository root).
   - Read and follow `.agents/skills/update-changes/SKILL.md` before editing `buildingspy/CHANGES.txt`.

2. **Python Dependencies & Security Advisories**:
   - All dependencies in `pyproject.toml`, `requirements.txt`, and `doc/requirements.txt` must be pinned with exact `==` versions and pass `make check-deps`.
   - No direct or transitive Python package may have a known security advisory, and no package version may be newer than 3 days on PyPI.
   - Read and follow `.agents/skills/check-python-dependencies/SKILL.md` whenever adding, updating, or auditing dependencies.

3. **PEP 8 Formatting**:
   - All Python code changes under `buildingspy/` must pass `make pep8` with zero diff output.
   - Read and follow `.agents/skills/test-pep8/SKILL.md` to check and auto-correct formatting.
