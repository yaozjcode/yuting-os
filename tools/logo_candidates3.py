# -*- coding: utf-8 -*-
"""屿汀 logo 候选（第三轮）：在「环」的骨架上加水的语意。

沿用一个已被认可的视觉语言（开口环，气质接近大厂系统图标），
再做三件事让它属于「屿汀」：渐细的笔画（水的流动）、缺口所在的位置（湾口）、
以及一个可选的岛点。

纯几何程序化绘制，零第三方素材。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

import logo_candidates as base

PRE = base.PRE
render = base.render


def tapered_arc(S, cx, cy, r_mid, w0, w1, a0, a1, steps=1200):
    """渐细圆弧：笔画宽度沿线从 w0 线性过渡到 w1，两端圆头。

    角度用图像坐标（y 向下），a0→a1 按数值递增方向绘制。
    """
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    span = (a1 - a0) % 360 or 360
    pts_out, pts_in = [], []
    for i in range(steps + 1):
        t = i / steps
        th = math.radians(a0 + span * t)
        w = w0 + (w1 - w0) * t
        co, si = math.cos(th), math.sin(th)
        pts_out.append((cx + (r_mid + w / 2) * co, cy + (r_mid + w / 2) * si))
        pts_in.append((cx + (r_mid - w / 2) * co, cy + (r_mid - w / 2) * si))
    d.polygon(pts_out + pts_in[::-1], fill=255)
    # 圆头
    for th, w in ((a0, w0), (a0 + span, w1)):
        r = math.radians(th)
        x, y = cx + r_mid * math.cos(r), cy + r_mid * math.sin(r)
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    return m


def mark_taper(S):
    """渐细开口环：粗端在下、细端收于右上，像一股被湾口截断的水流。"""
    cx = cy = S / 2.0
    r = S * .258
    w0, w1 = S * .092, S * .046
    a0 = 62.0                      # 起点（右下）
    a1 = a0 + 316.0                # 逆时针绕一圈，留 44° 缺口在右上
    return tapered_arc(S, cx, cy, r, w0, w1, a0, a1), None, 0


def mark_taper_dot(S):
    """渐细环 + 岛点：缺口处卧一颗岛点，环是湾、点是屿。"""
    cx = cy = S / 2.0
    r = S * .250
    main, _, _ = mark_taper(S)
    # 缺口中心 ≈ 62+316+22 = 400 → 40°(右下)。把点放在环心偏缺口方向
    th = math.radians(40)
    dr = r * .52
    dot = Image.new("L", (S, S), 0)
    ImageDraw.Draw(dot).ellipse(
        [cx + dr * math.cos(th) - S * .062, cy + dr * math.sin(th) - S * .062,
         cx + dr * math.cos(th) + S * .062, cy + dr * math.sin(th) + S * .062], fill=255)
    return ImageChops.lighter(main, dot), None, 0


def mark_waterline_ring(S):
    """环 + 水线：完整圆环被一条水平留白横切，下段下沉，如环浮于水面。"""
    cx = cy = S / 2.0
    r_out = S * .258
    w = S * .078
    yw = cy + S * .110
    gt = S * .030
    drop = S * .022

    ring = ImageChops.subtract(
        base._disc(S, cx, cy, r_out), base._disc(S, cx, cy, r_out - w))

    up = Image.new("L", (S, S), 0)
    lo = Image.new("L", (S, S), 0)
    ImageDraw.Draw(up).rectangle([0, 0, S, yw - gt / 2], fill=255)
    ImageDraw.Draw(lo).rectangle([0, yw + gt / 2, S, S], fill=255)
    up = ImageChops.multiply(ring, up)
    lo = ImageChops.multiply(ring, lo).transform((S, S), Image.AFFINE, (1, 0, 0, 0, 1, -drop))
    return ImageChops.lighter(up, lo), None, 0


def mark_bowl_dot(S):
    """湾与岛：一个开口朝上的渐细碗形弧，托住一颗岛点。"""
    cx = cy = S / 2.0
    r = S * .235
    w0, w1 = S * .050, S * .092
    a0, a1 = -22.0, 202.0          # 从右上绕过底部到左上，缺口 44° 朝上
    bowl = tapered_arc(S, cx, cy, r, w0, w1, a0, a1)
    dot = base._disc(S, cx, cy - S * .020, S * .108)
    return ImageChops.lighter(bowl, dot), None, 0


MARKS = [
    ("F", "渐细开口环", mark_taper),
    ("G", "环 + 岛点", mark_taper_dot),
    ("H", "环 + 水线", mark_waterline_ring),
    ("I", "湾托岛", mark_bowl_dot),
]


def sheet():
    n = len(MARKS)
    W, H = 60 + 400 * (n - 1) + 340 + 60, 1120
    im = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(im)
    f_t, f_n, f_s = base.load_font(34), base.load_font(25), base.load_font(19)

    d.text((60, 42), "屿汀 OS · logo 候选（第三轮）", font=f_t, fill=(238, 244, 255))
    d.text((60, 94), "上排 340px 观感 · 中排 96px · 下排 16px 放大 8 倍 + 真实 16/32px",
           font=f_s, fill=(124, 150, 195))

    xs = [60 + 400 * i for i in range(n)]
    for i, (k, name, fn) in enumerate(MARKS):
        x = xs[i]
        big = render(fn, 340)
        im.paste(big, (x, 148), big)
        d.text((x, 505), f"{k}  {name}", font=f_n, fill=(212, 226, 248))
        s96 = render(fn, 96)
        im.paste(s96, (x, 556), s96)
        z = render(fn, 16).resize((128, 128), Image.NEAREST)
        im.paste(z, (x, 690), z)
        im.paste(render(fn, 16), (x + 150, 726))
        im.paste(render(fn, 32), (x + 182, 718))

    d.text((60, 862), "浅色背景下的表现（浅色任务栏 / 文件管理器 / 网页）",
           font=f_s, fill=(124, 150, 195))
    light = Image.new("RGB", (W - 120, 200), (242, 245, 250))
    im.paste(light, (60, 896))
    for i in range(n):
        x = xs[i]
        p = render(MARKS[i][2], 148)
        im.paste(p, (x + 10, 922), p)
        d.text((x + 176, 986), MARKS[i][0], font=f_n, fill=(58, 74, 98))
        im.paste(render(MARKS[i][2], 32), (x + 208, 984))

    p = PRE / "logo-candidates-3.png"
    im.save(p, "PNG", optimize=True)
    print("saved", p)


if __name__ == "__main__":
    sheet()
    for k, name, fn in MARKS:
        render(fn, 512).save(PRE / f"c3-{k}.png", "PNG", optimize=True)
    print("singles ok")
