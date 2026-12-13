#!/usr/bin/env python3
"""Verify Horizon version alignment across metadata and standalone boundary invariants."""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    errors: list[str] = []

    xu_xun = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m_ver = re.search(r'^version:\s*!ver\s+([^\s]+)$', xu_xun, re.MULTILINE)
    m_xu = re.search(r'^xu:\s*!ver\s+([^\s]+)$', xu_xun, re.MULTILINE)
    if not m_ver:
        errors.append("xu.xun: missing `version: !ver X.Y.Z`")
        ver = ""
    else:
        ver = m_ver.group(1)
    if not m_xu:
        errors.append("xu.xun: missing `xu: !ver A.B.C`")
        xu_ver = ""
    else:
        xu_ver = m_xu.group(1)

    manifest = (ROOT / "manifest.xun").read_text(encoding="utf-8")
    m_man = re.search(r'^version\s*=\s*"([^"]+)"', manifest, re.MULTILINE)
    if not m_man:
        errors.append("manifest.xun: missing `version = \"...\"`")
    elif ver and m_man.group(1) != ver:
        errors.append(f"manifest.xun: version {m_man.group(1)!r} != xu.xun {ver!r}")

    main_xu = (ROOT / "main.xu").read_text(encoding="utf-8")
    m_cli = re.search(r'println\("Horizon\s+(\d+\.\d+\.\d+)"\)', main_xu)
    if not m_cli:
        errors.append('main.xu: missing `println("Horizon X.Y.Z")`')
    elif ver and m_cli.group(1) != ver:
        errors.append(f"main.xu: --version {m_cli.group(1)!r} != xu.xun {ver!r}")

    if ver:
        parts = ver.split(".")
        major_minor = ".".join(parts[:2]) if len(parts) >= 2 else ver
        ua_expected = f'"Horizon/{major_minor}"'
        cfg_xu = (ROOT / "engine" / "config.xu").read_text(encoding="utf-8")
        if ua_expected not in cfg_xu:
            errors.append(f"engine/config.xu: expected User-Agent string {ua_expected} not found")

    # Enforce 100% standalone repository boundary (no ../xuos coupling in code or build config)
    scan_paths: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if rel.parts[0] in {".git", "build", "scripts"}:
            continue
        if p.suffix == ".xu" or rel.name in {"xu.xun", "manifest.xun", "Makefile"}:
            scan_paths.append(p)

    for p in sorted(scan_paths):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if "../xuos" in text or "..\\xuos" in text:
            errors.append(f"{p.relative_to(ROOT)}: forbidden external ../xuos reference found")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    print(f"PASS: Horizon version {ver} (xu {xu_ver}) and standalone boundary verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
