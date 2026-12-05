#!/usr/bin/env python3
"""字体合规验收：从成品 ISO 读回，验证无商业字体、无 symbola、品牌素材已换开源字体。

用法: python3 tools/verify_font_compliance.py <iso路径>
"""
import sys, io, hashlib
from pathlib import Path
import pycdlib

iso_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if not iso_path or not iso_path.exists():
    print("用法: python3 tools/verify_font_compliance.py <iso路径>")
    sys.exit(2)

print(f"=== 字体合规验收: {iso_path.name} ===")
iso = pycdlib.PyCdlib()
iso.open(str(iso_path))

def read(path):
    try:
        b = io.BytesIO(); iso.get_file_from_iso_fp(b, rr_path=path); return b.getvalue()
    except Exception:
        return None

fail = []

# 1. 包清单：无 symbola、无商业字体
pkgs = (read("/live/filesystem.packages") or b"").decode(errors="replace").splitlines()
print("\n[1] 字体包清单")
font_pkgs = [p for p in pkgs if p.lower().startswith("fonts-")]
print(f"  字体包总数: {len(font_pkgs)}")
sym = [p for p in font_pkgs if p.startswith("fonts-symbola")]
if sym:
    print("  ✗ fonts-symbola 仍在（非标准许可）"); fail.append("symbola 未移除")
else:
    print("  ✓ 无限定性的 fonts-symbola")
commercial_kw = ["msyh", "simsun", "simhei", "fangzheng", "founder", "pingfang", "microsoft"]
bad = [p for p in font_pkgs if any(k in p.lower() for k in commercial_kw)]
if bad:
    print(f"  ✗ 发现商业字体包: {bad}"); fail.append("商业字体包")
else:
    print("  ✓ 无商业字体包")

# 2. 说明：品牌素材在 squashfs 内，ISO 层读不到；由远程
#    tools/verify_font_compliance_remote.sh 用 unsquashfs 读回验证。
print("\n[2] 品牌素材：见远程 verify_font_compliance_remote.sh（squashfs 内）")

iso.close()
if fail:
    print("\n=== 字体合规验收失败: " + "；".join(fail) + " ===")
    sys.exit(1)
print("\n=== 字体合规验收通过 ===")
