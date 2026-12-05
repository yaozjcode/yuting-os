#!/bin/bash
# 屿汀品牌版 ISO 深度验收（在构建机上运行）
# 从成品 ISO 的 squashfs 内读回 Calamares 品牌配置、桌面布局、国内源，
# 验证「安装器/启动菜单/桌面全是屿汀，不是 Debian」。
# 用法: sudo bash verify_branded_iso_remote.sh <iso路径>

ISO="$1"
if [ -z "$ISO" ] || [ ! -f "$ISO" ]; then
  echo "用法: sudo bash verify_branded_iso_remote.sh <iso路径>"
  exit 2
fi

echo "=== 屿汀品牌版 ISO 深度验收: $(basename "$ISO") ==="
echo "大小: $(stat -c %s "$ISO") 字节"

MNT=$(mktemp -d)
FAIL=0

cleanup() { mountpoint -q "$MNT" 2>/dev/null && umount "$MNT" 2>/dev/null; rmdir "$MNT" 2>/dev/null; }
trap cleanup EXIT

mount -o loop,ro "$ISO" "$MNT" || { echo "挂载失败"; exit 2; }
SQ="$MNT/live/filesystem.squashfs"
if [ ! -f "$SQ" ]; then
  echo "✗ 找不到 /live/filesystem.squashfs"
  exit 2
fi
echo "✓ squashfs 已定位"

sqcat() { unsquashfs -cat "$SQ" "$1" 2>/dev/null; }

check_file() {
  local path="$1" label="$2"
  if unsquashfs -cat "$SQ" "$path" >/dev/null 2>&1; then
    echo "  ✓ $label"
  else
    echo "  ✗ $label 缺失 ($path)"
    FAIL=1
  fi
}

check_has() {
  local path="$1" pattern="$2" label="$3"
  local c
  c=$(sqcat "$path")
  if printf '%s' "$c" | grep -q "$pattern"; then
    echo "  ✓ $label"
  else
    echo "  ✗ $label (未找到: $pattern)"
    FAIL=1
  fi
}

check_no() {
  local path="$1" pattern="$2" label="$3"
  local c
  c=$(sqcat "$path")
  if printf '%s' "$c" | grep -qi "$pattern"; then
    echo "  ✗ $label (仍残留: $pattern)"
    FAIL=1
  else
    echo "  ✓ $label"
  fi
}

echo ""
echo "[1] Calamares 图形安装器品牌化"
check_file "etc/calamares/branding/yuting/branding.desc" "屿汀品牌描述文件"
check_has "etc/calamares/branding/yuting/branding.desc" "productName:.*屿汀 OS" "productName 为屿汀 OS"
check_has "etc/calamares/branding/yuting/branding.desc" "yuting-logo.png" "屿汀 Logo 已引用"
check_has "etc/calamares/settings.conf" "branding: yuting" "Calamares 启用屿汀品牌"
check_file "etc/calamares/branding/yuting/yuting-logo.png" "屿汀 Logo 图片"
check_file "etc/calamares/branding/yuting/welcome.png" "欢迎页图片"
check_file "etc/calamares/branding/yuting/slide1.png" "幻灯片图片"

echo ""
echo "[2] 安装器入口（无 Debian 字样）"
check_file "usr/share/applications/install-yuting.desktop" "屿汀安装器桌面入口"
check_has "usr/share/applications/install-yuting.desktop" "安装屿汀 OS" "安装器入口中文名"
check_file "usr/local/bin/install-yuting" "屿汀安装器启动脚本"
check_has "usr/local/bin/yuting-install-trigger" "yuting-install" "启动菜单安装项触发器"
if unsquashfs -cat "$SQ" "usr/share/applications/install-debian.desktop" >/dev/null 2>&1; then
  echo "  ✗ 仍残留 Debian 安装器入口"
  FAIL=1
else
  echo "  ✓ 无 Debian 安装器入口"
fi

echo ""
echo "[3] 国内软件源（yuting-mirror）"
check_file "usr/local/bin/yuting-mirror" "国内源切换工具"
check_has "usr/local/bin/yuting-mirror" "mirrors.tuna.tsinghua.edu.cn" "清华源为默认"
check_has "usr/local/bin/yuting-mirror" "aliyun" "可选阿里云源"
check_has "usr/local/bin/yuting-mirror" "华为\|huawei" "可选华为源"

echo ""
echo "[4] Win10 式桌面布局"
check_file "usr/local/bin/yuting-win10-setup" "桌面布局脚本"
check_has "usr/local/bin/yuting-win10-setup" "button-layout" "右上窗口按钮"
check_has "usr/local/bin/yuting-win10-setup" "app-menu-label.*开始" "开始菜单中文"
check_has "usr/local/bin/yuting-win10-setup" "nemo.desktop.*inode/directory" "资源管理器默认打开"

echo ""
echo "[5] 无 Debian 安装器内核"
if unsquashfs -cat "$SQ" "install/gtk/vmlinuz" >/dev/null 2>&1; then
  echo "  ✗ 残留 debian-installer"
  FAIL=1
else
  echo "  ✓ 无 debian-installer"
fi

echo ""
if [ "$FAIL" -eq 0 ]; then
  echo "=== 深度验收全部通过 ==="
else
  echo "=== 深度验收存在失败项 ==="
fi
exit "$FAIL"
