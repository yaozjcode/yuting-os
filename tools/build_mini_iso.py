#!/usr/bin/env python3
"""在 Windows / 任意有 Python 的机器上构建最小可启动 Yuting OS ISO。

不依赖 Docker / WSL / 外部 C 工具：
  - .deb 用 Python 解析 ar + tar.xz
  - initramfs 用纯 Python 写 cpio newc + gzip
  - ISO 用纯 Python 库 pycdlib 生成（含 El Torito / boot info table）

产物：release/artifacts/yuting-1.0.2-minimal-amd64.iso

注意：这是"验证可启动性"的最小 live ISO（busybox 根文件系统），
完整 Debian 发行版 ISO 仍需在 Linux 上用 build/build.sh 构建。
"""

import gzip
import hashlib
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile
import time

try:
    import pycdlib
except ImportError:
    print("缺少依赖：请先运行 python3 -m pip install -i https://pypi.org/simple pycdlib")
    sys.exit(1)

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / ".build" / "mini-iso"
OUT = ROOT / "release" / "artifacts"

POOL = "https://deb.debian.org/debian/pool/main"
DEBS = {
    "busybox": POOL + "/b/busybox/busybox-static_1.35.0-4+deb12u1+b1_amd64.deb",
    "kernel": POOL + "/l/linux/linux-image-6.1.0-50-amd64-unsigned_6.1.176-1_amd64.deb",
    "isolinux": POOL + "/s/syslinux/isolinux_6.04~git20190206.bf6db5b4+dfsg1-3.2_all.deb",
    "syslinux": POOL + "/s/syslinux/syslinux-common_6.04~git20190206.bf6db5b4+dfsg1-3.2_all.deb",
}


def download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        print("  已缓存: " + dest.name)
        return
    print("  下载: " + dest.name)
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(dest), url], check=True)


def extract_deb(deb_path, dest):
    """解析 Debian ar 包并解出 data.tar.*。"""
    data = deb_path.read_bytes()
    if not data.startswith(b"!<arch>\n"):
        raise ValueError("不是 ar 归档: " + str(deb_path))
    dest.mkdir(parents=True, exist_ok=True)
    pos = 8
    while pos + 60 <= len(data):
        header = data[pos:pos + 60]
        name = header[0:16].decode("ascii", "replace").strip().rstrip("/")
        try:
            size = int(header[48:58].decode("ascii").strip())
        except ValueError:
            break
        payload = data[pos + 60:pos + 60 + size]
        if name.startswith("data.tar"):
            mode = "r:"
            if name.endswith(".xz"):
                mode += "xz"
            elif name.endswith(".gz"):
                mode += "gz"
            elif name.endswith(".bz2"):
                mode += "bz2"
            else:
                mode += ""
            with tarfile.open(fileobj=io.BytesIO(payload), mode=mode) as tar:
                tar.extractall(dest)
            return
        pos += 60 + size + (size % 2)
    raise ValueError("未找到 data.tar: " + str(deb_path))


def find_one(base, pattern):
    hits = sorted(str(p) for p in pathlib.Path(base).rglob(pattern))
    if not hits:
        raise FileNotFoundError("%s 中未找到 %s" % (base, pattern))
    return hits[0]


