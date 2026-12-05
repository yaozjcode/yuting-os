# 发布前合规检查单

每次出镜像、推送 GitHub/Gitee 前，逐条打勾。任何一条未过都不要发布。

## 通用

- [ ] `python3 tools/license_audit.py .` 退出码为 0，且报告里 `RED` 数量为 0
- [ ] 反向验证通过：`python3 tests/test_license_audit.py` 显示已知坏样本被检出
- [ ] `config/packages/*.list.chroot` 中所有包都来自 `main`
- [ ] 镜像内 `/usr/share/doc/yuting-licenses/copyright-bundle.txt` 存在且非空
- [ ] `release/SOURCES-OFFER.md` 里的联系人、地址、有效期已填好
- [ ] `release/NOTICE.txt` 已按实际组件更新
- [ ] 未使用 Debian / Canonical 官方商标图案或背书表述
- [ ] "屿汀 / Yuting" 商标检索状态已自行确认（个人未注册，不主张专用权）

## 开源发布额外

- [ ] 自研代码 SPDX 头完整（`MIT`）
- [ ] 构建脚本、配置、文档一并公开
- [ ] `_archive/` 历史归档**未**被 git add（`.gitignore` 已排除）
- [ ] 品牌素材字体为随仓库附带的 Noto Sans SC（OFL-1.1），无微软雅黑等商业字体
- [ ] ISO 成品验收通过：`tools/verify_branded_iso.py` / `tools/verify_desktop_iso.py` 相关检查全 PASS（.deb/.sh/字体/品牌）
- [ ] 已检查 `docs/SECURITY.md` 的「已知问题」是否需要随本次版本更新
- [ ] 若本次修复了严重缺陷，Release Notes 已标注问题与修复版本

## AI 代码

- [ ] 核心模块已做代码相似度抽查
- [ ] 需求/设计/修改记录已留存
- [ ] 没有在文档里承诺"绝对无版权风险"

> 本检查单是工程辅助，不构成法律意见。正式发布前建议律师复核。
