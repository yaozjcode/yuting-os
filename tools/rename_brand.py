#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""品牌改名：屿汀 / Yuting / YUTING / yuting  ->  屿汀 / Yuting / YUTING / yuting

- 只改文本文件（按扩展名白名单 + 非二进制探测）
- 之后重命名路径中包含 yuting 的文件/目录
- 幂等：可重复执行
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIP_DIRS = {".git", ".build", "node_modules", "__pycache__", ".edge-tmp", ".cache"}
SKIP_EXT = {
    ".iso", ".zip", ".gz", ".tar", ".xz", ".deb", ".squashfs", ".png", ".jpg",
    ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".ppm", ".b64", ".woff", ".woff2",
    ".ttf", ".otf", ".pyc", ".img", ".fd", ".mp4",
}

MAP = [
    ("屿汀", "屿汀"),
    ("YUTING", "YUTING"),
    ("Yuting", "Yuting"),
    ("yuting", "yuting"),
]

changed_files = 0
changed_hits = 0


def is_probably_text(path, size):
    if size > 4 * 1024 * 1024:
        return False
    try:
        with open(path, "rb") as f:
            chunk = f.read(4096)
    except OSError:
        return False
    if b"\x00" in chunk:
        return False
    return True


for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for name in filenames:
        ext = os.path.splitext(name)[1].lower()
        if ext in SKIP_EXT:
            continue
        path = os.path.join(dirpath, name)
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        if not is_probably_text(path, size):
            continue
        try:
            with open(path, "r", encoding="utf-8", newline="") as f:
                src = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        out = src
        hits = 0
        for old, new in MAP:
            n = out.count(old)
            if n:
                hits += n
                out = out.replace(old, new)
        if out != src:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(out)
            changed_files += 1
            changed_hits += hits
            print(f"  改内容 {os.path.relpath(path, ROOT)} ({hits})")

# 重命名文件/目录（自底向上，先文件后目录）
renamed = 0
for dirpath, dirnames, filenames in os.walk(ROOT, topdown=False):
    if any(part in SKIP_DIRS for part in os.path.relpath(dirpath, ROOT).split(os.sep)):
        continue
    for name in filenames + dirnames:
        if "yuting" not in name.lower():
            continue
        old = os.path.join(dirpath, name)
        newname = name.replace("yuting", "yuting").replace("Yuting", "Yuting").replace("YUTING", "YUTING")
        new = os.path.join(dirpath, newname)
        if old == new or os.path.exists(new):
            continue
        os.rename(old, new)
        renamed += 1
        print(f"  重命名 {os.path.relpath(old, ROOT)} -> {newname}")

print(f"\n结果：改内容 {changed_files} 个文件 / {changed_hits} 处；重命名 {renamed} 项")
