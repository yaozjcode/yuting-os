# 构建指南

## 1. 环境要求

- Linux x86_64（推荐 Debian 12/13）或 macOS + Docker Desktop
- Docker Engine 24+，daemon 正在运行
- 约 8 GB 可用磁盘、能访问 `deb.debian.org`

Windows 本机如果没装 Docker Desktop / WSL，无法直接构建 ISO；请把目录拷到 Linux 机器。

## 2. 一条命令构建

```bash
cd yuting-os
bash build/build.sh          # 完整桌面 ISO（默认）
```

脚本做的事：
1. 用 `build/Dockerfile` 准备含 `live-build`、`xorriso`、`squashfs-tools` 的构建容器；
2. 在容器内组装 `config/`，调用 `lb config && lb build`（纯开源版，无商业分支）；
3. 把 ISO、`SHA256SUMS`、`license-report.json`、`sbom.json` 输出到 `release/artifacts/`。

## 3. 产物

```
release/artifacts/
├── yuting-1.0.0-open-desktop-amd64.iso
├── SHA256SUMS
├── license-report.json
└── sbom.json
```

## 4. 常用调整

- 换 Debian 版本：改 `config/common.sh` 的 `SUITE`（如 `trixie`），并同步改 `build/Dockerfile` 的基础镜像。
- 加软件包：只允许加到 `config/packages/base.list.chroot` 或对应 edition 的 list，且必须先过 `docs/license-policy.md` 第 4 节准入规则。
- 改品牌文字：改 `config/hooks/0100-branding.hook.chroot` 和 `docs/` 中的名称。

## 5. 构建失败排查

| 现象 | 处理 |
|---|---|
| `cannot connect to Docker daemon` | 启动 Docker 服务：`sudo systemctl start docker` |
| `lb: command not found` | 用 `build/Dockerfile` 构建镜像，不要在裸机直接跑 `build-iso.sh` |
| 下载包失败 | 检查网络/代理；换 `--mirror-binary` 到就近 Debian 镜像 |
| 镜像内缺某包 | 确认包名在 `bookworm/main` 存在，`apt-cache policy <pkg>` 查 |

## 6. 安装到硬盘

本工程产出的是 `iso-hybrid` 镜像，可直接 `dd` 到 U 盘启动，也可用 `lb config --debian-installer live` 提供的 debian-installer 安装到硬盘。若你只想要 live 模式，把 `build/build-iso.sh` 里的 `--debian-installer live` 改成 `--debian-installer none`。

## 7. Windows 本机最小可启动 ISO（无需 Docker/WSL）

如果机器上没有 Docker daemon、也没有 WSL，可以直接在 Windows 上用纯 Python 生成一个**最小验证 ISO**：

```bash
python3 -m pip install -i https://pypi.org/simple pycdlib
python3 tools/build_mini_iso.py
```

产物：`release/artifacts/yuting-1.0.0-minimal-amd64.iso`（约 12 MB）

它包含：
- Debian bookworm 官方 `linux-image-6.1.0-50-amd64-unsigned` 内核
- busybox 静态根文件系统打成的 gzip cpio initramfs
- ISOLINUX 引导器（含 boot info table）
- `/yuting/` 下的 NOTICE、第三方许可、源码获取声明

启动后进入 busybox shell，输入 `busybox --list` 可看全部命令。

**定位**：这个 ISO 用来验证"工程真的能产出可启动介质"，不是完整发行版。完整 Debian 系统 ISO 仍需按第 2 节在 Linux 上构建。

反向验证已做：从 ISO 读回内核与 initrd，SHA256 与源文件一致；El Torito 引导记录存在；initramfs 内 `/bin/sh`、`/bin/mount` 软链接与品牌标识均在。

## 8. 完整 Debian 桌面版（需要 Linux + Docker）

完整桌面 ISO 无法在缺少 Docker daemon / WSL / squashfs 工具链的 Windows 本机构建。在有 Docker 的 Linux 机器上：

```bash
bash build/build.sh 1        # 完整桌面 ISO（Cinnamon Win10 风格），默认
bash build/build.sh 0        # 仅基础系统
```

参数 `1`（默认）会追加 `config/packages/desktop.list.chroot`（`task-cinnamon-desktop` + 全套 Windows 对应软件），产物名带 `-desktop`，体积约 2-4 GB。

### 桌面：Cinnamon，Win10 式操作

桌面环境用 Cinnamon，它天生就是 Windows 用户最熟悉的布局，操作几乎零学习成本：

- **底部任务栏**，左下角「开始」菜单，右下角网络/音量/电源/时钟系统托盘；
- **窗口按钮在右上角**，顺序为 最小化 / 最大化 / 关闭（与 Win10 一致）；
- 同类窗口在任务栏自动分组，桌面左上角显示「此电脑」「回收站」「主文件夹」。

这些配置由 `config/hooks/0300-win10-desktop.hook.chroot` 注入：构建阶段放置配置脚本与自启动项，用户登录桌面后自动执行一次（标记文件防重复），无需手动设置。

### Windows 软件对应表

| Windows | 本系统（Debian main） |
|---|---|
| 资源管理器 / 此电脑 | Nemo |
| 记事本 | gedit |
| 画图 | GIMP |
| 计算器 | GNOME 计算器 |
| 照片查看器 | Ristretto |
| 压缩软件 | 归档管理器（File Roller） |
| 截图工具 | GNOME 截图 |
| Word / Excel / PPT | LibreOffice Writer / Calc / Impress |
| 播放器 | VLC |
| 浏览器 | Firefox ESR |
| 中文输入法 | iBus 拼音 + Noto CJK 字体 |

主题用 Arc（蓝色系）+ Papirus 图标 + DMZ 指针，壁纸为自绘 Win10 风格蓝色渐变——**全部 DFSG 自由素材，不含任何微软版权图标或壁纸**。

### 软件源：默认国内源，可切换

装好的系统默认使用**清华 TUNA 源**（国内高速），由 `config/hooks/0250-apt-mirror.hook.chroot` 注入。所有源都只启用 Debian `main`，保持 DFSG 合规。

用户可随时切换软件源：

- **图形界面**：双击桌面「切换软件源」图标，在菜单里选（清华 / 阿里云 / 华为云 / 中科大 / 网易 / Debian 官方）；
- **命令行**：
  ```bash
  yuting-mirror list          # 列出可用源
  yuting-mirror current       # 查看当前源
  sudo yuting-mirror use 2    # 切换到阿里云（切换后自动 apt-get update）
  ```

可选源一览：

| 编号 | 源 |
|---|---|
| 1 | 清华大学 TUNA（默认） |
| 2 | 阿里云 Aliyun |
| 3 | 华为云 HuaweiCloud |
| 4 | 中国科学技术大学 USTC |
| 5 | 网易 NetEase |
| 6 | Debian 官方（国外，兜底） |

注意：所有包均来自 Debian `main`，安装量大（LibreOffice、GIMP、Firefox 体积可观），属正常现象。登录脚本依赖 dbus/dconf，首次进桌面后约 2 秒自动完成 Win10 布局配置。
