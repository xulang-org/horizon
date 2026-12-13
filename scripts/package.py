#!/usr/bin/env python3
"""Package Horizon binaries, assets, and platform bundles cleanly."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]

TARGET_BINS = {
    "macos-arm64": ("horizon", "build/horizon-macos-arm64"),
    "macos-x64": ("horizon", "build/horizon-macos-x64"),
    "linux-x64": ("horizon", "build/horizon-linux-x64"),
    "linux-arm64": ("horizon", "build/horizon-linux-arm64"),
    "windows-x64": ("horizon.exe", "build/horizon-windows-x64.exe"),
    "xuos-x64": ("horizon.xex", "build/horizon.xex"),
    "xuos-arm64": ("horizon-arm64.xex", "build/horizon-arm64.xex"),
}


def host_target() -> str:
    sys_map = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}
    arch_map = {"arm64": "arm64", "ARM64": "arm64", "aarch64": "arm64", "x86_64": "x64", "AMD64": "x64"}
    s = sys_map.get(platform.system())
    a = arch_map.get(platform.machine())
    if not s or not a:
        raise SystemExit(f"Unsupported host: {platform.system()} {platform.machine()}")
    return f"{s}-{a}"


def read_horizon_version() -> str:
    text = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m = re.search(r"^version:\s*!ver\s+([^\s]+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit("Unable to read `version: !ver ...` from xu.xun")
    return m.group(1)


def find_xu_compiler() -> str:
    env_xu = os.environ.get("XU")
    if env_xu and Path(env_xu).is_file():
        return env_xu
    local_xu = ROOT.parent / "xu" / "bin" / ("xu.exe" if platform.system() == "Windows" else "xu")
    if local_xu.is_file():
        return str(local_xu)
    which_xu = shutil.which("xu")
    if which_xu:
        return which_xu
    raise SystemExit("Xu compiler not found; set XU or add xu to PATH")


def ensure_binary(target: str, explicit_bin: Path | None) -> Path:
    if explicit_bin is not None:
        if not explicit_bin.is_file():
            raise SystemExit(f"Specified binary does not exist: {explicit_bin}")
        return explicit_bin
    _, rel_out = TARGET_BINS[target]
    out_path = ROOT / rel_out
    if target == host_target() and (ROOT / "build" / ("horizon.exe" if target.startswith("windows-") else "horizon")).is_file():
        return ROOT / "build" / ("horizon.exe" if target.startswith("windows-") else "horizon")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    xu_bin = find_xu_compiler()
    env = os.environ.copy()
    local_xu_root = ROOT.parent / "xu"
    if local_xu_root.is_dir() and "XU_ROOT" not in env:
        env["XU_ROOT"] = str(local_xu_root)
        env["XU_STDLIB_ROOT"] = str(local_xu_root / "src")
        env["XUPATH"] = str(local_xu_root / "src")
    subprocess.run([xu_bin, "build", f"--target={target}", ".", "-o", str(out_path)], cwd=ROOT, env=env, check=True)
    return out_path


def copy_assets(dest_assets: Path) -> None:
    if dest_assets.exists():
        shutil.rmtree(dest_assets)
    dest_assets.mkdir(parents=True, exist_ok=True)
    src_assets = ROOT / "assets"
    for item in ("font.ttf", "mono.ttf", "cjk.ttf", "icons.ttf", "FONT_LICENSE.txt"):
        p = src_assets / item
        if p.is_file():
            shutil.copy2(p, dest_assets / item)


def write_sha256_entry(sums_file: Path, artifact: Path) -> None:
    h = hashlib.sha256()
    with artifact.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    digest = h.hexdigest()
    entries: dict[str, str] = {}
    if sums_file.is_file():
        for line in sums_file.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) == 2:
                entries[parts[1].lstrip("*")] = parts[0]
    entries[artifact.name] = digest
    lines = [f"{entries[k]}  {k}" for k in sorted(entries)]
    sums_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_macos_app(out_dir: Path, version: str, bin_path: Path) -> Path:
    app_dir = out_dir / "Horizon.app"
    if app_dir.exists():
        shutil.rmtree(app_dir)
    contents = app_dir / "Contents"
    macos_dir = contents / "MacOS"
    res_dir = contents / "Resources"
    macos_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    dst_bin = macos_dir / "horizon"
    shutil.copy2(bin_path, dst_bin)
    dst_bin.chmod(0o755)
    copy_assets(res_dir / "assets")

    plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>Horizon</string>
    <key>CFBundleExecutable</key>
    <string>horizon</string>
    <key>CFBundleIdentifier</key>
    <string>org.xulang.horizon</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>Horizon</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{version}</string>
    <key>CFBundleVersion</key>
    <string>{version}</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
"""
    (contents / "Info.plist").write_text(plist, encoding="utf-8")
    print(f"PASS: Built macOS app bundle at {app_dir}")
    return app_dir


