#!/usr/bin/env python3
"""清除上架源码中的旧产品名「屿汀 Linux / Yuting Linux」。

只处理会被 git 上传的活跃文件；历史沿革、归档层、备份文件一律跳过。
用法：python3 tools/clean-legacy-brand.py [--apply]
默认 dry-run，仅打印将改动的行；加 --apply 才落盘。
"""
import os
import sys
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

# 全文跳过的路径（历史沿革 / 方案A备用成稿 / 本轮整改报告 / 归档 / 备份）
SKIP_PARTS = (
    os.path.join("docs", "TRADEMARK-NOTICE-LMI.md"),
    os.path.join("docs", "PREPUBLISH-COMPLIANCE-REPORT.md"),
    os.path.join("release", "brand-assets", "preview"),
    "_archive",
    ".build",
    ".git",
)

TEXT_EXTS = (".sh", ".chroot", ".cfg", ".in", ".conf", ".list", ".py", ".md",
             ".txt", ".html", ".json", ".yaml", ".yml", ".desc", ".service", "")

# 本脚本自身含规则字符串，必须跳过以免自毁
SELF = os.path.basename(os.path.abspath(__file__))

# 协议名必须与 ISO 内 license.conf 保持一致（ISO 用的是"屿汀操作系统使用协议"）
RULES = [
    (re.compile(r"屿汀 Linux 使用协议"), "屿汀操作系统使用协议"),
    (re.compile(r"屿汀 Linux"), "屿汀 OS"),
    (re.compile(r"Yuting Linux Commercial"), "Yuting OS"),
    (re.compile(r"Yuting Linux"), "Yuting OS"),
]


def should_skip(rel):
    low = rel.replace("\\", "/")
    for part in SKIP_PARTS:
        p = part.replace("\\", "/").rstrip("/")
        if low == p or low.startswith(p + "/") or ("/" + p + "/") in ("/" + low + "/"):
            return True
    base = os.path.basename(rel)
    if base == SELF or ".bak" in base or base.endswith("~"):
        return True
    return False


def main():
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".build", "_archive", "__pycache__")]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, ROOT)
            if should_skip(rel):
                continue
            ext = os.path.splitext(fn)[1]
            if ext not in TEXT_EXTS and ext != "":
                continue
            try:
                with open(full, "r", encoding="utf-8") as f:
                    text = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            changed = text
            for pat, repl in RULES:
                changed = pat.sub(repl, changed)
            if changed != text:
                n = sum(len(pat.findall(text)) for pat, _ in RULES)
                hits.append((rel, n, changed))
    for rel, n, _ in hits:
        print(f"{n:>3} 处  {rel}")
    print(f"--- 共 {len(hits)} 个文件 / {sum(h[1] for h in hits)} 处")
    if APPLY:
        for rel, _, changed in hits:
            with open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="") as f:
                f.write(changed)
        print("已落盘（--apply）")
    else:
        print("dry-run，未落盘。加 --apply 写入。")


if __name__ == "__main__":
    main()
