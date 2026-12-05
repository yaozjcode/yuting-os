#!/usr/bin/env python3
"""生成 SPDX 风格 SBOM（纯标准库）。

用法：python3 tools/sbom.py . --output release/artifacts/sbom.json
"""

import argparse
import datetime
import json
import os
import re
import sys

SPDX_NOASSERTION = "NOASSERTION"


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def spdx_for_source(path):
    text = read_text(path)
    match = re.search(r"SPDX-License-Identifier:\s*([^\r\n]+)", text)
    if match:
        return match.group(1).strip()
    if "PROPRIETARY" in text.upper():
        return "LicenseRef-Proprietary"
    return SPDX_NOASSERTION


def build_sbom(root):
    root = os.path.abspath(root)
    packages = []

    license_map = {}
    map_path = os.path.join(root, "licenses", "PACKAGE_LICENSES.json")
    if os.path.isfile(map_path):
        try:
            license_map = json.loads(read_text(map_path))
        except json.JSONDecodeError:
            pass

    packages_dir = os.path.join(root, "config", "packages")
    seen = set()
    if os.path.isdir(packages_dir):
        for name in sorted(os.listdir(packages_dir)):
            if not name.endswith(".list.chroot"):
                continue
            for line in read_text(os.path.join(packages_dir, name)).splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                pkg = line.split()[0]
                if pkg in seen:
                    continue
                seen.add(pkg)
                lic = license_map.get(pkg, SPDX_NOASSERTION)
                if lic == "UNKNOWN":
                    lic = SPDX_NOASSERTION
                packages.append({
                    "name": pkg,
                    "versionInfo": SPDX_NOASSERTION,
                    "supplier": "Organization: Debian",
                    "downloadLocation": "http://deb.debian.org/debian/",
                    "licenseDeclared": lic,
                    "licenseConcluded": lic,
                    "filesAnalyzed": False,
                    "comment": "Debian bookworm main",
                })

    for rel_root, supplier, default_license in (
        ("src/open", "Organization: Yuting OS", "MIT"),
    ):
        base = os.path.join(root, rel_root)
        if not os.path.isdir(base):
            continue
        for current, dirs, files in os.walk(base):
            for name in sorted(files):
                path = os.path.join(current, name)
                lic = spdx_for_source(path)
                if lic == SPDX_NOASSERTION:
                    lic = default_license
                packages.append({
                    "name": os.path.relpath(path, root).replace("\\", "/"),
                    "versionInfo": "1.0.0",
                    "supplier": supplier,
                    "downloadLocation": "NOASSERTION",
                    "licenseDeclared": lic,
                    "licenseConcluded": lic,
                    "filesAnalyzed": True,
                })

    return {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": "Yuting OS 1.0.0",
        "creationInfo": {
            "created": datetime.datetime.now().isoformat(timespec="seconds") + "Z",
            "creators": ["Tool: yuting-sbom-1.0", "Organization: Yuting OS"],
        },
        "documentNamespace": "https://example.invalid/yuting/spdx/1.0.0",
        "packages": packages,
        "comment": "UNKNOWN 映射为 NOASSERTION，表示尚未人工核实，不默认安全。",
    }


def main():
    parser = argparse.ArgumentParser(description="生成 SPDX 风格 SBOM")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    sbom = build_sbom(args.root)
    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(sbom, handle, ensure_ascii=False, indent=2)
    print("SBOM 已生成: %s（%d 个组件）" % (output, len(sbom["packages"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