def build_portable_dist(out_dir: Path, target: str, version: str, bin_path: Path, make_archive: bool) -> Path:
    bin_name, _ = TARGET_BINS[target]
    stage = out_dir / f"horizon-{version}-{target}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True, exist_ok=True)

    dst_bin = stage / bin_name
    shutil.copy2(bin_path, dst_bin)
    if not target.startswith("windows-"):
        dst_bin.chmod(0o755)

    copy_assets(stage / "assets")
    for doc in ("LICENSE", "README.md", "ARCHITECTURE.md"):
        p = ROOT / doc
        if p.is_file():
            shutil.copy2(p, stage / doc)
    if target.startswith("xuos-"):
        shutil.copy2(ROOT / "manifest.xun", stage / "manifest.xun")
    if target.startswith("linux-"):
        desktop = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Horizon\n"
            "GenericName=Web Browser\n"
            "Comment=Standalone Pure-Xu Web Browser & Engine\n"
            "Exec=horizon %U\n"
            "Terminal=false\n"
            "Categories=Network;WebBrowser;\n"
        )
        (stage / "horizon.desktop").write_text(desktop, encoding="utf-8")

    print(f"PASS: Staged portable package at {stage}")
    if make_archive:
        sums_file = out_dir / "SHA256SUMS.txt"
        if target.startswith("windows-"):
            arch = out_dir / f"horizon-{version}-{target}.zip"
            with zipfile.ZipFile(arch, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for p in sorted(stage.rglob("*")):
                    if p.is_file():
                        zf.write(p, p.relative_to(out_dir))
        else:
            arch = out_dir / f"horizon-{version}-{target}.tar.gz"
            with tarfile.open(arch, "w:gz") as tf:
                tf.add(stage, arcname=stage.name)
        write_sha256_entry(sums_file, arch)
        print(f"PASS: Created archive {arch} (checksum recorded in {sums_file})")
    return stage


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="host", help="Target name or 'host'")
    parser.add_argument("--bin", type=Path, default=None, help="Path to prebuilt binary")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "build" / "dist", help="Output distribution directory")
    parser.add_argument("--macos-app", action="store_true", help="Build Horizon.app macOS bundle")
    parser.add_argument("--archive", action="store_true", help="Create .tar.gz/.zip archive and SHA256SUMS.txt")
    args = parser.parse_args()

    target = host_target() if args.target == "host" else args.target
    if target not in TARGET_BINS:
        raise SystemExit(f"Unknown target {target!r}; choose from {', '.join(sorted(TARGET_BINS))}")

    version = read_horizon_version()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    bin_path = ensure_binary(target, args.bin.resolve() if args.bin else None)

    build_portable_dist(out_dir, target, version, bin_path, args.archive)
    if args.macos_app:
        if not target.startswith("macos-"):
            raise SystemExit("--macos-app requires a macos-* target")
        build_macos_app(out_dir, version, bin_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
