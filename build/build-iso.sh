#!/usr/bin/env bash
# 容器内执行：组装 live-build 配置并产出 ISO
set -euo pipefail

PROJECT="${PROJECT:-/work}"
EDITION="${EDITION:-open}"

if [[ ! -f "$PROJECT/config/editions/$EDITION.conf" ]]; then
  echo "未知 edition: $EDITION" >&2
  exit 2
fi

# shellcheck source=/dev/null
source "$PROJECT/config/common.sh"
# shellcheck source=/dev/null
source "$PROJECT/config/editions/$EDITION.conf"

WORK="$PROJECT/.build/$EDITION"
OUT="$PROJECT/release/artifacts"
mkdir -p "$WORK" "$OUT"

# 1. 组装 live-build 配置目录
rm -rf "$WORK/config"
mkdir -p "$WORK/config/package-lists" \
         "$WORK/config/hooks/normal" \
         "$WORK/config/includes.binary" \
         "$WORK/config/includes.chroot/etc/systemd/system" \
         "$WORK/config/includes.chroot/usr/local/lib/yuting" \
         "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses"

cp "$PROJECT/config/packages/base.list.chroot" \
   "$WORK/config/package-lists/0100-base.list.chroot"
cp "$PROJECT/config/packages/$EXTRA_PACKAGE_LIST" \
   "$WORK/config/package-lists/0200-edition.list.chroot"

# 桌面版：DESKTOP=1 时追加 XFCE 桌面包清单
if [[ "${DESKTOP:-0}" == "1" ]]; then
  cp "$PROJECT/config/packages/desktop.list.chroot" \
     "$WORK/config/package-lists/0300-desktop.list.chroot"
fi

