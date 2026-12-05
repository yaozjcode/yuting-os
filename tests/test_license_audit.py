#!/usr/bin/env python3
"""反向验证测试：确认许可证审计器不是"全 PASS 的假逻辑"。

运行：python3 tests/test_license_audit.py
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, os.pardir, "tools", "license_audit.py")

spec = importlib.util.spec_from_file_location("license_audit", TOOL)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def main():
    print("== 反向验证 1：审计器内置 --self-test ==")
    rc = module.self_test()
    if rc != 0:
        print("FAIL：内置反向验证未通过")
        return 1

    print()
    print("== 反向验证 2：本工程真实扫描 ==")
    root = os.path.abspath(os.path.join(HERE, os.pardir))
    report = module.audit_path(root)
    reds = [x["item"] for x in report["findings"] if x["level"] == "RED"]
    s = report["summary"]
    print("RED=%d AMBER=%d UNKNOWN=%d manifests=%d" % (
        s["RED"], s["AMBER"], s["UNKNOWN"], report["manifest_count"]))
    if report["manifest_count"] == 0:
        print("FAIL：没扫到任何依赖清单，'全部合规'是假象")
        return 1
    if reds:
        print("FAIL：本工程存在 RED 风险项：%s" % reds)
        return 1
    if s["AMBER"] == 0:
        print("FAIL：基础包里必然有 GPL/LGPL，AMBER=0 说明扫描没生效")
        return 1
    print("PASS：清单扫到、GPL 类被正确标为 AMBER、无 RED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
