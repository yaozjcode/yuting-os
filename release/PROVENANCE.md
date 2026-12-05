# 构建溯源记录（Build Provenance）

本文件记录"源码版本 ↔ ISO 成品哈希"的对应关系，用于发布前一致性核对与事后追溯。

## 版本对应表

| 版本 | 源码状态 | 构建日期 | ISO 文件名 | SHA256 | 备注 |
|---|---|---|---|---|---|
| 1.0.0（v3 整改版，文档微调后） | MIT 自研代码；协议三份整改版；产品名屿汀 OS；含安全更新提醒；README/SECURITY 措辞微调 | 2026-12-05 | `yuting-1.0.0-open-desktop-amd64.iso` | 见下方最终值 | 从 v3 源码完整重建（非打补丁）；移除 apt 缓存瘦身以低于 2GiB；仅替换 ISO 根目录两文档后重组 |
| 1.0.0（旧版，已作废） | 构建机旧源码（firstboot 双许可、旧产品名） | 2026-12-04 | `yuting-os-1.0.0-amd64.iso` | `297dd41bc9ab3a6d190c4e815a2f5644`（MD5） | 仅供留底，不可发布 |

## v3 最终成品

- ISO 字节数：`2013265920`（1.875 GiB，低于 GitHub Release 2GiB 上限，余量约 134MB）
- SHA256：`94f8dac42c9f218e68f0d6b4e8a1e9c1136d3b14269ffd0ad5cbb64eddade2bf`（文档微调重组后；旧值 `02f4347e…` 已作废）
- ISO 卷标：`YUTING_open`
- 发行日期：2026-12-05
- 引导：BIOS（isolinux）+ UEFI（grub efi.img）双引导，El Torito 已验证
- 一致性验证：文档微调前 17/17 PASS；本次仅改 ISO 根目录 README.md / SECURITY.md 两文本文档（措辞 + 日期标注），主 squashfs 与软件包未动，两文档从成品 ISO 读回 md5 与源码一致
- 文档微调：README 第 54 行安全更新源措辞、第 131 行去掉内部沿革措辞；SECURITY 第 22 行加"状态更新于 2026-12-05"
- 瘦身说明：移除 apt 缓存/非中英文 locale/超大动画光标/多余显卡驱动，均不影响中英文桌面与系统功能；中文（zh_CN）语言包完整保留

## 溯源说明

- 源码仓库：GitHub `https://github.com/yaozjcode/yuting-os`（主）｜Gitee `https://gitee.com/yaozjcode/yuting-os`（镜像）
- 本项目未使用 git tag（构建机源码无 git 仓库），以"整改批次 + 本表哈希"作为溯源锚点。
- 每次重建 ISO 后，必须更新本表并把最终 SHA256 同步写入 Release Notes 与 `SHA256SUMS`。
