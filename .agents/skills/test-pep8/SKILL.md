---
name: test-pep8
description: >-
  Check and auto-format Python code in BuildingsPy for PEP 8 compliance using
  the Makefile autopep8 targets. Use whenever creating or modifying Python files
  in buildingspy/.
---

# Check and Fix PEP 8 Formatting in BuildingsPy

## Overview

`Makefile` defines the project's PEP 8 check and auto-formatting workflow using `autopep8` inside `.venv`:

```makefile
PEP8_ARGS=--recursive --max-line-length=100 \
  --exclude="*/thirdParty/*,buildingspy/development/openmodelica_run.template" \
  --ignore="E402" \
  --aggressive --aggressive --aggressive \
  buildingspy
```

## Steps

1. **Check PEP 8 compliance (non-destructive diff)**:
   Run from the repository root:
   ```bash
   make pep8
   ```
   - Automatically ensures `.venv` is built (`venv` prerequisite).
   - Runs `.venv/bin/autopep8 --diff $(PEP8_ARGS)`.
   - **Pass criterion**: exits with code `0` and produces **no diff output** after the `autopep8 --diff ...` command line.

2. **Auto-correct formatting issues**:
   - To format files in place on a dirty working tree (when you already have uncommitted feature edits):
     ```bash
     .venv/bin/autopep8 --in-place --recursive --max-line-length=100 \
       --exclude="*/thirdParty/*,buildingspy/development/openmodelica_run.template" \
       --ignore="E402" --aggressive --aggressive --aggressive buildingspy
     ```
     Then re-run `make pep8` and confirm the diff output is empty.
   - **Note on `make pep8 PEP8_CORRECT_CODE=true`**:
     In `Makefile` (and `.travis.yml`), `make pep8 PEP8_CORRECT_CODE=true` runs `autopep8 --in-place` followed immediately by `git diff --exit-code .`. On a clean committed branch (CI), exit code `0` confirms no formatting changes were needed; on a dirty working tree with uncommitted edits, `git diff --exit-code .` will exit non-zero because of your unstaged feature changes. Always verify with `make pep8` that `autopep8 --diff` produces empty output.
