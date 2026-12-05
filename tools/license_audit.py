#!/usr/bin/env python3
"""屿汀 OS 许可证审计器（纯标准库，只读）。

用法：
    python3 tools/license_audit.py . --json > report.json
    python3 tools/license_audit.py --self-test

退出码：0 = 无 RED 风险；1 = 发现 RED 风险。
反向验证：--self-test 会构造已知坏样本，确认它们真的被判 RED。
"""

import argparse
import datetime
import json
import os
import re
import sys
import tempfile

RED_LICENSE_KEYS = ("AGPL", "SSPL", "BUSL", "ELASTIC", "CC-BY-NC", "UNLICENSED")
AMBER_LICENSE_KEYS = ("GPL", "MPL", "EPL", "CDDL")
GREEN_LICENSE_KEYS = (
    "MIT", "APACHE", "BSD", "ISC", "0BSD", "CC0", "PSF", "CURL",
    "BITSTREAM", "OFL", "UFL", "UNLICENSE", "PUBLIC DOMAIN",
)
COMMERCIAL_FONT_PATTERNS = (
    "微软雅黑", "msyh", "方正", "founder", "汉仪", "苹方", "pingfang",
    "simsun", "simhei", "宋体", "黑体",
)
CDN_PATTERNS = ("jsdelivr", "unpkg", "cdnjs", "cdn.jsdelivr")
SOURCE_EXTS = (
    ".py", ".js", ".ts", ".jsx", ".tsx", ".sh", ".c", ".h", ".cpp",
    ".java", ".go", ".rs", ".css", ".html", ".htm", ".vue",
)
SKIP_DIRS = {"docs", "tools", "tests", ".build", "release", ".git"}


def classify(license_text):
    """把许可证字符串分为 RED / AMBER / GREEN / UNKNOWN。"""
    if not license_text:
        return "UNKNOWN"
    text = str(license_text).upper()
    if any(key in text for key in RED_LICENSE_KEYS):
        return "RED"
    # 双许可只要含宽松选项（如 MIT OR GPL-3.0），即可按宽松那条走
    if " OR " in text and any(key in text for key in GREEN_LICENSE_KEYS):
        return "GREEN"
    if "GPL" in text or any(key in text for key in AMBER_LICENSE_KEYS):
        return "AMBER"
    if any(key in text for key in GREEN_LICENSE_KEYS):
        return "GREEN"
    return "UNKNOWN"


def action_for(level, category):
    actions = {
        ("RED", "package"): "替换为 MIT/Apache/BSD 组件，禁止使用红线许可证",
        ("RED", "source"): "删除该许可证代码，换用自研或宽松许可实现",
        ("RED", "font"): "删除该字体文件，改用 fonts-dejavu-core 或 OFL 字体；禁止商业字体",
        ("AMBER", "package"): "保留版权声明；随镜像提供源码或书面获取声明；不要把其源码复制进自研代码",
        ("AMBER", "source"): "确认链接方式；静态链接 GPL 库会触发整体开源，禁止",
        ("UNKNOWN", "package"): "人工查官方仓库 LICENSE，未确认前禁止发布（不默认安全）",
        ("UNKNOWN", "source"): "补充 SPDX-License-Identifier 头并人工确认来源",
        ("WARN", "cdn"): "CDN 外链不等于免许可证，需确认该库许可证并随产品保留声明",
    }
    return actions.get((level, category), "人工复核")


