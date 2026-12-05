# -*- coding: utf-8 -*-
# Fast deep verification of v3 ISO: stream key files via unsquashfs -cat.
# ASCII invocation. Run with sudo (for mount).
import sys, subprocess, os, tempfile, io

ISO = sys.argv[1]
if not os.path.isfile(ISO):
    print("ISO_NOT_FOUND"); sys.exit(2)

# Use TMPDIR if set (e.g. a disk-backed dir); avoids tmpfs space limits.
MNT = tempfile.mkdtemp(prefix="v3m-", dir=os.environ.get("TMPDIR") or None)
subprocess.run("mount -o loop,ro '%s' '%s'" % (ISO, MNT), shell=True)
SQ = os.path.join(MNT, "live", "filesystem.squashfs")

def cat(path):
    r = subprocess.run(["unsquashfs", "-cat", SQ, path],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return r.stdout.decode("utf-8", "replace")

results = []
def chk(name, ok, detail=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (" | " + detail if detail else ""))

# ISO root
roots = os.listdir(MNT)
chk("ISO root SOURCES-OFFER.md", "SOURCES-OFFER.md" in roots)
chk("ISO root README.md", "README.md" in roots)
chk("ISO root SECURITY.md", "SECURITY.md" in roots)
so = io.open(os.path.join(MNT, "SOURCES-OFFER.md"), encoding="utf-8", errors="replace").read()
chk("offer 3-year", "\u81f3\u5c11\u4e09\u5e74" in so)
chk("offer no placeholder", "\u8bf7\u586b\u5199" not in so)
chk("offer both repos", "github.com" in so and "gitee.com" in so)
# checksum readme
rd = io.open(os.path.join(MNT, "sha256sum.README"), encoding="utf-8", errors="replace").read()
has_sha_txt = os.path.isfile(os.path.join(MNT, "sha256sum.txt"))
misleading = "sha256sum.txt" in rd and "contains" in rd
chk("checksum README not misleading", (not misleading) or has_sha_txt)

# firstboot (find path via -ll)
ll = subprocess.run(["unsquashfs", "-ll", SQ], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
fbpath = ""
for line in ll.splitlines():
    if "firstboot.py" in line:
        parts = line.split()
        if parts and parts[-1].startswith("squashfs-root/"):
            fbpath = parts[-1].replace("squashfs-root/", "", 1)
            break
if fbpath:
    fb = cat(fbpath)
    chk("firstboot SPDX MIT-only", "# SPDX-License-Identifier: MIT" in fb)
    chk("firstboot no GPL", "GPL" not in fb)
    chk("firstboot new product", "\u5c7f\u6c40 OS" in fb)
else:
    chk("firstboot found", False)

# disclaimer
dis = cat("usr/share/doc/yuting-licenses/02-disclaimer.html")
chk("disclaimer 506 exception", "\u91cd\u5927\u8fc7\u5931" in dis)
chk("disclaimer install warning", "\u5b89\u88c5\u524d\u91cd\u8981\u8b66\u544a" in dis)

# agreements 01/03 exist
chk("agreement 01", len(cat("usr/share/doc/yuting-licenses/01-use.html")) > 50)
chk("agreement 03", len(cat("usr/share/doc/yuting-licenses/03-privacy.html")) > 50)

# update hint in welcome qml (find via -ll)
qmlpath = ""
for line in ll.splitlines():
    if "show.qml" in line:
        parts = line.split()
        if parts and parts[-1].startswith("squashfs-root/"):
            qmlpath = parts[-1].replace("squashfs-root/", "", 1)
            break
if qmlpath:
    qml = cat(qmlpath)
    chk("update hint in ISO", "apt update" in qml or "full-upgrade" in qml, qmlpath)
else:
    chk("welcome qml found", False)

# os-release no old brand
osr = cat("usr/lib/os-release") + cat("etc/os-release")
chk("os-release no old brand", "\u5c7f\u6c40 Linux" not in osr)

# no commercial/dual-license in key files
fb_txt = cat(fbpath) if fbpath else ""
chk("no dual-license text", "MIT OR GPL-3.0" not in fb_txt and "\u5546\u4e1a\u7248" not in fb_txt)

subprocess.run("umount '%s'" % MNT, shell=True)
n = sum(results); total = len(results)
print("== SUMMARY: PASS=%d FAIL=%d ==" % (n, total - n))
sys.exit(0 if n == total else 1)
