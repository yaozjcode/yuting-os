# 屿汀操作系统架构设计（纯开源单版本）

## 1. 定位

本项目是**纯开源**的 Debian 衍生发行版，个人开发者维护，供内部使用与 GitHub/Gitee 开源发布。
**只有一个版本**（`open`），不含任何闭源/专有业务层。

## 2. 分层模型

```
┌─────────────────────────────────────────────┐
│ 第 4 层  自研应用层                          │
│          src/open/ → MIT    │
│          源码全公开，随仓库发布              │
├─────────────────────────────────────────────┤
│ 第 3 层  桌面与品牌层                        │
│          Cinnamon + Arc/Papirus + 自绘壁纸   │
│          Calamares 中文安装器 + 屿汀引导图   │
│          全部 DFSG 自由素材                  │
├─────────────────────────────────────────────┤
│ 第 2 层  Debian main 基础用户态              │
│          systemd(GPL/LGPL)、coreutils(GPL)、 │
│          curl(MIT)、OpenSSL(Apache-2.0)、    │
│          字体(带字体例外) 等                  │
│          规则：保留版权声明，随镜像附 copyright 汇总 │
├─────────────────────────────────────────────┤
│ 第 1 层  Linux 内核（Debian 官方二进制包，不修改）│
│          GPL-2.0 → 提供源码获取声明（written offer）│
└─────────────────────────────────────────────┘
                       ↓
              x86_64 可启动 ISO（iso-hybrid）
```

## 3. 许可证分层

| 层 | 来源 | 许可证 | 发布义务 |
|---|---|---|---|
| Linux 内核 | Debian 官方二进制包 | GPLv2 | 未修改，提供源码获取途径（`release/SOURCES-OFFER.md`） |
| 系统软件包 | Debian main | 各自许可证（GPL/LGPL/OFL/Apache/Bitstream 等） | 随镜像附 `NOTICE.txt` 与 SBOM |
| 自研代码 | `src/open/` | MIT | 源码全公开 |
| 品牌素材 | `tools/make_brand_assets.py` 原创 | 自绘 | 随仓库发布 |

## 4. 为什么不改内核

改内核会立刻触发 GPLv2 的源码公开义务，且要把补丁整理成可编译形式发布。
本工程选择：

- 直接使用 Debian 官方 `linux-image-amd64` 二进制包；
- 如需驱动或参数调整，优先用 **内核命令行参数 / 独立模块 / 用户态程序** 实现；
- 万一必须打补丁：补丁文件放到 `src/kernel-patches/`，随仓库公开，绝不藏私。

## 5. 品牌与商标

版权（Copyright）和商标（Trademark）是两码事。许可证清理只解决版权；"屿汀 / Yuting" 这个名字是个人开发者的项目标识，**未注册商标**，不主张专用权。镜像里不要使用 Debian 的旋涡 logo、Ubuntu 的圆圈 logo 或任何"Powered by Debian"式官方背书表述。详见 README 的「商标声明」章节。

## 6. 为什么用 Debian 而不是 Ubuntu

Ubuntu 基础镜像混有 Canonical 商标、部分非自由固件和专属源，授权边界更复杂。Debian `main` 的 DFSG 政策更干净：所有组件都可再分发、许可证可查，最适合开源发布。

## 7. 构建流程

```
宿主机 (build/build.sh)
   └─ Docker 容器 (build/Dockerfile)
        └─ build/build-iso.sh
             ├─ 组装 config（包清单 / hooks / bootloaders / 品牌素材）
             ├─ lb config：--debian-installer none（不打入 Debian 文本安装器）
             ├─ lb build
             │    ├─ bootstrap：debootstrap 拉基础系统
             │    ├─ chroot：装包、注入 hooks（品牌/字体/双击体验/Win10 布局）
             │    └─ binary：压 squashfs、GRUB+Syslinux 双引导、生成 ISO
             └─ 收集 ISO + SHA256 + SBOM + 合规报告 → release/artifacts/
```

## 8. 关键设计决策

1. **引导层**：BIOS 走 Syslinux、UEFI 走 GRUB，两条菜单都覆盖成全中文屿汀品牌，彻底移除 Debian 安装器入口（`--debian-installer none`）。
2. **安装器**：Calamares（Debian main，GPL/LGPL），品牌配置注入 `/etc/calamares/branding/yuting`。
3. **软件源**：默认清华 TUNA，`yuting-mirror` 工具可切换 6 个国内源。
4. **字体**：系统字体全部 Debian main DFSG 自由字体；品牌素材用随仓库附带的 Noto Sans SC（OFL-1.1）。
5. **文件双击**：`.deb` → gdebi 图形安装；`.sh` → zenity 三选一菜单（编辑/终端/管理员终端）。