def cpio_newc(rootfs, output_path):
    """把目录树写成 cpio newc 归档，再用 gzip 压缩。"""
    buf = bytearray()
    ino = [1]

    def pad(n):
        return (4 - (n % 4)) % 4

    def entry(name, mode, data):
        name_bytes = name.encode("utf-8") + b"\0"
        fields = [
            "070701",
            "%08x" % ino[0], "%08x" % mode,
            "00000000", "00000000", "00000001",
            "00000000", "%08x" % len(data),
            "00000000", "00000000", "00000000", "00000000",
            "%08x" % len(name_bytes), "00000000",
        ]
        ino[0] += 1
        head = ("".join(fields)).encode("ascii") + name_bytes
        buf.extend(head)
        buf.extend(b"\0" * pad(len(head)))
        buf.extend(data)
        buf.extend(b"\0" * pad(len(data)))

    for current, dirs, files in os.walk(rootfs):
        dirs.sort()
        files.sort()
        for d in dirs:
            entry(os.path.relpath(os.path.join(current, d), rootfs).replace("\\", "/"),
                  0o40755, b"")
        for f in files:
            path = os.path.join(current, f)
            rel = os.path.relpath(path, rootfs).replace("\\", "/")
            if os.path.islink(path):
                entry(rel, 0o120777, os.readlink(path).encode("utf-8"))
            else:
                st = os.stat(path)
                mode = 0o100755 if st.st_mode & 0o111 else 0o100644
                entry(rel, mode, pathlib.Path(path).read_bytes())

    entry("TRAILER!!!", 0, b"")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(output_path, "wb", compresslevel=9) as handle:
        handle.write(bytes(buf))
    return len(buf)


INIT_SCRIPT = """#!/bin/sh
/bin/mount -t proc proc /proc
/bin/mount -t sysfs sysfs /sys
/bin/mount -t devtmpfs devtmpfs /dev
/bin/mkdir -p /dev/pts /run /tmp
/bin/mount -t devpts devpts /dev/pts
/bin/busybox --install -s /bin
echo ""
echo "  Yuting OS 1.0.2 - minimal live ISO"
echo "  Debian bookworm kernel + busybox rootfs"
echo "  Type 'busybox --list' to see available commands"
echo ""
exec /bin/sh
"""

ISOLINUX_CFG = """DEFAULT yuting
LABEL yuting
  MENU LABEL Yuting OS 1.0.2 (minimal)
  KERNEL /vmlinuz
  APPEND initrd=/initrd.gz console=tty0 quiet
PROMPT 0
TIMEOUT 30
"""


