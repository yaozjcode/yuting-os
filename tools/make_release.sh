#!/usr/bin/env bash
# 生成对外发布包：源码 / 合规文档 / 校验和（纯开源版）
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

OUT="$ROOT/release/artifacts"
mkdir -p "$OUT"
BUNDLE="$OUT/yuting-release-open"
rm -rf "$BUNDLE"
mkdir -p "$BUNDLE"

echo "==> 许可证审计"
if ! python3 "$ROOT/tools/license_audit.py" "$ROOT" --json > "$BUNDLE/license-report.json"; then
  echo "审计发现 RED 风险项，禁止发布。请查看 $BUNDLE/license-report.json" >&2
  exit 1
fi

echo "==> 生成 SBOM"
python3 "$ROOT/tools/sbom.py" "$ROOT" --output "$BUNDLE/sbom.json"

cp "$ROOT/release/SOURCES-OFFER.md" "$BUNDLE/"
cp "$ROOT/release/NOTICE.txt" "$BUNDLE/"
cp "$ROOT/licenses/THIRD_PARTY.md" "$BUNDLE/"

echo "==> 打包源码（排除构建缓存与历史归档）"
tar -czf "$BUNDLE/yuting-linux-source-open.tar.gz" \
    -C "$(dirname "$ROOT")" \
    --exclude='.build' \
    --exclude='_archive' \
    --exclude='*.iso' \
    "$(basename "$ROOT")"

(cd "$BUNDLE" && sha256sum * > SHA256SUMS)
echo "发布包已生成: $BUNDLE"
