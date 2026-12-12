# 构建溯源记录（Build Provenance）

本文件记录"源码版本 ↔ ISO 成品哈希"的对应关系，用于发布前一致性核对与事后追溯。

## 版本对应表

| 版本 | 源码状态 | 构建日期 | ISO 文件名 | SHA256 | 备注 |
|---|---|---|---|---|---|
| 1.0.3（当前发布版·引导修复+类Windows主题） | 修复安装器引导阶段退出码 127：目标系统 resolv.conf 改公共 DNS + 预装 grub 引导命令（BIOS/UEFI 均支持）+ 移除 Debian 特有 bootloader-config/grubcfg 模块改用标准 bootloader；桌面主题改 Menta+Papirus+Bibata 更接近 Windows | 2026-12-11 | `yuting-1.0.3-open-desktop-amd64.iso` | `cedd24a36f6d7b7ae62fc0907243281bc33ae2c357e461c939bea9688c6f2768` | 从 root 属主完好的干净 chroot 重建，注入 DNS/grub/主题/版本/模块全部修复后 sudo mksquashfs 重打包，按原精确引导参数重建 ISO；反向读回断言全过（版本+sudo setuid+无bootloader-config+grub就位+主题+双引导） |
| 1.0.2（旧版·已作废，setuid属主损坏） | 版本号升级版，但首次解包 squashfs 用普通用户导致所有 setuid 程序属主变 1001:1001、丢失 setuid 位，桌面安装器双击无反应 | 2026-12-09 | `yuting-1.0.2-open-desktop-amd64.iso` | `2ceb31c148a3e505f8cb25fe007281fdb590e03238ddfc0440bbea94db27d9fa` | 仅供留底，勿发布；已被上一行替换 |
| 1.0.1（旧版·安装器修复后，已被1.0.2/1.0.3替代） | 在 1.0.1 基础上修复桌面安装器不启动：pkexec 改 sudo env 保留 DISPLAY，并加 polkit 免密双保险 | 2026-12-09 | `yuting-1.0.1-open-desktop-amd64.iso` | `0eefd7e66c1bb5322c0cbb3fe78540413409be3f671e50920d9d589f13eb17d3` | 从 1.0.1 成品原地重打包 squashfs：替换 install-yuting 启动器 + 新增 /etc/polkit-1/rules.d/99-yuting-nopasswd.rules，按原精确引导参数重建 ISO；14 项独立反向读回断言全过 |
| 1.0.1（旧版·已作废） | 安装器用 pkexec，进桌面后点安装不启动 | 2026-12-06 | `yuting-1.0.1-open-desktop-amd64.iso` | `7ce1b04aee83a068c87fc294af199de921c14f211c24dc8aef54671855495c9e` | 仅供留底，勿发布；已被上一行替换 |
| 1.0.0（v3 整改版，启动图统一后） | MIT 自研代码；协议三份整改版；产品名屿汀 OS；两张启动背景图均为屿汀品牌 | 2026-12-06 | `yuting-1.0.0-open-desktop-amd64.iso` | `039c0d62daf868fd41ead93767812688da10065878341926ddd659dcebac5043` | 从 v3 完整重建后，原地替换 BIOS/UEFI 两张启动背景图为屿汀版，同步更新 ISO 内 md5sum.txt / sha256sum.txt；含 Calamares unsquashfs + 默认时区修复。此版保留下载，tag v1.0.0 不动 |
| 1.0.0（v3 整改版，文档微调后） | MIT 自研代码；协议三份整改版；产品名屿汀 OS；含安全更新提醒；README/SECURITY 措辞微调 | 2026-12-05 | `yuting-1.0.0-open-desktop-amd64.iso` | `94f8dac42c9f218e68f0d6b4e8a1e9c1136d3b14269ffd0ad5cbb64eddade2bf` | 从 v3 源码完整重建（非打补丁）；移除 apt 缓存瘦身以低于 2GiB；仅替换 ISO 根目录两文档后重组；启动图未统一，已作废 |
| 1.0.0（旧版，已作废） | 构建机旧源码（firstboot 双许可、旧产品名） | 2026-12-04 | `yuting-os-1.0.0-amd64.iso` | `297dd41bc9ab3a6d190c4e815a2f5644`（MD5） | 仅供留底，不可发布 |

## 1.0.3 当前成品

- ISO 字节数：`2084864000`（约 1.942 GiB，低于 GitHub Release 2GiB 上限，余量约 62MB）
- SHA256：`cedd24a36f6d7b7ae62fc0907243281bc33ae2c357e461c939bea9688c6f2768`（1.0.3 引导修复 + 类 Windows 主题版）
- 启动背景图：BIOS 用 `release/brand-assets/splash-bios-v2.png`（ISO 内 `/isolinux/splash.png`），UEFI 用 `release/brand-assets/splash-uefi-v2.png`（ISO 内 `/boot/grub/splash.png`）；画面内版本号为 `YUTING OS 1.0.3`
- ISO 卷标：`YUTING_open`
- 发行日期：2026-12-11（1.0.3 引导修复版）
- 引导：BIOS（isolinux）+ UEFI（grub efi.img）双引导，El Torito 已验证
- 一致性验证：成品 ISO 读回 `etc/yuting-release` 应为 `VERSION_ID="1.0.3"`、`usr/bin/sudo` root:root 4755、Calamares 序列无 `bootloader-config`、`usr/sbin/grub-install`/`usr/sbin/update-grub` 存在、主题 override `name='Menta'`、resolv.conf 含公共 DNS
- 安装器修复验证：`usr/local/bin/install-yuting` 用 `sudo env DISPLAY` 且无 `pkexec calamares`；polkit 规则含 `polkit.Result.YES`；时区 `zone: "Shanghai"`