cp "$PROJECT"/config/hooks/*.hook.chroot "$WORK/config/hooks/normal/"
chmod +x "$WORK"/config/hooks/normal/*.hook.chroot

# 引导层覆盖：屿汀 splash + 全中文菜单（live-build 从 config/bootloaders/ 读取，
# 优先级高于系统默认模板，且不受 binary_includes 重建影响）。
if [ -d "$PROJECT/config/bootloaders" ]; then
  mkdir -p "$WORK/config/bootloaders"
  cp -a "$PROJECT"/config/bootloaders/. "$WORK/config/bootloaders/"
fi

# 品牌素材：经 includes.chroot 放到 chroot 内的最终目标路径。
# 直接放最终位置而非集中目录——hook 与 includes 存在执行时序差，
# hook 里 cp 素材会失败（曾致构建中断），所以这里一步到位。
if [ -d "$PROJECT/release/brand-assets" ]; then
  A="$PROJECT/release/brand-assets"
  mkdir -p "$WORK/config/includes.chroot/etc/calamares/branding/yuting" \
           "$WORK/config/includes.chroot/usr/share/pixmaps" \
           "$WORK/config/includes.chroot/usr/share/backgrounds/yuting"
  # Calamares 品牌图片
  cp "$A/yuting-logo.png"  "$WORK/config/includes.chroot/etc/calamares/branding/yuting/"
  cp "$A/welcome.png"      "$WORK/config/includes.chroot/etc/calamares/branding/yuting/"
  cp "$A/slide1.png"       "$WORK/config/includes.chroot/etc/calamares/branding/yuting/"
  # 桌面安装器图标
  cp "$A/yuting-logo.png"  "$WORK/config/includes.chroot/usr/share/pixmaps/install-yuting.png"
  # 系统 logo（开始菜单/图标主题引用）
  cp "$A/yuting-logo.png"  "$WORK/config/includes.chroot/usr/share/pixmaps/yuting-logo.png"
  cp "$A/yuting-logo-round.png" "$WORK/config/includes.chroot/usr/share/pixmaps/yuting-logo-round.png" 2>/dev/null || true
  # 多尺寸图标：chroot 内没有 ImageMagick 的 convert，hook 现场缩放会退化成
  # "只有 256 一份原图"。这里用预生成的尺寸直接落位 hicolor 主题。
  if [ -d "$A/icons" ]; then
    for sz in 16 24 32 48 64 128 256; do
      d="$WORK/config/includes.chroot/usr/share/icons/hicolor/${sz}x${sz}/apps"
      mkdir -p "$d"
      cp "$A/icons/yuting-logo-${sz}.png" "$d/yuting-logo.png" 2>/dev/null || true
    done
  fi
  # 屿汀壁纸（品牌宣传图）
  cp "$A/product-wallpaper.png" "$WORK/config/includes.chroot/usr/share/backgrounds/yuting/yuting-wallpaper.png"
  # 8 张原创清新壁纸（纯渐变/几何，无第三方素材）
  if [ -d "$A/wallpapers" ]; then
    cp "$A"/wallpapers/*.png "$WORK/config/includes.chroot/usr/share/backgrounds/yuting/" 2>/dev/null || true
  fi
fi

# live-build 安装器阶段会读取 config/debian-installer/udeb_exclude；
# 不提供该文件时它会直接 sed 一个不存在的 exclude 文件而失败。
mkdir -p "$WORK/config/debian-installer"
: > "$WORK/config/debian-installer/udeb_exclude"

cp "$PROJECT/licenses/THIRD_PARTY.md" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/release/NOTICE.txt" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/release/SOURCES-OFFER.md" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/licenses/LICENSE-MIT.txt" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"

# 安装前必须同意的三份协议（Calamares license 模块读取）
mkdir -p "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/config/agreements/01-use.html" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/config/agreements/02-disclaimer.html" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"
cp "$PROJECT/config/agreements/03-privacy.html" \
   "$WORK/config/includes.chroot/usr/share/doc/yuting-licenses/"

# ISO 根目录合规文档（GPL 书面要约必须随镜像一眼可见 + 安全更新说明）
# includes.binary 内容会被 live-build 拷到 ISO 根目录。
cp "$PROJECT/release/SOURCES-OFFER.md" \
   "$WORK/config/includes.binary/SOURCES-OFFER.md"
cp "$PROJECT/README.md" \
   "$WORK/config/includes.binary/README.md"
cp "$PROJECT/docs/SECURITY.md" \
   "$WORK/config/includes.binary/SECURITY.md"
# 纠正 live-build 默认 README：原文案指向不存在的 sha256sum.txt，改为指向实际文件
cat > "$WORK/config/includes.binary/sha256sum.README" <<'EOF'
Integrity check: this image ships md5sum.txt (checksums of all files).
Verify manually with:  md5sum -c md5sum.txt
The ISO image SHA256 value is published in the Release page SHA256SUMS file.
EOF

# 自研代码层（MIT，纯开源版）
cp "$PROJECT/src/open/yuting-firstboot/firstboot.py" \
   "$WORK/config/includes.chroot/usr/local/lib/yuting/"
cp "$PROJECT/src/open/yuting-firstboot/yuting-firstboot.service" \
   "$WORK/config/includes.chroot/etc/systemd/system/"


# 2. 配置并构建
cd "$WORK"
# 使用短选项以兼容不同 live-build 版本的单复数差异；
# 不传 --mirror-source（live-build 不支持该参数）。
lb config \
  -d "$DEBIAN_SUITE" \
  -a "$TARGET_ARCH" \
  -b iso-hybrid \
  --archive-areas "main" \
  --firmware-chroot false \
  --firmware-binary false \
  --debian-installer none \
  --bootappend-live "boot=live components username=yuting hostname=yuting locales=zh_CN.UTF-8 lang=zh_CN.UTF-8 keyboard-layouts=us" \
  --iso-application "Yuting OS" \
  --iso-publisher "Yuting OS" \
  --iso-volume "YUTING_${EDITION_NAME}" \
  --mirror-binary "$DEBIAN_MIRROR" \
  --mirror-binary-security "$DEBIAN_SECURITY_MIRROR" \
  --mirror-chroot "$DEBIAN_MIRROR" \
  --mirror-chroot-security "$DEBIAN_SECURITY_MIRROR"

lb build

# 3. 收集产物
ISO_FILE="$(find "$WORK" -maxdepth 1 -type f -name '*.iso' | head -n 1)"
if [[ -z "$ISO_FILE" ]]; then
  echo "错误：lb build 没有产出 ISO" >&2
  exit 3
fi

if [[ "${DESKTOP:-0}" == "1" ]]; then
  ISO_NAME="yuting-${DISTRO_VERSION}-${EDITION_NAME}-desktop-${TARGET_ARCH}.iso"
else
  ISO_NAME="yuting-${DISTRO_VERSION}-${EDITION_NAME}-${TARGET_ARCH}.iso"
fi
cp "$ISO_FILE" "$OUT/$ISO_NAME"
(cd "$OUT" && sha256sum "$ISO_NAME" >> SHA256SUMS)

# 4. 合规报告（审计失败不阻断构建，但报告里会写明）
python3 "$PROJECT/tools/license_audit.py" "$PROJECT" --json > "$OUT/license-report.json" || true
python3 "$PROJECT/tools/sbom.py" "$PROJECT" --output "$OUT/sbom.json"

echo "ISO 已生成: $OUT/$ISO_NAME"
