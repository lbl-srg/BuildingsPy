#!/usr/bin/env python3
"""Audit BuildingsPy Python dependencies for release age and security advisories."""

import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tomllib
import urllib.request


def parse_pinned_file(path: pathlib.Path) -> dict[str, str]:
    pkgs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        part = line.split(";", 1)[0].strip()
        if "==" in part:
            name, ver = part.split("==", 1)
            pkgs[name.strip()] = ver.strip()
    return pkgs


def get_pypi_version_info(pkg: str, ver: str) -> dict:
    url = f"https://pypi.org/pypi/{pkg}/{ver}/json"
    req = urllib.request.Request(url, headers={"User-Agent": "BuildingsPy-dep-audit"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def query_osv_batch(pkg_vers: list[tuple[str, str]]) -> list[dict]:
    results = []
    for i in range(0, len(pkg_vers), 100):
        chunk = pkg_vers[i:i + 100]
        queries = [
            {"package": {"name": name, "ecosystem": "PyPI"}, "version": ver}
            for name, ver in chunk
        ]
        data = json.dumps({"queries": queries}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.osv.dev/v1/querybatch",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            results.extend(json.loads(resp.read().decode("utf-8"))["results"])
    return results


def list_venv_packages(venv_python: pathlib.Path) -> dict[str, str]:
    if not venv_python.exists():
        return {}
    out = subprocess.check_output(
        [
            str(venv_python),
            "-c",
            "import importlib.metadata as m, json; "
            "print(json.dumps({d.metadata['Name']: d.version "
            "for d in m.distributions() if d.metadata['Name'].lower() != 'buildingspy'}))",
        ],
        text=True,
    )
    return json.loads(out)


def dry_run_pip_resolve(
    venv_pip: pathlib.Path,
    req_files: list[pathlib.Path] | None = None,
    targets: list[pathlib.Path] | None = None,
) -> dict[str, str]:
    cmd = [
        str(venv_pip),
        "install",
        "--dry-run",
        "--ignore-installed",
        "--quiet",
        "--report",
        "-",
    ]
    for rf in req_files or []:
        cmd.extend(["-r", str(rf)])
    for target in targets or []:
        cmd.append(str(target))
    out = subprocess.check_output(cmd, text=True)
    report = json.loads(out)
    pkgs = {}
    for item in report.get("install", []):
        meta = item.get("metadata", {})
        name, ver = meta.get("name"), meta.get("version")
        if name and ver and name.lower() != "buildingspy":
            pkgs[name] = ver
    return pkgs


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
    args = parser.parse_args()

    repo = args.repo_root.resolve()
    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = now - datetime.timedelta(days=args.min_age_days)

    all_specs: dict[tuple[str, str], list[str]] = {}

    def add_map(src: str, mapping: dict[str, str]) -> None:
        for k, v in mapping.items():
            all_specs.setdefault((k, v), []).append(src)

    pyproject = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))
    for src_name, items in [
        ("pyproject:build", pyproject.get("build-system", {}).get("requires", [])),
        ("pyproject:core", pyproject.get("project", {}).get("dependencies", [])),
        (
            "pyproject:dev",
            pyproject.get("project", {}).get("optional-dependencies", {}).get("dev", []),
        ),
    ]:
        for item in items:
            part = item.split(";", 1)[0].strip()
            if "==" in part:
                name, ver = part.split("==", 1)
                all_specs.setdefault((name.strip(), ver.strip()), []).append(src_name)

    add_map("requirements.txt", parse_pinned_file(repo / "requirements.txt"))
    doc_req = repo / "doc/requirements.txt"
    if doc_req.exists():
        add_map("doc/requirements.txt", parse_pinned_file(doc_req))

    makefile_text = (repo / "Makefile").read_text(encoding="utf-8")
    for m in re.finditer(r"pip==([A-Za-z0-9_.*+-]+)", makefile_text):
        all_specs.setdefault(("pip", m.group(1)), []).append("Makefile")

    add_map(".venv", list_venv_packages(repo / ".venv/bin/python3"))
    add_map("doc/.venv", list_venv_packages(repo / "doc/.venv/bin/python3"))

    venv_pip = repo / ".venv/bin/pip"
    if venv_pip.exists():
        add_map("fresh-resolve:core", dry_run_pip_resolve(venv_pip, targets=[repo]))
        add_map(
            "fresh-resolve:root",
            dry_run_pip_resolve(venv_pip, req_files=[repo / "requirements.txt"]),
        )
        if doc_req.exists():
            add_map(
                "fresh-resolve:doc",
                dry_run_pip_resolve(
                    venv_pip, req_files=[repo / "requirements.txt", doc_req]
                ),
            )

    norm_map: dict[tuple[str, str], dict] = {}
    for (pkg, ver), srcs in all_specs.items():
        key = (re.sub(r"[-_.]+", "-", pkg).lower(), ver)
        entry = norm_map.setdefault(key, {"name": pkg, "ver": ver, "srcs": set()})
        entry["srcs"].update(srcs)

    items = [norm_map[k] for k in sorted(norm_map.keys())]
    pkg_vers = [(it["name"], it["ver"]) for it in items]
    print(
        f"Auditing {len(pkg_vers)} direct + transitive package versions "
        f"(cutoff={cutoff.isoformat()})..."
    )
    osv_results = query_osv_batch(pkg_vers)

    alerts = []
    for it, osv_res in zip(items, osv_results):
        pkg, ver = it["name"], it["ver"]
        sources = ",".join(sorted(it["srcs"]))
        try:
            vinfo = get_pypi_version_info(pkg, ver)
        except Exception as exc:
            msg = f"[ERROR] {pkg}=={ver} ({sources}): {exc}"
            print(msg)
            alerts.append(msg)
            continue

        times = [
            u["upload_time_iso_8601"]
            for u in vinfo.get("urls", [])
            if "upload_time_iso_8601" in u
        ]
        upload_str = max(times) if times else "UNKNOWN"
        too_new = False
        age_str = "?"
        if times:
            dt = datetime.datetime.fromisoformat(upload_str.replace("Z", "+00:00"))
            age = now - dt
            age_str = f"{age.days}d {age.seconds // 3600}h"
            if dt > cutoff:
                too_new = True

        pypi_vulns = vinfo.get("vulnerabilities", [])
        osv_vulns = osv_res.get("vulns", [])
        flags = []
        if too_new:
            flags.append(f"TOO_NEW(uploaded={upload_str}, age={age_str})")
        if pypi_vulns:
            flags.append(f"PYPI_VULNS={[v['id'] for v in pypi_vulns]}")
        if osv_vulns:
            flags.append(f"OSV_VULNS={[v['id'] for v in osv_vulns]}")

        status = "OK" if not flags else "ALERT: " + "; ".join(flags)
        line = f"  {pkg}=={ver:12s} | {upload_str} ({age_str:>8s}) | {status} | [{sources}]"
        print(line)
        if flags:
            alerts.append(line)

    if alerts:
        print(f"\nFAILED: {len(alerts)} alert(s) detected:", file=sys.stderr)
        for alert in alerts:
            print(f"  {alert}", file=sys.stderr)
        return 1

    print(
        f"\nPASSED: All {len(pkg_vers)} packages are >= {args.min_age_days:g} days old "
        "and have 0 security advisories."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