## 1.0.0 成品（保留下载，tag v1.0.0 不动）

- ISO 字节数：`2013265920`（1.875 GiB）
- SHA256：`039c0d62daf868fd41ead93767812688da10065878341926ddd659dcebac5043`
- Calamares unsquashfs 缺失修复 + 默认时区 Asia/Shanghai 修复均已注入


## 2026-12-06 修复批次（Calamares 安装失败 + 默认时区，1.0.0 起已含）

- 修复 1：Calamares unpackfs 解压阶段失败——根因是 ISO 未装 squashfs-tools（缺 /usr/bin/unsquashfs）。源码 `config/packages/base.list.chroot` 已加入 `squashfs-tools`；ISO 已注入 Debian 12 匹配的 `squashfs-tools 4.5.1` 二进制。
- 修复 2：默认时区落到 America/New_York / Antarctica/Troll——根因是 Calamares 未配 locale.conf。`config/hooks/0400-calamares-branding.hook.chroot` 已固化写 `/etc/calamares/modules/locale.conf`（region Asia / zone Shanghai / geoip.style none）。
- 采用原地重打包（解包主 squashfs → 注入二进制与配置 → xz 重打包 → 按原引导参数重建 ISO），v2 原创启动图、中文翻译、协议正文、引导结构均逐项验证保留。1.0.1 在此基线上仅升级版本号标识。

## 2026-12-09 修复批次（桌面安装器不启动，1.0.1 当前版）

- 现象：从桌面"安装屿汀 OS"入口启动后只回到桌面，Calamares 界面不出现。
- 根因：`install-yuting` 用 `pkexec calamares` 提权，polkit 认证失败/被取消 silently 退出，且 pkexec 会清空 DISPLAY/XAUTHORITY，即使认证过 GUI 也起不来。
- 修复 1：`install-yuting` 改为 `sudo env DISPLAY="$DISPLAY" QT_AUTO_SCREEN_SCALE_FACTOR=1 calamares`，显式 `export DISPLAY`、`xhost +si:localuser:root` 放权；live 用户已在 sudo 组，免密。
- 修复 2：新增 `/etc/polkit-1/rules.d/99-yuting-nopasswd.rules`，对 sudo 组直接返回 YES 作双保险。
- 验证：从最终 ISO 独立反向读回 14 项断言全过（含"不含 pkexec calamares"反向断言），详见上方"安装器修复验证"。旧 ISO 备份为 `yuting-1.0.1-open-desktop-amd64.OLD-before-installer-fix.iso`。

## 溯源说明

- 源码仓库：GitHub `https://github.com/yaozjcode/yuting-os`（主）｜Gitee `https://gitee.com/yaozjcode/yuting-os`（镜像）
- 本项目未使用 git tag（构建机源码无 git 仓库），以"整改批次 + 本表哈希"作为溯源锚点；发布平台的 tag（v1.0.0 / v1.0.1 / v1.0.2）对应本表版本行。
- 每次重建 ISO 后，必须更新本表并把最终 SHA256 同步写入 Release Notes 与 `SHA256SUMS`。1.0.2 在 1.0.1 安装器修复版基线上仅升级版本号标识与启动图。


## 2026-12-12 原地修复批次（UEFI fallback loader，版本号仍为 1.0.3）

- 现象：飞牛 NAS 虚拟机（OVMF 固件、NVRAM 不保存启动项）安装 1.0.3 后重启
        直接掉进 UEFI Shell，需要手动 `grub-install --removable` 才能引导。
- 根因：`/etc/calamares/modules/bootloader.conf` 的 `installEFIFallback: false`，
        安装器只靠 efibootmgr 写 NVRAM 启动项；NVRAM 不保存的固件重启后丢失。
- 修复：改为 `installEFIFallback: true`，安装时同时写入
        `EFI/BOOT/BOOTX64.EFI` 作为 fallback loader，无需 NVRAM 条目即可引导。
- 源码：`config/hooks/0400-calamares-branding.hook.chroot` 修复④在构建阶段自动改此配置。
- 说明：本次为 **1.0.3 原地修复**，版本号、文件名、tag 全部不变（未发布，无需新版本号）。
        旧 ISO 保留为 `yuting-1.0.3-before-fallback-fix.iso`。
- 反向验证：成品 ISO 内 `installEFIFallback: true` + 版本 1.0.3 + sudo root 4755 +
        无 bootloader-config + grub 命令齐全 + BIOS/UEFI 双引导。


## 2026-12-12 彻底修复（grub> 命令行，版本号仍 1.0.3）

- 现象：开启 installEFIFallback 后装完重启进 grub> 命令行（非 UEFI Shell）。
- 根因：Calamares 3.2.61 的 installEFIFallback 只复制 BOOTX64.EFI，不生成 EFI/BOOT/grub.cfg。
- 修复：新增 shellprocess job（bootloader 之后）执行 grub-install --removable，补生成 BOOTX64.EFI + grub.cfg，并手写 fallback stub 兜底。
- 成品 ISO 反向验证：shellprocess.conf / 序列 / efi-fix 脚本均在，版本 1.0.3、sudo 4755、双引导完整。