def build():
    (WORK / "debs").mkdir(parents=True, exist_ok=True)
    (WORK / "extract").mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    print("==> 1/5 下载 Debian 官方软件包")
    deb_paths = {}
    for key, url in DEBS.items():
        deb_paths[key] = WORK / "debs" / url.rsplit("/", 1)[-1]
        download(url, deb_paths[key])

    print("==> 2/5 解包")
    for key in DEBS:
        extract_deb(deb_paths[key], WORK / "extract" / key)

    vmlinuz = pathlib.Path(find_one(WORK / "extract" / "kernel", "vmlinuz-*"))
    isolinux_bin = pathlib.Path(find_one(WORK / "extract" / "isolinux", "isolinux.bin"))
    busybox = pathlib.Path(find_one(WORK / "extract" / "busybox", "busybox"))
    c32_files = sorted(pathlib.Path(WORK / "extract" / "syslinux").rglob("*.c32"))

    print("==> 3/5 组装 busybox 根文件系统")
    rootfs = WORK / "rootfs"
    shutil.rmtree(rootfs, ignore_errors=True)
    (rootfs / "bin").mkdir(parents=True)
    (rootfs / "etc").mkdir()
    (rootfs / "proc").mkdir()
    (rootfs / "sys").mkdir()
    (rootfs / "dev").mkdir()
    (rootfs / "usr/share/doc/yuting-licenses").mkdir(parents=True)
    shutil.copy2(busybox, rootfs / "bin" / "busybox")
    os.chmod(rootfs / "bin" / "busybox", 0o755)
    # 关键：/init 的 shebang 是 #!/bin/sh，必须在打包前就存在这些软链接，
    # 否则内核执行 /init 时会直接报 "No such file or directory"。
    for applet in ("sh", "mount", "mkdir", "echo", "cat", "ls", "sleep",
                   "umount", "hostname", "uname", "dmesg", "reboot", "poweroff",
                   "vi", "tar", "gzip", "wget", "ip", "ifconfig", "ping", "printf"):
        link = rootfs / "bin" / applet
        if not link.exists():
            os.symlink("busybox", link)
    (rootfs / "init").write_text(INIT_SCRIPT, encoding="utf-8")
    os.chmod(rootfs / "init", 0o755)
    (rootfs / "etc/passwd").write_text("root:x:0:0:root:/root:/bin/sh\n", encoding="utf-8")
    (rootfs / "etc/group").write_text("root:x:0:\n", encoding="utf-8")
    (rootfs / "etc/yuting-release").write_text(
        'NAME="Yuting OS"\nVERSION="1.0.2"\nID=yuting\n', encoding="utf-8")
    for src in (ROOT / "release" / "NOTICE.txt", ROOT / "licenses" / "THIRD_PARTY.md"):
        shutil.copy2(src, rootfs / "usr/share/doc/yuting-licenses" / src.name)

    print("==> 4/5 生成 cpio initramfs")
    initrd = WORK / "initrd.gz"
    raw_size = cpio_newc(rootfs, initrd)
    print("  cpio 原始 %d 字节，gzip 后 %d 字节" % (raw_size, initrd.stat().st_size))

    print("==> 5/5 生成 ISO")
    iso_path = OUT / "yuting-1.0.2-minimal-amd64.iso"
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=4, joliet=True, rock_ridge="1.09",
            vol_ident="YUTING_LIVE", sys_ident="LINUX",
            pub_ident_str="Yuting OS", preparer_ident_str="Yuting OS",
            app_ident_str="Yuting OS 1.0.2")

    iso.add_directory("/ISOLINUX", rr_name="isolinux", joliet_path="/isolinux")
    iso.add_file(str(isolinux_bin), "/ISOLINUX/ISOLINUX.BIN",
                 rr_name="isolinux.bin", joliet_path="/isolinux/isolinux.bin")
    for c32 in c32_files:
        name = c32.name
        iso.add_file(str(c32), "/ISOLINUX/" + name.upper(),
                     rr_name=name, joliet_path="/isolinux/" + name)

    cfg = WORK / "isolinux.cfg"
    cfg.write_text(ISOLINUX_CFG, encoding="utf-8")
    iso.add_file(str(cfg), "/ISOLINUX/ISOLINUX.CFG",
                 rr_name="isolinux.cfg", joliet_path="/isolinux/isolinux.cfg")
    iso.add_file(str(vmlinuz), "/VMLINUZ", rr_name="vmlinuz", joliet_path="/vmlinuz")
    iso.add_file(str(initrd), "/INITRD.GZ", rr_name="initrd.gz", joliet_path="/initrd.gz")

    iso.add_directory("/YUTING", rr_name="yuting", joliet_path="/yuting")
    for src in (ROOT / "release" / "NOTICE.txt", ROOT / "release" / "SOURCES-OFFER.md",
                ROOT / "licenses" / "THIRD_PARTY.md"):
        iso.add_file(str(src), "/YUTING/" + src.name.upper().replace(".", "_"),
                     rr_name=src.name, joliet_path="/yuting/" + src.name)

    iso.add_eltorito("/ISOLINUX/ISOLINUX.BIN",
                     bootcatfile="/ISOLINUX/BOOT.CAT",
                     rr_bootcatname="boot.cat",
                     joliet_bootcatfile="/isolinux/boot.cat",
                     boot_info_table=True,
                     media_name="noemul")
    iso.write(str(iso_path))
    iso.close()

    digest = hashlib.sha256(iso_path.read_bytes()).hexdigest()
    (OUT / "yuting-1.0.2-minimal-amd64.iso.sha256").write_text(
        digest + "  yuting-1.0.2-minimal-amd64.iso\n", encoding="utf-8")
    print("完成: %s (%d 字节)" % (iso_path, iso_path.stat().st_size))
    print("SHA256: " + digest)
    return iso_path


if __name__ == "__main__":
    build()
