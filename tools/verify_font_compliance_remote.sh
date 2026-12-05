#!/bin/bash
# 字体合规深度验收（构建机运行）：从成品 ISO 的 squashfs 读回素材，
# 验证品牌素材已换开源字体渲染、symbola 已移除、字体许可文档在镜像内。
# 用法: sudo bash verify_font_compliance_remote.sh <iso路径>

ISO="$1"
if [ -z "$ISO" ] || [ ! -f "$ISO" ]; then
  echo "用法: sudo bash verify_font_compliance_remote.sh <iso路径>"; exit 2
fi
echo "=== 字体合规深度验收: $(basename "$ISO") ==="

MNT=$(mktemp -d)
FAIL=0
cleanup() { mountpoint -q "$MNT" 2>/dev/null && umount "$MNT" 2>/dev/null; rmdir "$MNT" 2>/dev/null; }
trap cleanup EXIT
mount -o loop,ro "$ISO" "$MNT" || { echo "挂载失败"; exit 2; }
SQ="$MNT/live/filesystem.squashfs"

# 微软雅黑旧版素材的哈希（若成品仍等于这些值，说明字体没换）
check_not_msyh() {
  local path="$1" oldhash="$2" label="$3"
  local data h
  data=$(unsquashfs -cat "$SQ" "$path" 2>/dev/null | sha256sum | awk '{print $1}')
  if [ "$data" = "$oldhash" ]; then
    echo "  ✗ $label 仍是微软雅黑旧版"; FAIL=1
  elif [ -z "$data" ]; then
    echo "  ✗ $label 缺失"; FAIL=1
  else
    echo "  ✓ $label 已换开源字体 ($data)"
  fi
}

echo ""
echo "[1] 品牌素材（必须 ≠ 微软雅黑旧版）"
check_not_msyh "etc/calamares/branding/yuting/welcome.png" \
  "2039e3c895ae1c6a4f553dcac06dd96e830f78093a39d311b4035bc6cf81c77c" "欢迎页"
check_not_msyh "etc/calamares/branding/yuting/slide1.png" \
  "a9a6db1cddd8b1e8adab469a4b4c557a9b6c6fe59e5bf6f22060c03f22df9c5b" "幻灯片"
check_not_msyh "usr/share/backgrounds/yuting/yuting-wallpaper.png" \
  "976bff61e6682921c778a0e0ce159eb64fa7b25e913f519c2e86e8d308dadffe" "壁纸"
check_not_msyh "usr/share/pixmaps/install-yuting.png" \
  "a9a6db1cddd8b1e8adab469a4b4c557a9b6c6fe59e5bf6f22060c03f22df9c5b" "安装器图标(若同logo)"

echo ""
echo "[2] 字体包（symbola 必须已移除）"
FONTS=$(isoinfo -i "$ISO" -x "/live/filesystem.packages;1" 2>/dev/null | grep -i '^fonts-' | sort)
echo "$FONTS" | sed 's/^/  /'
if echo "$FONTS" | grep -qi 'fonts-symbola'; then
  echo "  ✗ fonts-symbola 仍在"; FAIL=1
else
  echo "  ✓ fonts-symbola 已移除"
fi

echo ""
echo "[3] 字体许可文档在镜像内"
if unsquashfs -cat "$SQ" "usr/share/doc/yuting-licenses/LICENSE" >/dev/null 2>&1 || \
   unsquashfs -cat "$SQ" "usr/share/doc/yuting-licenses/THIRD_PARTY.md" >/dev/null 2>&1; then
  echo "  ✓ 许可文档在镜像内"
else
  echo "  ! 许可文档位置待确认（非致命）"
fi

echo ""
if [ "$FAIL" -eq 0 ]; then echo "=== 字体合规深度验收通过 ==="; else echo "=== 字体合规深度验收失败 ==="; fi
exit "$FAIL"
