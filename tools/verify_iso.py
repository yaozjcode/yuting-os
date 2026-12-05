#!/usr/bin/env python3
"""反向验证 ISO 产物：从成品读回引导记录、卷标、文件清单与完整性。

用法: python3 tools/verify_iso.py <iso文件>
"""
import hashlib
import io
import pathlib
import sys

try:
    import pycdlib
except ImportError:
    sys.exit("需要 pycdlib: python3 -m pip install pycdlib")


def check(iso_path: pathlib.Path) -> int:
    if not iso_path.is_file():
        print(f"FAIL 文件不存在: {iso_path}")
        return 1

    size = iso_path.stat().st_size
    sha = hashlib.sha256()
    with iso_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            sha.update(chunk)
    print(f"文件: {iso_path}")
    print(f"大小: {size} 字节 ({size / 1024 / 1024:.1f} MB)")
    print(f"SHA256: {sha.hexdigest()}")

    iso = pycdlib.PyCdlib()
    iso.open(str(iso_path))
    failures = []

    vol = iso.pvd.volume_identifier.decode(errors="replace").strip()
    print(f"卷标: {vol}")
    if not vol:
        failures.append("卷标为空")

    eltorito = iso.eltorito_boot_catalog is not None
    print(f"El Torito 引导记录: {'PASS' if eltorito else 'FAIL'}")
    if not eltorito:
        failures.append("缺少 El Torito 引导记录")

    print(f"Joliet: {iso.joliet_vd is not None}  RockRidge: {iso.rock_ridge is not None}")

    names = []
    try:
        for root, _dirs, files in iso.walk(rr_path="/"):
            for name in files:
                names.append(f"{root}/{name}" if root != "/" else f"/{name}")
    except Exception as exc:  # noqa: BLE001
        failures.append(f"枚举文件失败: {exc}")

    print(f"文件数: {len(names)}")
    for name in sorted(names):
        print(f"  {name}")

    must_have = [
        "/isolinux/isolinux.cfg",
        "/live/vmlinuz",
        "/live/initrd.img",
        "/live/filesystem.squashfs",
    ]
    for needle in must_have:
        ok = any(n == needle or n.endswith(needle) for n in names)
        print(f"存在 {needle}: {'PASS' if ok else 'FAIL'}")
        if not ok:
            failures.append(f"缺少 {needle}")

    cfg = io.BytesIO()
    try:
        iso.get_file_from_iso_fp(cfg, rr_path="/isolinux/isolinux.cfg")
        text = cfg.getvalue().decode(errors="replace")
        print("--- isolinux.cfg ---")
        print("\n".join(line for line in text.splitlines() if line.strip())[:1500])
    except Exception as exc:  # noqa: BLE001
        failures.append(f"读取 isolinux.cfg 失败: {exc}")

    iso.close()

    if failures:
        print("\n=== 结果: FAIL ===")
        for item in failures:
            print(" -", item)
        return 1
    print("\n=== 结果: PASS ===")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("用法: python3 tools/verify_iso.py <iso文件>")
    raise SystemExit(check(pathlib.Path(sys.argv[1])))
