#!/usr/bin/env python3
"""Audit BuildingsPy Python dependencies in pyproject.toml and uv.lock for release age and transitive PyPI + OSV/GHSA security advisories."""

from __future__ import annotations

import argparse
import importlib.util
import pathlib
import sys
import tomllib


def load_verify_pins(repo: pathlib.Path):
    vp_path = repo / ".agents" / "skills" / "pin-dependencies" / "scripts" / "verify_pins.py"
    spec = importlib.util.spec_from_file_location("verify_pins", vp_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["verify_pins"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=pathlib.Path,
        default=pathlib.Path.cwd(),
        help="Path to the BuildingsPy repository root (default: current directory).",
    )
    parser.add_argument(
        "--min-age-days",
        type=float,
        default=3.0,
        help="Minimum allowed package age in days on PyPI (default: 3).",
    )
    parser.add_argument(
        "--ignore-advisory",
        action="append",
        default=[],
        help="Explicitly ignore an unfixed advisory ID (GHSA-..., PYSEC-..., CVE-...); repeatable.",
    )
    parser.add_argument(
        "--no-ignore-file",
        action="store_true",
        help="Ignore .agents/skills/pin-dependencies/ignored-advisories.toml.",
    )
    args = parser.parse_args()

    repo = args.repo_root.resolve()
    vp = load_verify_pins(repo)

    ignored, ignore_errs = vp.load_ignored_advisories(
        repo, None, args.no_ignore_file, args.ignore_advisory
    )
    if ignore_errs:
        for err in ignore_errs:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1

    pypi_specs: dict[tuple[str, str], set[str]] = {}
    for rel_dir in [pathlib.Path("."), pathlib.Path("doc")]:
        pp_path = repo / rel_dir / "pyproject.toml"
        lock_path = repo / rel_dir / "uv.lock"
        if pp_path.is_file():
            pp = tomllib.loads(pp_path.read_text(encoding="utf-8"))
            sections = [
                ("build", pp.get("build-system", {}).get("requires", [])),
                ("core", pp.get("project", {}).get("dependencies", [])),
            ]
            for extra_k, extra_v in pp.get("project", {}).get("optional-dependencies", {}).items():
                sections.append((f"extra:{extra_k}", extra_v))
            for sec_name, items in sections:
                for item in items:
                    part = item.split(";", 1)[0].strip()
                    if "==" in part:
                        name, ver = part.split("==", 1)
                        pypi_specs.setdefault((name.strip(), ver.strip()), set()).add(
                            f"{rel_dir / 'pyproject.toml'}:{sec_name}"
                        )
        if lock_path.is_file():
            lock = tomllib.loads(lock_path.read_text(encoding="utf-8"))
            for pkg_entry in lock.get("package", []):
                if "registry" in pkg_entry.get("source", {}):
                    pypi_specs.setdefault(
                        (pkg_entry["name"], pkg_entry["version"]), set()
                    ).add(str(rel_dir / "uv.lock"))

    findings: dict = {}
    errors: list[str] = []
    errors.extend(vp.audit_pypi_packages(pypi_specs, args.min_age_days, findings))
    osv_errs, adv_src = vp.audit_osv_and_ghsa(pypi_specs, [], findings)
    errors.extend(osv_errs)
    eval_errs, ignored_count = vp.evaluate_advisory_findings(findings, ignored, args.min_age_days)
    errors.extend(eval_errs)

    if errors:
        print(f"FAILED: {len(errors)} alert(s) detected:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    unique_pkgs = len({(vp.normalize_pkg_name(k[0]), k[1]) for k in pypi_specs})
    ignore_note = f" ({ignored_count} allowlisted unfixed advisory(ies))" if ignored_count else ""
    print(
        f"PASSED: All {unique_pkgs} direct + transitive packages are >= {args.min_age_days:g} days old "
        f"and passed PyPI + {adv_src} advisory checks{ignore_note}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