def walk_files(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            yield os.path.join(base, name)


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def audit_path(root):
    """审计给定目录，返回报告字典。"""
    root = os.path.abspath(root)
    findings = []
    counts = {"RED": 0, "AMBER": 0, "GREEN": 0, "UNKNOWN": 0, "WARN": 0}
    manifest_count = 0
    source_count = 0

    def add(level, category, item, detail):
        counts[level] += 1
        findings.append({
            "level": level,
            "category": category,
            "item": item,
            "detail": detail,
            "action": action_for(level, category),
        })

    # 1. 包清单 + 许可证映射表
    license_map = {}
    map_path = os.path.join(root, "licenses", "PACKAGE_LICENSES.json")
    if os.path.isfile(map_path):
        try:
            license_map = json.loads(read_text(map_path))
        except json.JSONDecodeError:
            add("UNKNOWN", "package", map_path, "许可证映射表不是合法 JSON")

    packages_dir = os.path.join(root, "config", "packages")
    if os.path.isdir(packages_dir):
        for name in sorted(os.listdir(packages_dir)):
            if not name.endswith(".list.chroot"):
                continue
            manifest_count += 1
            path = os.path.join(packages_dir, name)
            for line in read_text(path).splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                pkg = line.split()[0]
                lic = license_map.get(pkg, "UNKNOWN")
                level = classify(lic)
                if level == "GREEN":
                    counts["GREEN"] += 1
                else:
                    add(level, "package", pkg, "%s → %s（%s）" % (name, lic, level))

    # 2. 源码 SPDX 头 / 商业字体 / CDN 外链
    for path in walk_files(root):
        if not path.lower().endswith(SOURCE_EXTS):
            continue
        source_count += 1
        text = read_text(path)
        rel = os.path.relpath(path, root).replace("\\", "/")

        match = re.search(r"SPDX-License-Identifier:\s*([^\r\n]+)", text)
        if match:
            level = classify(match.group(1).strip())
            if level == "GREEN":
                counts["GREEN"] += 1
            else:
                add(level, "source", rel, "SPDX: %s" % match.group(1).strip())
        elif rel.startswith("src/"):
            add("UNKNOWN", "source", rel, "源码缺少 SPDX-License-Identifier")

        lowered = text.lower()
        for font in COMMERCIAL_FONT_PATTERNS:
            if font.lower() in lowered:
                add("RED", "font", rel, "疑似商业字体引用: %s" % font)
                break
        for cdn in CDN_PATTERNS:
            if cdn in lowered:
                add("WARN", "cdn", rel, "外链 CDN: %s" % cdn)
                break

    # 3. 唯一开源版本的包清单不得混入闭源组件
    open_conf = os.path.join(root, "config", "editions", "open.conf")
    open_list = os.path.join(root, "config", "packages", "open.list.chroot")
    if os.path.isfile(open_conf) and os.path.isfile(open_list):
        text = read_text(open_list).lower()
        if "yuting-agent" in text or "commercial" in text:
            add("RED", "package", "open.list.chroot", "包清单混入了闭源层组件")

    verdict = {
        "open_source": "❌" if counts["RED"] else ("⚠️" if counts["UNKNOWN"] else "✅"),
        "assumption": "分发方式=公开仓库发布镜像；基础系统不修改内核；纯开源，无闭源层",
    }

    return {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "root": root,
        "summary": counts,
        "manifest_count": manifest_count,
        "source_file_count": source_count,
        "verdict": verdict,
        "findings": findings,
        "disclaimer": "本审计为开发辅助参考，不构成法律意见。",
    }


def self_test():
    """反向验证：已知坏样本必须被判 RED，已知好样本不得误报。"""
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "config", "packages"))
        os.makedirs(os.path.join(td, "licenses"))
        os.makedirs(os.path.join(td, "src"))
        with open(os.path.join(td, "config", "packages", "bad.list.chroot"), "w", encoding="utf-8") as f:
            f.write("agpl-tool\nmit-tool\n")
        with open(os.path.join(td, "licenses", "PACKAGE_LICENSES.json"), "w", encoding="utf-8") as f:
            json.dump({"agpl-tool": "AGPL-3.0-only", "mit-tool": "MIT"}, f)
        with open(os.path.join(td, "src", "bad.py"), "w", encoding="utf-8") as f:
            f.write("# SPDX-License-Identifier: AGPL-3.0-only\n")
        with open(os.path.join(td, "src", "bad.css"), "w", encoding="utf-8") as f:
            f.write("body { font-family: '微软雅黑'; }\n")
        with open(os.path.join(td, "src", "good.py"), "w", encoding="utf-8") as f:
            f.write("# SPDX-License-Identifier: MIT\n")

        report = audit_path(td)
        reds = [x["item"] for x in report["findings"] if x["level"] == "RED"]
        required = {"agpl-tool", "src/bad.py", "src/bad.css"}
        missing = required - set(reds)
        good_false_positive = "src/good.py" in reds
        ok = not missing and not good_false_positive

        print("反向验证：已知坏样本 = agpl-tool / bad.py / bad.css")
        print("检出 RED = %s" % sorted(set(reds)))
        if missing:
            print("FAIL：未检出 %s（审计逻辑是假的）" % sorted(missing))
        if good_false_positive:
            print("FAIL：MIT 样本被误判为 RED")
        if ok:
            print("PASS：三个已知坏样本全部命中，MIT 样本未误报")
        return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description="屿汀 OS 许可证审计")
    parser.add_argument("root", nargs="?", default=".", help="要审计的项目根目录")
    parser.add_argument("--json", action="store_true", help="只输出 JSON")
    parser.add_argument("--self-test", action="store_true", help="运行反向验证")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    report = audit_path(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        s = report["summary"]
        print("许可证审计：RED=%d AMBER=%d GREEN=%d UNKNOWN=%d WARN=%d" % (
            s["RED"], s["AMBER"], s["GREEN"], s["UNKNOWN"], s["WARN"]))
        print("开源判定: %s | 说明: %s" % (
            report["verdict"]["open_source"], report["verdict"]["assumption"]))
        for item in report["findings"]:
            if item["level"] in ("RED", "UNKNOWN"):
                print("[%s] %s: %s → %s" % (
                    item["level"], item["item"], item["detail"], item["action"]))
        print("免责声明：" + report["disclaimer"])
    return 1 if report["summary"]["RED"] else 0


if __name__ == "__main__":
    sys.exit(main())
