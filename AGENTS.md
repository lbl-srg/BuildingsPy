# BuildingsPy Agent Guidelines

Follow these repository requirements on every task:

1. **Changelog (`buildingspy/CHANGES.txt`)**:
   - Any user-visible code change, bug fix, new feature, or dependency update **must** include an entry in `buildingspy/CHANGES.txt` (note: located inside `buildingspy/`, not the repository root).
   - Read and follow `.agents/skills/update-changes/SKILL.md` before editing `buildingspy/CHANGES.txt`.

2. **Python Dependencies, `uv`, 3-Day Age, & Transitive Security Pinning**:
   - Always use `uv` to manage and install Python dependencies everywhere; never use `pip`.
   - All Python dependencies in `pyproject.toml` and `doc/pyproject.toml` must be pinned with exact `==` versions, configure `[tool.uv] exclude-newer = "3 days"`, be locked in `uv.lock` and `doc/uv.lock`, and pass `make check-deps`.
   - Do not update package versions unless required by a security advisory or Python dependency conflict. Non-PyPI packages (e.g., from GitHub) must be pinned to a 40-character commit SHA.
   - All GitHub Actions in `.github/workflows/*.yml` must be pinned to a 40-character commit SHA with a `# vX.Y.Z` version comment.
   - Every direct and transitive Python package **and** every GitHub Action in `.github/workflows/*.yml` must be **at least 3 days old** and pass transitive PyPI + OSV/GHSA security checks (including unfixed advisories unless temporarily documented with an expiry date in `.agents/skills/pin-dependencies/ignored-advisories.toml`).
   - Read and follow `.agents/skills/pin-dependencies/SKILL.md` and `.agents/skills/check-python-dependencies/SKILL.md` whenever adding, updating, or reviewing Python code, dependencies, or GitHub Actions workflows.

3. **PEP 8 Formatting**:
   - All Python code changes under `buildingspy/` must pass `make pep8` with zero diff output.
   - Read and follow `.agents/skills/test-pep8/SKILL.md` to check and auto-correct formatting.
