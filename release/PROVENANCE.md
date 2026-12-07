# 构建溯源记录（Build Provenance）

本文件记录"源码版本 ↔ ISO 成品哈希"的对应关系，用于发布前一致性核对与事后追溯。

## 版本对应表

| 版本 | 源码状态 | 构建日期 | ISO 文件名 | SHA256 | 备注 |
|---|---|---|---|---|---|
| 1.0.1（当前发布版） | 1.0.0 修复版基础上升级版本号；ISO 内部标识、两张启动图、文档全部同步为 1.0.1；保留 unsquashfs 与默认时区两项修复 | 2026-12-06 | `yuting-1.0.1-open-desktop-amd64.iso` | `7ce1b04aee83a068c87fc294af199de921c14f211c24dc8aef54671855495c9e` | 从 1.0.0 成品原地重打包：chroot 内 6 个屿汀自有标识文件改 1.0.1（第三方 1.0.0 不动），两张启动图末位 0→1 重绘，ISO 根层 menu.cfg / README / SOURCES-OFFER 同步，xz 重打包 squashfs 后按原精确引导参数重建 ISO |
| 1.0.0（v3 整改版，启动图统一后） | MIT 自研代码；协议三份整改版；产品名屿汀 OS；两张启动背景图均为屿汀品牌 | 2026-12-06 | `yuting-1.0.0-open-desktop-amd64.iso` | `039c0d62daf868fd41ead93767812688da10065878341926ddd659dcebac5043` | 从 v3 完整重建后，原地替换 BIOS/UEFI 两张启动背景图为屿汀版，同步更新 ISO 内 md5sum.txt / sha256sum.txt；含 Calamares unsquashfs + 默认时区修复。此版保留下载，tag v1.0.0 不动 |
| 1.0.0（v3 整改版，文档微调后） | MIT 自研代码；协议三份整改版；产品名屿汀 OS；含安全更新提醒；README/SECURITY 措辞微调 | 2026-12-05 | `yuting-1.0.0-open-desktop-amd64.iso` | `94f8dac42c9f218e68f0d6b4e8a1e9c1136d3b14269ffd0ad5cbb64eddade2bf` | 从 v3 源码完整重建（非打补丁）；移除 apt 缓存瘦身以低于 2GiB；仅替换 ISO 根目录两文档后重组；启动图未统一，已作废 |
| 1.0.0（旧版，已作废） | 构建机旧源码（firstboot 双许可、旧产品名） | 2026-12-04 | `yuting-os-1.0.0-amd64.iso` | `297dd41bc9ab3a6d190c4e815a2f5644`（MD5） | 仅供留底，不可发布 |

## 1.0.1 当前成品

- ISO 字节数：`2013265920`（约 1.875 GiB，低于 GitHub Release 2GiB 上限，余量约 134MB）
- SHA256：`7ce1b04aee83a068c87fc294af199de921c14f211c24dc8aef54671855495c9e`（版本号 1.0.1；旧版 1.0.0 哈希 `039c0d62…` 保留有效，旧值 `3793a958…`、`94f8dac4…`、`02f4347e…` 均已作废）
- 启动背景图：BIOS 用 `release/brand-assets/splash-bios-v2.png`（ISO 内 `/isolinux/splash.png`），UEFI 用 `release/brand-assets/splash-uefi-v2.png`（ISO 内 `/boot/grub/splash.png`）；两张均已把画面内 `YUTING OS 1.0.0` 改为 `YUTING OS 1.0.1`（用仓库开源字体 Noto Sans SC 绘制，仅替换末位数字，其余像素不变）
- ISO 卷标：`YUTING_open`
- 发行日期：2026-12-06
- 引导：BIOS（isolinux）+ UEFI（grub efi.img）双引导，El Torito 已验证
- 一致性验证：从成品 ISO 读回 `etc/yuting-release` 应为 `VERSION_ID="1.0.1"`、`/etc/calamares/modules/locale.conf` 应为 `zone: "Shanghai"`、`usr/bin/unsquashfs` 应存在；两张启动图读回哈希应与源码一致

## 1.0.0 成品（保留下载，tag v1.0.0 不动）

- ISO 字节数：`2013265920`（1.875 GiB）
- SHA256：`039c0d62daf868fd41ead93767812688da10065878341926ddd659dcebac5043`
- Calamares unsquashfs 缺失修复 + 默认时区 Asia/Shanghai 修复均已注入


## 2026-12-06 修复批次（Calamares 安装失败 + 默认时区，1.0.0 起已含）

- 修复 1：Calamares unpackfs 解压阶段失败——根因是 ISO 未装 squashfs-tools（缺 /usr/bin/unsquashfs）。源码 `config/packages/base.list.chroot` 已加入 `squashfs-tools`；ISO 已注入 Debian 12 匹配的 `squashfs-tools 4.5.1` 二进制。
- 修复 2：默认时区落到 America/New_York / Antarctica/Troll——根因是 Calamares 未配 locale.conf。`config/hooks/0400-calamares-branding.hook.chroot` 已固化写 `/etc/calamares/modules/locale.conf`（region Asia / zone Shanghai / geoip.style none）。
- 采用原地重打包（解包主 squashfs → 注入二进制与配置 → xz 重打包 → 按原引导参数重建 ISO），v2 原创启动图、中文翻译、协议正文、引导结构均逐项验证保留。1.0.1 在此基线上仅升级版本号标识。

## 溯源说明

- 源码仓库：GitHub `https://github.com/yaozjcode/yuting-os`（主）｜Gitee `https://gitee.com/yaozjcode/yuting-os`（镜像）
- 本项目未使用 git tag（构建机源码无 git 仓库），以"整改批次 + 本表哈希"作为溯源锚点；发布平台的 tag（v1.0.0 / v1.0.1）对应本表版本行。
- 每次重建 ISO 后，必须更新本表并把最终 SHA256 同步写入 Release Notes 与 `SHA256SUMS`。
