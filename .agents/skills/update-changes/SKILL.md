---
name: update-changes
description: >-
  Update buildingspy/CHANGES.txt for code, feature, bug-fix, or dependency
  changes in BuildingsPy. Use whenever modifying library behavior or
  dependencies so changelog entries follow Sphinx reStructuredText conventions.
---

# Update `buildingspy/CHANGES.txt`

## Overview

The changelog is located at `buildingspy/CHANGES.txt` (not at the repository root) and is included directly into Sphinx documentation via `doc/source/revisions.rst` with `SPHINXOPTS = -W` (warnings treated as errors). Every user-visible code change, bug fix, or dependency update must be recorded here in valid **reStructuredText (rST)**.

## Steps

1. **Check the active version**:
   - Read `buildingspy/VERSION` and the top of `buildingspy/CHANGES.txt`.
   - Locate the topmost section header, e.g.:
     ```rst
     Version 5.3.1, xxx
     ^^^^^^^^^^^^^^^^^^
     - xxx
     ```
   - Keep `, xxx` in the version header during development (it is only replaced with a release date when cutting the release). If the header's underline `^^^...` is ever created or changed, its length must exactly match the header line above it.

2. **Insert or replace the bullet entry**:
   - If the section currently contains the placeholder `- xxx`, replace `- xxx` with your new entry.
   - Otherwise, prepend your new bullet at the top of the current version's bullet list (newest changes first).

3. **Format the entry in reStructuredText**:
   - Use **double backticks** (`` ``identifier`` ``) for inline code, package names, flags, class/method names, and literals—never single backticks or Markdown links.
   - Start module-specific changes with `- In buildingspy/<path>/<file.py>, <past-tense description>.` and general/dependency changes with `- Updated ...` or `- Pinned ...`.
   - Wrap lines at ~78–80 characters using a 2-space hanging indent on continuation lines.
   - When an issue or PR URL applies, place `(https://github.com/lbl-srg/BuildingsPy/issues/<NNN>)` on its own 2-space-indented final line:
     ```rst
     - In buildingspy/fmi/__init__.py, changed XML parsing to use ``defusedxml``.
       (https://github.com/lbl-srg/BuildingsPy/issues/667)
     ```

4. **Validate Sphinx rendering**:
   Verify that `buildingspy/CHANGES.txt` builds cleanly with warnings treated as errors:
   ```bash
   make -C doc html
   ```
