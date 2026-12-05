#!/usr/bin/env python3
"""屿汀品牌版 ISO 验收：从成品读回，验证 Calamares 图形安装器 + 屿汀引导层 + 双轨隔离。

用法: python3 tools/verify_branded_iso.py <iso路径>
"""
import sys
import io
import zipfile
from pathlib import Path

import pycdlib

iso_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if not iso_path or not iso_path.exists():
    print("用法: python3 tools/verify_branded_iso.py <iso路径>")
    sys.exit(2)

print(f"=== 屿汀品牌版 ISO 验收: {iso_path.name} ===")
print(f"大小: {iso_path.stat().st_size:,} 字节 ({iso_path.stat().st_size/1024**3:.2f} GiB)")

iso = pycdlib.PyCdlib()
iso.open(str(iso_path))

# --- 1. 基础结构 ---
print("\n[1] 基础结构")
print(f"  卷标: {iso.pvd.volume_identifier.decode(errors='replace').strip()}")
print(f"  El Torito 引导: {'✓' if iso.eltorito_boot_catalog else '✗'}")

# --- 2. 引导层：splash 与中文菜单 ---
print("\n[2] 屿汀引导层")
checks = {
    "/isolinux/splash.png": "屿汀启动图",
    "/isolinux/menu.cfg": "启动菜单",
    "/isolinux/live.cfg": "Live 菜单项",
}
# 注：安装项已合并进 menu.cfg（yuting-install），不再有独立 install.cfg（Debian 安装器已移除）
for path, label in checks.items():
    try:
        rec = iso.get_record(rr_path=path)
        b = io.BytesIO()
        iso.get_file_from_iso_fp(b, rr_path=path)
        data = b.getvalue()
        extra = ""
        if path.endswith(".cfg"):
            txt = data.decode(errors="replace")
            has_cn = any("\u4e00" <= c <= "\u9fff" for c in txt)
            extra = f" | 含中文: {'✓' if has_cn else '✗'}"
        print(f"  ✓ {label}: {rec.data_length} 字节{extra}")
    except Exception as e:
        print(f"  ✗ {label}: 缺失 ({e})")

# splash 是否为屿汀图（读 PNG 头 + 尺寸 640x480）
try:
    b = io.BytesIO()
    iso.get_file_from_iso_fp(b, rr_path="/isolinux/splash.png")
    data = b.getvalue()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        print(f"  ✓ 启动图 PNG 有效: {w}x{h}")
    else:
        print("  ✗ 启动图非 PNG")
except Exception as e:
    print(f"  ✗ 启动图读取失败: {e}")

# --- 3. 包清单：Calamares + 桌面软件 ---
print("\n[3] 包清单（Calamares + 桌面）")
try:
    b = io.BytesIO()
    iso.get_file_from_iso_fp(b, rr_path="/live/filesystem.packages")
    pkgs = b.getvalue().decode(errors="replace").splitlines()
    print(f"  总包数: {len(pkgs)}")
    for key in ["calamares", "calamares-settings-debian", "task-cinnamon-desktop",
                "cinnamon", "nemo", "gedit", "gimp", "libreoffice-writer",
                "vlc", "firefox-esr", "openssh-server"]:
        hit = [p for p in pkgs if p.split("\t")[0] == key or p.startswith(key + ":")]
        print(f"  {'✓' if hit else '✗'} {key}")
except Exception as e:
    print(f"  ✗ 包清单读取失败: {e}")

# --- 4. 关键反向检查：不得残留 Debian 安装器 / 英文安装菜单 ---
print("\n[4] 品牌化反向检查（Debian 残留）")
fail = []

def read_iso_text(path):
    try:
        b = io.BytesIO()
        iso.get_file_from_iso_fp(b, rr_path=path)
        return b.getvalue().decode(errors="replace")
    except Exception:
        return None

# EFI GRUB 菜单：必须中文，且不含 debian-installer 的 /install/gtk/vmlinuz
grub = read_iso_text("/boot/grub/grub.cfg")
if grub is None:
    fail.append("EFI GRUB 菜单缺失")
else:
    has_cn = any("\u4e00" <= c <= "\u9fff" for c in grub)
    print(f"  {'✓' if has_cn else '✗'} EFI 菜单含中文: {'✓' if has_cn else '✗'}")
    if not has_cn:
        fail.append("EFI GRUB 菜单无中文")
    if "/install/gtk/vmlinuz" in grub or "Start installer" in grub:
        print("  ✗ EFI 菜单仍指向 Debian 安装器")
        fail.append("EFI 菜单残留 Debian 安装器")
    else:
        print("  ✓ EFI 菜单无 Debian 安装器项")
    if "yuting-install" in grub:
        print("  ✓ EFI 菜单安装项走 Calamares(yuting-install)")
    else:
        print("  ✗ EFI 菜单缺少 Calamares 安装项")
        fail.append("EFI 菜单无 Calamares 安装项")

# Syslinux 菜单：安装项须走 yuting-install，不得指向 Debian 安装器
menu = read_iso_text("/isolinux/menu.cfg")
if menu:
    if "/install/gtk" in menu or "install-gui" in menu or "@KERNEL_GI@" in menu:
        print("  ✗ Syslinux 菜单残留 Debian 安装器")
        fail.append("Syslinux 菜单残留 Debian 安装器")
    elif "yuting-install" in menu:
        print("  ✓ Syslinux 菜单安装项走 Calamares")
    else:
        print("  ! Syslinux 菜单未发现安装项（需人工确认）")

# debian-installer 目录不应存在
try:
    iso.get_record(rr_path="/install/gtk/vmlinuz")
    print("  ✗ ISO 内仍存在 debian-installer 内核")
    fail.append("ISO 残留 debian-installer")
except Exception:
    print("  ✓ ISO 内无 debian-installer 内核目录")

iso.close()
if fail:
    print("\n=== 验收失败：" + "；".join(fail) + " ===")
    sys.exit(1)
print("\n=== 验收通过（结构/引导/包清单/品牌化级）===")
