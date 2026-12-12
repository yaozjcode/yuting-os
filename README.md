# 屿汀操作系统（Yuting OS）1.0.3

一个面向 x86 PC / 服务器的 Debian 衍生发行版，**纯开源、个人开发者维护**。

> **1.0.3 更新说明（2026-12-11）**：修复安装器引导阶段 `bootloader-config` 退出码 127 导致安装失败的问题（目标系统 DNS 无效→grub 装不上）。三重修复：① 目标系统 resolv.conf 改公共 DNS；② 预装 grub 引导命令（grub-install/grub-mkconfig/efibootmgr，BIOS+UEFI 均支持）；③ 从 Calamares 序列移除 Debian 特有的 bootloader-config/grubcfg 模块，改用标准 bootloader 模块。桌面主题改为 Menta（立体带边框）+ Papirus 图标 + Bibata 光标，观感更接近 Windows。v1.0.0/v1.0.1/v1.0.2 的 Release 与 tag 保留不动。


源码发布在 GitHub / Gitee，任何人都可自由使用、修改、再分发。

> **发布定位**：本项目只发布**开源版**一个形态，供内部使用与开源社区使用。
> 内核为 Debian 官方未修改的 GPLv2 二进制包；分发镜像时提供源码获取途径（`release/SOURCES-OFFER.md`）。
> 自研代码统一采用 MIT 许可证（SPDX-License-Identifier: MIT），见仓库根目录 LICENSE；分发镜像时按 release/SOURCES-OFFER.md 提供对应源码。

## 目录结构

```
build/              构建入口（Docker 包装 + live-build 脚本）
config/             发行版配置：版本、软件包清单、chroot hooks、引导层
docs/               架构、许可策略、构建指南、发布检查单、安全更新说明
licenses/           许可证文本与第三方组件映射表
assets/fonts/       随仓库附带的中文字体（Noto Sans SC，SIL OFL 1.1）
release/            源码获取声明、NOTICE、SBOM/产物输出目录
src/open/           自研代码（MIT）
tools/              许可证审计、SBOM 生成、发布打包
tests/              审计工具的反向验证测试（已知坏样本必须报错）
```

## 快速开始

在有 Docker 的 Linux / macOS 机器上：

```bash
bash build/build.sh open        # 出完整桌面 ISO
```

产物在 `release/artifacts/`，包含 ISO、SHA256 校验和、SBOM、合规报告。

本机（Windows）当前**没有运行中的 Docker 守护进程、没有 WSL**，因此额外提供了一条纯 Python 路径，可在 Windows 上直接产出**最小可启动 ISO**：

```bash
python3 -m pip install -i https://pypi.org/simple pycdlib
python3 tools/build_mini_iso.py
# 产物：release/artifacts/yuting-1.0.3-minimal-amd64.iso
```

它是 busybox 根文件系统的验证镜像（约 12MB），**不是完整发行版**。完整 Debian ISO 请把整个 `yuting-os/` 目录拷到 Linux 机器，按 `docs/build-guide.md` 构建。

> ⚠️ **安装后请立即更新系统**
>
> 本项目的 ISO 是构建时的静态快照，其中的软件包与安全补丁停留在构建当天。
> 安装完成后请**第一时间**执行以下命令，获取最新的安全更新：
>
> ```bash
> sudo apt update && sudo apt full-upgrade
> ```
>
> 系统基于 Debian 12（bookworm），其安全更新由 Debian LTS 团队维护至 2028 年 6 月 30 日；
> 系统已预置安全更新源（含 bookworm-security），更新无需额外配置。详见 `docs/SECURITY.md`。

## 桌面体验：Cinnamon，Win10 式操作

桌面用 Cinnamon，操作布局对齐 Win10：底部任务栏 + 左下「开始」菜单 + 右下系统托盘，窗口按钮在右上角（最小化/最大化/关闭），同类窗口任务栏分组，桌面左上角「此电脑/回收站」。Windows 软件都有对应品（资源管理器→Nemo、记事本→gedit、画图→GIMP、Office→LibreOffice、播放器→VLC、浏览器→Firefox ESR 等），并带 iBus 拼音中文输入。主题 Arc + Papirus 图标 + 经典指针，壁纸为自绘蓝色渐变——**全部 DFSG 自由素材，不含微软版权图标/壁纸**；桌面操作只模仿布局与习惯，不涉及任何微软版权资源。详见 `docs/build-guide.md` 第 8 节。

