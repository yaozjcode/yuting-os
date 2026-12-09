# 字体许可证清单（实证版）

> 判定方法：从**成品 ISO 的 `/live/filesystem.squashfs`** 内逐个读取
> `/usr/share/doc/<包名>/copyright` 原文，而非凭印象或网上二手信息。
> 审计日期：2026-11-29。适用镜像：`yuting-1.0.2-open-desktop-amd64.iso`。

## 1. 结论

| 场景 | 结论 | 说明 |
|---|---|---|
| 开源发布到 GitHub / Gitee | ✅ 允许 | 系统字体全部为 DFSG 自由字体；品牌素材字体为 SIL OFL 1.1 |
| 随软件/系统嵌入分发（字体许可层面） | ✅ 允许 | OFL 例外条款明确允许嵌入分发；仅作字体许可证知识记录，本项目只发布开源版 |
| 单独售卖字体文件 | ❌ 禁止 | OFL 第 1 条；我们不这么做 |

## 2. 系统内 21 个字体包逐项判定

| 包 | 许可证（copyright 原文） | 开源 | 商用 | 义务 / 备注 |
|---|---|---|---|---|
| fonts-dejavu / -core / -extra | Bitstream Vera + GPL-2+ 字体例外 | ✅ | ✅ | 保留版权声明 |
| fonts-droid-fallback | Apache-2.0 | ✅ | ✅ | 保留 NOTICE |
| fonts-freefont-ttf | GPL-3+ **with Special Font Exception** | ✅ | ✅ | 例外允许嵌入分发，不传染 |
| fonts-liberation | GPL-2 with Font exception | ✅ | ✅ | Red Hat 字体例外 |
| fonts-liberation2 | SIL OFL 1.1 | ✅ | ✅ | 附 OFL |
| fonts-mathjax | Apache-2.0 | ✅ | ✅ | 保留声明 |
| fonts-noto / -core / -extra / -cjk / -cjk-extra | SIL OFL 1.1 | ✅ | ✅ | 附 OFL；未改字体、未用保留名 |
| fonts-noto-color-emoji | Apache-2.0 | ✅ | ✅ | 保留声明 |
| fonts-noto-mono / -ui-core / -ui-extra / -unhinted | SIL OFL 1.1 | ✅ | ✅ | 附 OFL |
| fonts-opensymbol | MPL-2.0 | ✅ | ✅ | LibreOffice 公式符号字体，保留声明 |
| fonts-quicksand | SIL OFL 1.1 | ✅ | ✅ | 附 OFL |
| fonts-urw-base35 | AGPL-3 **with Font exception** | ✅ | ✅ | 见下方专条说明 |
| fonts-symbola | ~~自定义 "free for any use"~~ | — | — | **已移除**，见下方 |

### 2.1 关于 fonts-urw-base35（AGPL-3 + Font exception）

GitHub/Gitee 的自动许可证扫描看到 AGPL 会报警，但**本字体包可安全分发**，理由：

1. Debian 官方 `copyright` 原文写明 `License: AGPL-3 with Font exception`。
2. 字体例外（Font exception）的法律效果：把字体文件**嵌入/随系统分发**时，不触发 AGPL 的
   网络交互源码公开义务，也不要求把整个系统变成 AGPL。这正是我们使用它的方式。
3. 它是 Ghostscript（libgs10-common）的**硬依赖**，移除会破坏 PDF/打印功能。
4. 我们没有修改该字体，也没有把它单独提取出来分发。

如审阅工具仍报 AGPL，请参考本条说明与镜像内
`/usr/share/doc/fonts-urw-base35/copyright` 原文；保留决定是"功能完整性 + 合法例外"的权衡结果。

### 2.2 关于已移除的 fonts-symbola

上游许可是 `Fonts are free for any use; ... may be redistributed`——自由但**非标准 SPDX 表述**。
为使"零版权争议"，构建 hook `0260-font-hygiene.hook.chroot` 会将其移除。
它仅被 `task-desktop` 的 Recommends 引用，移除不影响任何功能。

## 3. 品牌素材字体（重点整改项）

| 项目 | 旧版（有风险） | 现版（合规） |
|---|---|---|
| 字体 | Windows 微软雅黑 `msyh.ttc` / `msyhbd.ttc`（商业字体） | Noto Sans SC Regular/Bold（SIL OFL 1.1） |
| 文件位置 | 引用系统路径 `C:/Windows/Fonts/` | 随仓库附带 `assets/fonts/*.otf` |
| 许可证 | 无（微软专有） | `assets/fonts/OFL.txt` |
| 可重建性 | 依赖特定 Windows 机器 | 任何人克隆仓库即可离线重画 |

生成脚本 `tools/make_brand_assets.py` 现已**禁止静默降级**：字体缺失会直接报错，
防止有人改动后偷偷回退到系统商业字体。

字体仅用于把**原创文字**光栅化成 PNG 图片——OFL 前言明确规定其许可义务
"does not apply to any document created using the fonts"，因此成品 PNG 不含可分发字体文件，
版权风险为零。

## 4. 免责声明

本文为工程审计记录，不构成法律意见。逐包事实以镜像内 copyright 文件为准。
