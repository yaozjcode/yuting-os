#!/usr/bin/env python3
"""验收 Win10 风格桌面 ISO：从成品读回桌面/软件/配置。

用法: python3 tools/verify_desktop_iso.py <iso文件> [open]
"""
import io
import pathlib
import sys

try:
    import pycdlib
except ImportError:
    sys.exit("需要 pycdlib: python3 -m pip install pycdlib")


def read_iso_file(iso, path):
    buf = io.BytesIO()
    iso.get_file_from_iso_fp(buf, rr_path=path)
    return buf.getvalue().decode(errors="replace")


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("用法: python3 tools/verify_desktop_iso.py <iso文件> [open]")
    iso_path = pathlib.Path(sys.argv[1])
    edition = sys.argv[2] if len(sys.argv) == 3 else "open"
    if not iso_path.is_file():
        sys.exit(f"FAIL 文件不存在: {iso_path}")

    iso = pycdlib.PyCdlib()
    iso.open(str(iso_path))
    failures = []

    # 1. 包清单：Cinnamon + 对应软件
    pkgs_txt = read_iso_file(iso, "/live/filesystem.packages")
    pkg_names = {line.split("\t")[0] for line in pkgs_txt.splitlines() if line.strip()}
    print(f"rootfs 包数: {len(pkg_names)}")

    required = [
        "cinnamon", "nemo", "gedit", "gimp", "gnome-calculator", "atril",
        "ristretto", "file-roller", "gnome-screenshot", "libreoffice-writer",
        "libreoffice-calc", "libreoffice-impress", "vlc", "firefox-esr",
        "gnome-terminal", "fonts-noto-cjk", "ibus-pinyin",
        "arc-theme", "papirus-icon-theme", "dmz-cursor-theme",
        "openssh-server", "sudo", "live-boot",
    ]
    for p in required:
        ok = any(n == p or n.startswith(p + ":") for n in pkg_names)
        print(f"  {'✓' if ok else '✗'} 包 {p}")
        if not ok:
            failures.append(f"缺包 {p}")

    # 旧 XFCE 不应再作为主桌面（package task-xfce-desktop 不应出现）
    if any(n.startswith("task-xfce") for n in pkg_names):
        print("  ⚠ 仍存在 task-xfce 包（可能是依赖带入，需人工确认）")

    # 2. Win10 配置文件是否注入（在 squashfs 内，这里用 ISO 层无法直读；
    #    改由远程 unsquashfs 验证，脚本末尾提示）
    print("\n[提示] Win10 hook/自启动项在 squashfs 内，需用远程 unsquashfs 验证：")
    print("  unsquashfs -l /tmp/fs.squashfs | grep -E 'yuting-win10-setup|0300|autostart'")

    # 3. 卷标
    vol = iso.pvd.volume_identifier.decode(errors="replace").strip()
    expect = "YUTING_" + edition
    print(f"\n卷标: {vol} (期望 {expect})")
    if vol != expect:
        failures.append(f"卷标不符: {vol} != {expect}")

    iso.close()

    if failures:
        print("\n=== 结果: FAIL ===")
        for f in failures:
            print(" -", f)
        return 1
    print("\n=== 结果: PASS ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
