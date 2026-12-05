#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""屿汀 OS 首次启动初始化：设置主机名、创建普通用户。

本文件采用 MIT 许可证发布（见项目根目录 LICENSE），版权归作者。
仅使用 Python 标准库，不引入任何第三方依赖。
"""

import os
import subprocess
import sys

MARKER = "/var/lib/yuting/firstboot.done"
HOSTNAME_FILE = "/etc/yuting/hostname"
USERNAME = "yuting"


def log(message):
    print("[yuting-firstboot] " + message, flush=True)


def run(cmd):
    subprocess.run(cmd, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def set_hostname():
    if not os.path.isfile(HOSTNAME_FILE):
        return
    with open(HOSTNAME_FILE, "r", encoding="utf-8") as handle:
        name = handle.read().strip()
    if not name:
        return
    run(["hostnamectl", "set-hostname", name])
    log("hostname set to " + name)


def ensure_user():
    result = subprocess.run(
        ["id", USERNAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    if result.returncode == 0:
        log("user already exists: " + USERNAME)
        return
    run(["useradd", "-m", "-s", "/bin/bash", USERNAME])
    run(["usermod", "-aG", "sudo", USERNAME])
    log("user created: " + USERNAME)


def main():
    if os.path.exists(MARKER):
        log("already done, skip")
        return 0
    os.makedirs(os.path.dirname(MARKER), exist_ok=True)
    set_hostname()
    ensure_user()
    with open(MARKER, "w", encoding="utf-8") as handle:
        handle.write("done\n")
    log("first boot initialization completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