## 文件双击体验

- **双击 `.deb`** → 直接打开 `gdebi` 图形安装器（中文名「图形化安装.deb软件包」），点几下即可安装，不用敲 `dpkg -i`。
- **双击 `.sh`** → 弹出 zenity 选择菜单，三选一：`✎ 编辑内容`（gedit）/ `▷ 在终端中运行` / `★ 以管理员身份在终端中运行`（pkexec 提权）。
- 关联通过 `config/hooks/0270-file-associations.hook.chroot` 注入，系统级 `/etc/xdg/mimeapps.list` + 新用户 `~/.config/mimeapps.list` 双写。

## 彻底品牌化（启动画面 + 安装器）

桌面之外，引导层和安装器也已彻底改成屿汀品牌，不再显示 Debian 界面：

- **启动菜单**：屿汀原创蓝色启动图（`config/bootloaders/syslinux_common/splash.png`），全中文菜单（「体验屿汀 OS」「安装屿汀 OS」「工具」等），BIOS（Syslinux）与 UEFI（GRUB）两条引导路径均已中文化、**无 Debian 安装器入口**。
- **图形安装器**：采用 **Calamares**（Debian main，GPL/LGPL 自由软件，Manjaro/Mint 同款框架），品牌从 Debian 换成屿汀——logo、欢迎页、幻灯片、文案全中文（品牌配置由 `config/hooks/0400-calamares-branding.hook.chroot` 注入），桌面放「安装屿汀 OS」图标。构建参数 `--debian-installer none` 确保不再打入 Debian 文本安装器。
- **合规**：所有品牌素材由 `tools/make_brand_assets.py` 原创绘制，不含 Debian/微软任何商标或版权素材；Calamares 及其依赖全部来自 Debian main。

> 进入 Live 桌面后双击「安装屿汀 OS」即可图形化安装。安装过程无需填写 IP——网络默认 DHCP 自动获取，这是标准行为。

## 已构建产物

交付目录：`<本地交付目录>`（Windows 本机）/ `release/artifacts/`（构建机）。

| 产物 | 说明 |
|---|---|
| `yuting-1.0.3-open-desktop-amd64.iso` | 完整桌面版 ISO（约 2.1G），Cinnamon Win10 布局 + Calamares 中文安装器 + 上述双击体验 |
| `SHA256SUMS` | ISO 校验值 |
| `sbom.json` / `license-report.json` | 软件物料清单 / 合规报告 |

成品读回验证（`verify_branded_iso.py` + `verify_desktop_iso.py` 双层）：

- 结构：卷标 `YUTING_open`，El Torito / Joliet / RockRidge 齐全，BIOS+UEFI 双引导；
- 内容：约 2000 个包，Cinnamon + 全套 Windows 对应软件（gedit/GIMP/LibreOffice/VLC/Firefox ESR 等）+ iBus 拼音；
- 品牌：EFI 与 Syslinux 菜单全中文、零 `Start installer` / Debian 安装器；Calamares 品牌为屿汀；
- 文件双击：`.deb` → gdebi、`.sh` → zenity 三选一菜单，均从成品 squashfs 读回确认；
- 传输：远程→本地 MD5 一致，无损。

> 注意：以上是"镜像结构与内容"级验证。**尚未做虚拟机 / 真机启动实测**，正式分发前请在 VirtualBox / QEMU 中引导一次确认。

## 合规底线（务必先读 `docs/license-policy.md`）

