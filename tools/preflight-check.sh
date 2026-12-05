#!/usr/bin/env bash
# Yuting OS pre-release consistency check.
# Run on the source tree before building/releasing. ASCII output only.
# Usage: bash tools/preflight-check.sh [source_root]
set -u
ROOT="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT" || exit 1
FAIL=0
ok(){ echo "PASS  $1"; }
bad(){ echo "FAIL  $1"; FAIL=1; }

echo "== Preflight: $ROOT =="

# 1. license header consistency
F=src/open/yuting-firstboot/firstboot.py
[ -f "$F" ] || { bad "firstboot.py missing"; }
if [ -f "$F" ]; then
  grep -q '^# SPDX-License-Identifier: MIT$' "$F" && ok "firstboot SPDX MIT-only" || bad "firstboot SPDX not MIT-only"
  grep -q 'GPL' "$F" && bad "firstboot contains GPL" || ok "firstboot no GPL"
fi

# 2. product name consistency (exclude history docs and tools)
HITS=$(grep -rl 'Linux' --include='*.chroot' --include='*.desc' --include='*.desktop' --include='*.conf' config/ 2>/dev/null | xargs -r grep -l 'Yuting Linux\|Linux 1.0' 2>/dev/null | wc -l)
[ "$HITS" -eq 0 ] && ok "no old brand in config" || bad "old brand in config ($HITS files)"

# 3. required files
for f in LICENSE NOTICE.md CONTRIBUTORS.md README.md docs/SECURITY.md \
         release/SOURCES-OFFER.md release/NOTICE.txt \
         config/agreements/01-use.html config/agreements/02-disclaimer.html config/agreements/03-privacy.html \
         config/hooks/0460-agreements.hook.chroot; do
  [ -f "$f" ] && ok "exists $f" || bad "missing $f"
done

# 4. sources offer contents (3-year + repo URLs, no placeholder/email)
SO=release/SOURCES-OFFER.md
if [ -f "$SO" ]; then
  grep -q 'three years' "$SO" || grep -q '至少三年' "$SO" && ok "offer 3-year" || bad "offer missing 3-year"
  grep -q 'github.com' "$SO" && grep -q 'gitee.com' "$SO" && ok "offer both repos" || bad "offer missing repos"
  grep -q '请填写' "$SO" && bad "offer has placeholder" || ok "offer no placeholder"
fi

# 5. disclaimer third clause present
grep -q '重大过失' config/agreements/02-disclaimer.html && ok "disclaimer 506 exception" || bad "disclaimer missing 506 clause"

# 6. no real identity leak in public docs
PII=$(grep -rniE '身份证|手机[号码]|@[a-z]+\.(com|cn)|[0-9]{11}' README.md docs/ CONTRIBUTORS.md 2>/dev/null | grep -viE '举报|请勿|不要|不得|隐私|保护|不留|无' | wc -l)
[ "$PII" -eq 0 ] && ok "no obvious PII in public docs" || bad "possible PII ($PII hits, review manually)"

echo "== RESULT: $([ $FAIL -eq 0 ] && echo ALL_PASS || echo HAS_FAIL) =="
exit $FAIL
