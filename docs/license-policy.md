# 许可证策略与义务清单

本文件是构建和发布时必须遵守的内部规范。判定依据见 `software-license-audit` 技能的知识库（MIT / Apache / BSD / LGPL / GPL / AGPL / CC / OFL 矩阵）。

## 1. 总体结论

| 目标 | 结论 | 说明 |
|---|---|---|
| 开源发布（GitHub/Gitee + 内部使用） | ✅ 允许 | 自研代码以 MIT 发布；基础包沿用 Debian 各自许可证；字体全部 DFSG 自由 |

**本项目只发布开源版**，不含闭源/专有业务层。系统组件按各自许可证履行声明与源码义务，内核未修改。

## 2. 分发方式假设

本工程按"**公开仓库发布 ISO / 镜像供下载**"设计，属于 GPL 意义上的分发，因此：

- GPLv2 组件（内核、coreutils 等）：随镜像提供**源码或书面获取声明**（`release/SOURCES-OFFER.md`，有效期 3 年）。
- GPLv3 组件：提供可访问的对应源码位置（Debian 源仓库 + 版本锁定），不额外收费。
- LGPL 组件（glibc 等）：动态链接即可；不得把其源码复制进自研代码；不得阻止用户替换该库。
- MIT / Apache / BSD / ISC：在 `NOTICE.txt` 和镜像 `/usr/share/doc/yuting-licenses/` 保留原始声明与许可证文本。

## 3. 组件许可证基线

| 组件 | 许可证 | 开源 | 必须做的事 |
|---|---|---|---|
| Linux 内核（Debian 包） | GPL-2.0 | ✅ | 未修改则给书面源码声明；改了必须公开补丁 |
| glibc | LGPL-2.1+ | ✅ | 动态链接，允许用户替换 |
| systemd / coreutils / bash | GPL-2.0/3.0 | ✅ | 保留声明；作为独立程序随镜像分发 |
| OpenSSL 3.x | Apache-2.0 | ✅ | 保留 NOTICE 与声明 |
| curl | curl(MIT-like) | ✅ | 保留版权声明 |
| Python 3 | PSF-2.0 | ✅ | 保留声明 |
| fonts-dejavu-core | Bitstream Vera + GPL-2.0 字体例外 | ✅ | 随字体附许可证；不得单独售卖字体文件 |
| 自研 `src/open/` | MIT | ✅ | 保留 SPDX 头 |

> 上表是基线；**精确的逐包许可证以镜像内 `/usr/share/doc/<包名>/copyright` 为准**。构建 hook 会把所有 copyright 文件汇总到 `/usr/share/doc/yuting-licenses/copyright-bundle.txt`。

## 4. 新增依赖的准入规则

往 `config/packages/*.list.chroot` 加包之前，必须过这三关：

1. **仓库限制**：只能来自 `main`。加 `contrib` / `non-free` / `non-free-firmware` 需单独审批。
2. **红线清单**：禁止 AGPL-3.0、SSPL、BUSL、Elastic License、CC-BY-NC、`UNLICENSED`、来源不明代码。
   - 例外：`fonts-urw-base35` 为 AGPL-3 **with Font exception**（字体例外），允许随系统嵌入分发不传染，且是 Ghostscript 硬依赖，保留并在 `licenses/FONT-LICENSES.md` 说明。
3. **字体关**：禁止打包微软雅黑（msyh）、方正、汉仪、苹方、SimSun 等商业字体；只接受 OFL / Apache / 带字体例外的 GPL。

不确定许可证的包一律标 ❓ 并人工查官方仓库 LICENSE，禁止"猜一个"。`tools/license_audit.py` 会自动扫描并报错。

## 5. 自研代码的边界

- ✅ 自研代码放 `src/open/`，统一 `MIT` 许可头。
- ✅ 独立进程 / 命令行 / HTTP API 调用 GPL 程序：通常不构成衍生作品。
- ✅ 动态链接 LGPL 库（glibc、Qt LGPL 版）：允许用户替换库即可。
- ❌ 静态链接 GPL 库：几乎必然构成衍生作品，禁止。
- ❌ 把 GPL 项目源码复制粘贴进自研代码：禁止，即使改过也不行。

## 6. AI 生成代码的版权说明

本工程部分代码由 AI 辅助生成。如实说明：

- 中国大陆、美国、欧盟对纯 AI 生成内容是否受版权保护尚无统一强保护规则。
- AI 可能复现训练数据里的受版权代码片段，这属于"实质复制"风险，不是许可证问题。
- 缓解动作：保留需求/设计/修改记录作为人类智力投入证据；发布前对核心模块做代码相似度检索。

**任何人不能因为用了本工程就声称"绝对无版权风险"**——那是法律判断，不是工程判断。本工程做的是把已知风险点清理干净。

## 7. 商标

版权清理不等于商标授权。"屿汀 / Yuting" 为个人开发者的未注册项目标识，不主张专用权；不得使用 Debian / Canonical 官方 logo 或暗示官方背书。详见 README「商标声明」。

## 8. 免责声明

> 本策略为开发辅助参考，不构成法律意见。正式发布前建议咨询专业律师，尤其是涉及 GPL/AGPL、第三方素材的场景。
