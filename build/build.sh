#!/usr/bin/env bash
# 宿主机入口：在 Docker 中构建屿汀 OS ISO（纯开源版）
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DESKTOP="${1:-1}"

if [[ "$DESKTOP" != "0" && "$DESKTOP" != "1" ]]; then
  echo "用法: bash build/build.sh [desktop]" >&2
  echo "  desktop: 1=完整桌面版（默认）, 0=仅基础系统" >&2
  exit 2
fi

if ! docker info >/dev/null 2>&1; then
  echo "错误：Docker 守护进程未运行。请先启动 Docker（Linux: sudo systemctl start Docker；Windows/macOS: 启动 Docker Desktop）。" >&2
  exit 1
fi

echo "==> 构建镜像构建环境..."
docker build --progress=plain -f "$ROOT/build/Dockerfile" -t yuting-linux-builder:1.0 "$ROOT"

echo "==> 构建开源版 ISO (desktop=$DESKTOP)..."
docker run --rm \
  -e EDITION=open \
  -e DESKTOP="$DESKTOP" \
  -e PROJECT=/work \
  -v "$ROOT:/work" \
  yuting-linux-builder:1.0 \
  bash /work/build/build-iso.sh

echo "==> 完成。产物在 $ROOT/release/artifacts/"
