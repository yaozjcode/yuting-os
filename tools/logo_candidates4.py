# -*- coding: utf-8 -*-
"""屿汀 logo 候选（第四轮）：开口环的四种收笔方式。

统一骨架：半径 ~0.256S 的环，约 40° 缺口，圆头收笔。
区别只在「笔画的粗细怎么变」和「缺口怎么切」——这是决定气质的地方。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops

import logo_candidates as base
from logo_candidates3 import tapered_arc

PRE = base.PRE


def render(fn, S):
    """把单遮罩函数适配成 base.render 需要的 (主, 次, 次透明度) 三元组。"""
    return base.render(lambda s: (fn(s), None, 0), S)


def arc_var(S, cx, cy, r_mid, a0, span, wfun, steps=1200, cap=True):
    """按 wfun(t) 变化的圆弧，t ∈ [0,1]。"""
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    pts_out, pts_in = [], []
    for i in range(steps + 1):
        t = i / steps
        th = math.radians(a0 + span * t)
        w = wfun(t)
        co, si = math.cos(th), math.sin(th)
        pts_out.append((cx + (r_mid + w / 2) * co, cy + (r_mid + w / 2) * si))
        pts_in.append((cx + (r_mid - w / 2) * co, cy + (r_mid - w / 2) * si))
    d.polygon(pts_out + pts_in[::-1], fill=255)
    if cap:
        for t in (0.0, 1.0):
            th = math.radians(a0 + span * t)
            w = wfun(t)
            x, y = cx + r_mid * math.cos(th), cy + r_mid * math.sin(th)
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    return m


def mk_weak_taper(S):
    """收笔渐细：起笔 0.086S，收笔 0.058S。克制的流动感。"""
    return arc_var(S, S / 2, S / 2, S * .256, 58.0, 322.0,
                   lambda t: S * (.086 - .028 * t))


def mk_strong_taper(S):
    """强渐细：0.096S → 0.046S。更有书法味，但小尺寸更脆。"""
    return arc_var(S, S / 2, S / 2, S * .256, 58.0, 322.0,
                   lambda t: S * (.096 - .050 * t))


def mk_crescent(S):
    """双头渐细：底部最厚、两端收细，像一道水湾。"""
    return arc_var(S, S / 2, S / 2, S * .256, 58.0, 322.0,
                   lambda t: S * (.050 + .042 * math.sin(math.pi * t) ** .55))


def mk_cut_ring(S):
    """斜切断口：环被一条斜线干净切开，两端是平的斜口，带方向感。"""
    cx = cy = S / 2.0
    r_out, w = S * .256, S * .078
    ring = ImageChops.subtract(base._disc(S, cx, cy, r_out),
                              base._disc(S, cx, cy, r_out - w))
    band = Image.new("L", (S, S), 0)
    bd = ImageDraw.Draw(band)
    bd.rectangle([cx, cy - S * .06, S * 2, cy + S * .06], fill=255)
    band = band.rotate(38, resample=Image.BICUBIC, center=(cx, cy))
    return ImageChops.subtract(ring, band)


def mk_orbit(S):
    """环 + 外置孤岛：环的缺口外落一颗小岛点，不压环。"""
    main = mk_weak_taper(S)
    cx = cy = S / 2.0
    th = math.radians(58.0 + 322.0 + 19.0)
    r = S * .256
    dot_r = S * .050
    dot = Image.new("L", (S, S), 0)
    dx, dy = cx + r * math.cos(th), cy + r * math.sin(th)
    ImageDraw.Draw(dot).ellipse([dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r], fill=255)
    return ImageChops.lighter(main, dot)


MARKS = [
    ("F1", "收笔渐细", mk_weak_taper),
    ("F2", "强渐细", mk_strong_taper),
    ("F3", "双头渐细", mk_crescent),
    ("F4", "斜切断口", mk_cut_ring),
    ("F5", "环 + 孤岛", mk_orbit),
]


def sheet():
    n = len(MARKS)
    W, H = 60 + 380 * (n - 1) + 340 + 60, 1120
    im = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(im)
    f_t, f_n, f_s = base.load_font(32), base.load_font(24), base.load_font(18)

    d.text((60, 42), "屿汀 OS · logo 候选（第四轮 · 收笔方案）", font=f_t, fill=(238, 244, 255))
    d.text((60, 90), "上排 340px · 中排 96px · 下排 16px 放大 8 倍 + 真实 16/32px",
           font=f_s, fill=(124, 150, 195))

    xs = [60 + 380 * i for i in range(n)]
    for i, (k, name, fn) in enumerate(MARKS):
        x = xs[i]
        big = render(fn, 340)
        im.paste(big, (x, 140), big)
        d.text((x, 496), f"{k}  {name}", font=f_n, fill=(212, 226, 248))
        s96 = render(fn, 96)
        im.paste(s96, (x, 544), s96)
        z = render(fn, 16).resize((128, 128), Image.NEAREST)
        im.paste(z, (x, 676), z)
        im.paste(render(fn, 16), (x + 142, 712))
        im.paste(render(fn, 32), (x + 174, 704))

    d.text((60, 848), "浅色背景（浅色任务栏 / 文件管理器 / 网页）", font=f_s, fill=(124, 150, 195))
    light = Image.new("RGB", (W - 120, 210), (242, 245, 250))
    im.paste(light, (60, 882))
    for i in range(n):
        x = xs[i]
        p = render(MARKS[i][2], 150)
        im.paste(p, (x + 4, 910), p)
        d.text((x + 168, 976), MARKS[i][0], font=f_n, fill=(58, 74, 98))
        im.paste(render(MARKS[i][2], 32), (x + 202, 974))

    p = PRE / "logo-candidates-4.png"
    im.save(p, "PNG", optimize=True)
    print("saved", p)


if __name__ == "__main__":
    sheet()
    for k, name, fn in MARKS:
        render(fn, 512).save(PRE / f"c4-{k}.png", "PNG", optimize=True)
    print("singles ok")
