# -*- coding: utf-8 -*-
"""从 brand_mark 生成网页用素材：favicon.svg（真矢量）+ og.png（1200x630）。

favicon 不用位图内嵌，而是按同一套参数算出多边形路径直接写 SVG，
保证 16px 到任意放大都锐利，且与系统图标严格同源。
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import brand_mark as bm  # noqa: E402

WEB = ROOT / "website"
FONT_BD = ROOT / "assets" / "fonts" / "NotoSansSC-Bold.otf"
FONT_RG = ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf"


def svg_favicon(path):
    N = 180                      # 路径采样步数
    cx = cy = 50.0
    r = bm.R_RATIO * 100
    w0, w1 = bm.W0_RATIO * 100, bm.W1_RATIO * 100
    a0, span = bm.A0, bm.SPAN

    outer, inner = [], []
    for i in range(N + 1):
        t = i / N
        th = math.radians(a0 + span * t)
        w = w0 + (w1 - w0) * t
        co, si = math.cos(th), math.sin(th)
        outer.append(((cx + (r + w / 2) * co), (cy + (r + w / 2) * si)))
        inner.append(((cx + (r - w / 2) * co), (cy + (r - w / 2) * si)))

    def pt(p):
        return f"{p[0]:.2f},{p[1]:.2f}"

    d = ["M " + pt(outer[0])] + ["L " + pt(p) for p in outer[1:]]
    d += ["L " + pt(p) for p in inner[::-1]]
    d.append("Z")

    # 两端圆头
    cap_s = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
    a1 = a0 + span
    cap_e = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="屿汀 OS">
  <defs>
    <linearGradient id="bg" x1=".12" y1="0" x2=".88" y2="1">
      <stop offset="0" stop-color="#2f74f5"/>
      <stop offset=".52" stop-color="#123a92"/>
      <stop offset="1" stop-color="#060e24"/>
    </linearGradient>
    <linearGradient id="fg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#deebff"/>
    </linearGradient>
  </defs>
  <rect width="100" height="100" rx="23" ry="23" fill="url(#bg)"/>
  <path d="{' '.join(d)}" fill="url(#fg)"/>
  <circle cx="{cap_s[0]:.2f}" cy="{cap_s[1]:.2f}" r="{w0 / 2:.2f}" fill="url(#fg)"/>
  <circle cx="{cap_e[0]:.2f}" cy="{cap_e[1]:.2f}" r="{w1 / 2:.2f}" fill="url(#fg)"/>
</svg>
'''
    path.write_text(svg, encoding="utf-8")
    print(f"✓ {path.relative_to(ROOT)}  ({len(svg)} 字节)")


def og_image(path):
    W, H = 1200, 630
    img = bm.dgradient((W, H), (14, 34, 86), (30, 92, 214), angle=52).convert("RGBA")
    img = bm.soft_glow(img, (980, 90), 420, (140, 195, 255), 44, 200)
    img = bm.soft_glow(img, (80, 640), 460, (0, 4, 18), 120, 180)

    mark = bm.mark_rgba(296)
    img.alpha_composite(mark, (110, 172))

    d = ImageDraw.Draw(img)
    fb = ImageFontCache(FONT_BD)
    fr = ImageFontCache(FONT_RG)
    d.text((470, 188), "屿汀 OS", font=fb.get(90), fill=(255, 255, 255))
    d.text((474, 320), "YUTING LINUX  1.0.3", font=fr.get(27), fill=(190, 214, 250))
    d.text((474, 382), "开箱即用的全中文桌面系统", font=fr.get(38), fill=(228, 238, 255))
    d.line([(474, 462), (1092, 462)], fill=(140, 178, 236), width=2)
    d.text((474, 488), "基于 Debian 12  ·  开源免费  ·  8 张原创壁纸  ·  多套指针主题",
           font=fr.get(23), fill=(172, 197, 236))

    img.convert("RGB").save(path, "PNG", optimize=True)
    print(f"✓ {path.relative_to(ROOT)}  ({path.stat().st_size // 1024} KB, {W}x{H})")


class ImageFontCache:
    def __init__(self, p):
        self.p = p
        self.c = {}

    def get(self, s):
        if s not in self.c:
            from PIL import ImageFont
            self.c[s] = ImageFont.truetype(str(self.p), s)
        return self.c[s]


if __name__ == "__main__":
    svg_favicon(WEB / "assets" / "favicon.svg")
    og_image(WEB / "assets" / "img" / "og.png")
