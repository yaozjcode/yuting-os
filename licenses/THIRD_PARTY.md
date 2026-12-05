# 屿汀操作系统第三方组件与许可证声明

> 本文件随镜像发布，位于 `/usr/share/doc/yuting-licenses/THIRD_PARTY.md`。
> 精确逐包声明见同目录 `copyright-bundle.txt`（构建时从各包 `/usr/share/doc/<pkg>/copyright` 汇总）。

## 1. 组件清单

| 组件 | 来源 | 许可证 | 开源发布 | 义务 |
|---|---|---|---|---|
| Linux 内核 | Debian main `linux-image-amd64` | GPL-2.0-only | ✅ | 未修改；随镜像附源码获取声明 |
| glibc | Debian main | LGPL-2.1-or-later | ✅ | 动态链接；允许用户替换库 |
| systemd | Debian main | GPL-2.0+ / LGPL-2.1+ | ✅ | 保留声明；独立程序分发 |
| coreutils / bash / grep / sed | Debian main | GPL-3.0+ | ✅ | 保留版权声明与源码获取声明 |
| OpenSSL 3.x | Debian main | Apache-2.0 | ✅ | 保留 NOTICE 与声明 |
| curl | Debian main | curl license（MIT-like） | ✅ | 保留版权声明 |
| Python 3 | Debian main | PSF-2.0 | ✅ | 保留声明 |
| openssh-server | Debian main | BSD-3-Clause / MIT | ✅ | 保留声明 |
| gdebi / zenity / gedit / gnome-terminal | Debian main | GPL（各自版本） | ✅ | 保留声明（文件双击体验所用工具） |
| fonts-dejavu-core / Noto Sans SC 等 | Debian main / 随仓库附带 | OFL / Bitstream Vera + 字体例外 | ✅ | 随字体附许可证；逐包见 `FONT-LICENSES.md` |
| 自研 `src/open/` | 本工程 | MIT | ✅ | 保留 SPDX 头 |

> 本项目为纯开源版本，不含任何闭源/专有业务组件。

## 2. 禁止纳入的许可证（红线）

AGPL-3.0（例外：`fonts-urw-base35` 带 Font exception，可嵌入分发）、SSPL-1.0、BUSL-1.1、Elastic License、CC-BY-NC*、`UNLICENSED`、来源不明代码、商业字体（微软雅黑 / 方正 / 汉仪 / 苹方 / SimSun 等）。

## 3. 商标

"屿汀 / Yuting" 为个人开发者的未注册项目标识，与 Debian / Canonical 无关联，不主张商标专用权。镜像中不使用其官方 logo 或背书表述。详见 README「商标声明」。

## 4. 免责声明

> 本声明为开发辅助参考，不构成法律意见。正式发布前建议咨询专业律师。