- 软件仓库只开 `main`，**不开 `contrib` / `non-free` / `non-free-firmware`**，从源头排除专有固件和受限软件。
- 自研代码统一采用 MIT 许可证（`SPDX-License-Identifier: MIT`），版权归作者；见根目录 `LICENSE`。
- **本项目只发布开源版**，不包含任何闭源/专有业务程序。
- 字体全部为 Debian main 的 DFSG 自由字体（OFL / Apache / Bitstream Vera / 带字体例外的 GPL-AGPL）；逐包实证判定见 `licenses/FONT-LICENSES.md`。**禁止打包微软雅黑、方正、汉仪、苹方、SimSun 等商业字体**。
- 品牌素材字体为 SIL OFL 1.1 的 Noto Sans SC，许可证全文 `assets/fonts/OFL.txt`；脚本禁止静默回退到系统商业字体。
- Win10 式桌面只模仿**操作布局与交互习惯**，所有图标主题（Papirus）、GTK 主题（Arc）、壁纸均为自由许可自绘/开源素材，**不使用微软的图标、壁纸、商标或任何版权资源**。

## 品牌与商标声明

本项目名为**屿汀操作系统**（Yuting OS，简称「屿汀 OS」）。这是一个由个人开发者维护的免费开源操作系统，基于 Linux® 内核与 Debian 12（bookworm）发行版构建。

"屿汀 / Yuting" 是本项目的使用标识，**未注册为商标**，我们不对其主张商标专用权。本项目的代码许可证（见根目录 `LICENSE`）只覆盖版权，**不授予任何商标使用权**。我们不暗示本项目获得 Debian、Linux Foundation、Cinnamon、GNOME 或任何机构的官方背书、授权或关联。

### 关于 Debian

本产品基于 **Debian** 发行版，但**不是 Debian 项目的一部分，非 Debian 制作，也非 Debian 背书**。我们按 Debian 商标政策作事实性引用：**Debian** 字样在本文中以加粗区分，按原样使用，不缩写、不加连字符、不与其他词组合成新品牌。

*Yuting OS is not affiliated with Debian. **Debian** is a registered trademark owned by Software in the Public Interest, Inc.*

### 关于 Linux®

Linux® 是 Linus Torvalds 在美国及其他国家的注册商标。本项目仅按事实描述使用 "Linux®" 指代操作系统内核与相关技术，**不将 "Linux" 用作本产品名称、域名或仓库名的品牌要素**，因此无需 Linux Foundation 的商标再许可（LMI sublicense）。

*Linux® is the registered trademark of Linus Torvalds in the U.S. and other countries.*

### 关于 Cinnamon 与 GNOME

本项目桌面环境使用 Cinnamon，并包含若干 GNOME 项目组件。Cinnamon 与 GNOME 分别是其各自项目的商标；本项目仅作事实性、非背书的使用说明，**不将 Cinnamon / GNOME 标识并入屿汀自有品牌**，也不主张与这些项目存在关联或获得其背书。（我们按其"事实性、非背书"的一般原则处理；这两家的具体商标政策条款尚未逐条核验，如需严格合规请另行核验。）

### 第三方商标

文中出现的其它名称（如 **Debian**、Linux®、Cinnamon、GNOME 及其各自组件名）归各自权利人所有，仅用于标识技术来源与兼容性，不构成背书或授权。

> 商标说明：本项目不使用 "Linux" 作产品名品牌要素；对外商标声明文本见 `docs/TRADEMARK-NOTICE-BRAND.md`。

## 字体合规（GitHub/Gitee 审阅重点）

- 系统字体：**21 个包逐个读 ISO 内 copyright 实证**，许可证与例外条款见 `licenses/FONT-LICENSES.md`。
- 唯一带 AGPL 字样的 `fonts-urw-base35` 带 **Font exception**（字体例外），允许随系统嵌入分发、不传染；且为 Ghostscript 硬依赖，故保留并在文档中明确说明。
- 非标准许可的 `fonts-symbola` 已由构建 hook 移除。
- 品牌素材字体为 SIL OFL 1.1 的 Noto Sans SC，许可证全文 `assets/fonts/OFL.txt`。

## 安全更新

镜像安装后请立即更新系统；已知问题与安全公告见 `docs/SECURITY.md`。

## 免责声明

本工程提供的是开发辅助与合规设计参考，**不构成法律意见**。正式发布前，请让专业律师结合你的实际分发方式、所在法域和最终软件包清单复核一遍。
