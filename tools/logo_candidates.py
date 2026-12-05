# -*- coding: utf-8 -*-
"""屿汀 OS logo 候选（第二轮）：圆盘 + 水线。

核心意象：屿（岛）浮在汀（水岸）上。
五个方向都在「一个实心圆 + 一条水的分界」这个极简骨架上做，
保证 16px 下仍是可辨识的单一剪影。

纯几何程序化绘制，零第三方素材。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "release" / "brand-assets"
PRE = OUT / "preview"
PRE.mkdir(parents=True, exist_ok=True)
FONT_PATH = str(ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf")


# ------------------------------------------------------------------ 基础
def dgradient(size, c1, c2, angle=45):
    """对角线性渐变。小图计算再放大，平滑且快（与壁纸脚本同法，无旋转裁切伪影）。"""
    w, h = size
    sw, sh = max(w // 10, 2), max(h // 10, 2)
    base = Image.new("RGB", (sw, sh))
    px = base.load()
    rad = math.radians(angle)
    dx, dy = math.cos(rad), math.sin(rad)
    denom = abs(dx) * sw + abs(dy) * sh
    for y in range(sh):
        for x in range(sw):
            t = min(max((x * dx + y * dy) / denom, 0.0), 1.0)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return base.resize((w, h), Image.BICUBIC)


def soft_glow(img, center, radius, color, alpha=90, blur=180):
    w, h = img.size
    scale = 4
    small = (max(w // scale, 8), max(h // scale, 8))
    layer = Image.new("RGBA", small, (0, 0, 0, 0))
    dd = ImageDraw.Draw(layer)
    cx, cy = center[0] // scale, center[1] // scale
    r = max(radius // scale, 4)
    dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(max(blur // scale, 3)))
    layer = layer.resize((w, h), Image.BICUBIC)
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    img.alpha_composite(layer)
    return img


def squircle_mask(S, n=5.0):
    m = Image.new("L", (S, S), 0)
    px = m.load()
    c = S / 2.0
    for y in range(S):
        dy = abs(y + 0.5 - c) / c
        if dy > 1.0:
            continue
        for x in range(S):
            dx = abs(x + 0.5 - c) / c
            if dx > 1.0:
                continue
            if dx ** n + dy ** n <= 1.0:
                px[x, y] = 255
    return m


def tile(S):
    bg = dgradient((S, S), (44, 108, 242), (6, 14, 40), angle=50).convert("RGBA")
    bg = soft_glow(bg, (int(S * .70), int(S * .12)), int(S * .40), (170, 215, 255), 40, int(S * .30))
    bg = soft_glow(bg, (int(S * .06), int(S * 1.08)), int(S * .46), (0, 4, 16), 110, int(S * .26))
    return bg


def _vgrad_mask(S, y0, y1, v0, v1):
    strip = Image.new("L", (1, S), 0)
    px = strip.load()
    span = max(1.0, y1 - y0)
    for y in range(S):
        t = (y - y0) / span
        t = 0.0 if t < 0 else (1.0 if t > 1 else t)
        px[0, y] = int(round(v0 + (v1 - v0) * t))
    return strip.resize((S, S), Image.BILINEAR)


def _disc(S, cx, cy, r):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    return m


# ------------------------------------------------------------------ 候选
def mark_slit(S):
    """水线切割：圆被一条水平留白切开，下半片下沉一点，像岛浮在水面。"""
    cx = cy = S / 2.0
    R = S * .262
    yw = cy + S * .055
    gt = S * .030          # 留白厚度
    drop = S * .026        # 下沉量

    disc = _disc(S, cx, cy, R)
    up = Image.new("L", (S, S), 0)
    lo = Image.new("L", (S, S), 0)
    ImageDraw.Draw(up).rectangle([0, 0, S, yw - gt / 2], fill=255)
    ImageDraw.Draw(lo).rectangle([0, yw + gt / 2, S, S], fill=255)
    up = ImageChops.multiply(disc, up)
    lo = ImageChops.multiply(disc, lo).transform((S, S), Image.AFFINE, (1, 0, 0, 0, 1, -drop))
    return up, lo, 255


def mark_wave(S):
    """波浪水线：切口是正弦波，下半片随波下沉。"""
    cx = cy = S / 2.0
    R = S * .262
    yw = cy + S * .050
    amp = S * .018
    lam = S * .80
    gt = S * .032
    drop = S * .024

    disc = _disc(S, cx, cy, R)
    up = Image.new("L", (S, S), 0)
    lo = Image.new("L", (S, S), 0)
    du, dl = ImageDraw.Draw(up), ImageDraw.Draw(lo)
    for x in range(S):
        y = yw + amp * math.sin(2 * math.pi * (x + .5) / lam - .6)
        du.rectangle([x, 0, x, y - gt / 2], fill=255)
        dl.rectangle([x, y + gt / 2, x, S], fill=255)
    up = ImageChops.multiply(disc, up)
    lo = ImageChops.multiply(disc, lo).transform((S, S), Image.AFFINE, (1, 0, 0, 0, 1, -drop))
    return up, lo, 255


def mark_reflect(S):
    """岛·倒影：上半为岛，下方压缩渐隐的倒影。"""
    cx = cy = S / 2.0
    R = S * .228
    yw = cy + S * .050
    gap = S * .016

    dome = _disc(S, cx, cy, R)
    cut = Image.new("L", (S, S), 0)
    ImageDraw.Draw(cut).rectangle([0, 0, S, yw], fill=255)
    dome = ImageChops.multiply(dome, cut)

    # 倒影：纵向压缩到 52%，渐隐
    ref = ImageChops.multiply(_disc(S, cx, cy, R), ImageChops.invert(cut))
    ref = ref.crop((0, int(yw), S, int(yw + R))).resize(
        (S, int(R * .52)), Image.BICUBIC)
    ghost = Image.new("L", (S, S), 0)
    ghost.paste(ref, (0, int(yw + gap)))
    ghost = ImageChops.multiply(ghost, _vgrad_mask(S, yw + gap, yw + gap + R * .60, 255, 0))
    return dome, ghost, .40


def mark_cradle(S):
    """弧抱岛：一段 290° 的开口弧从下方托住一颗岛点，开口朝上。"""
    cx = cy = S / 2.0
    r_out = S * .250
    w = S * .062
    dot_r = S * .066
    dot_cy = cy - S * .012

    ring = _disc(S, cx, cy, r_out)
    ring = ImageChops.subtract(ring, _disc(S, cx, cy, r_out - w))
    sec = Image.new("L", (S, S), 0)
    ImageDraw.Draw(sec).pieslice(
        [cx - r_out * 1.7, cy - r_out * 1.7, cx + r_out * 1.7, cy + r_out * 1.7],
        start=270 - 36, end=270 + 36, fill=255)
    ring = ImageChops.subtract(ring, sec)
    dot = _disc(S, cx, dot_cy, dot_r)
    return ImageChops.lighter(ring, dot), None, 0


def mark_mount(S):
    """圆角山岛 + 水线：一个圆角三角岛坐在水面上，下方一道平行水线。"""
    cx = cy = S / 2.0
    R = S * .250
    yw = cy + S * .098

    tri = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(tri)
    p = [(cx, cy - R), (cx + R * .96, yw), (cx - R * .96, yw)]
    d.polygon(p, fill=255)
    tri = tri.filter(ImageFilter.GaussianBlur(S * .026))
    tri = tri.point(lambda v: 255 if v > 140 else 0)
    tri = tri.filter(ImageFilter.GaussianBlur(S * .008))
    tri = tri.point(lambda v: 255 if v > 110 else 0)

    bar = Image.new("L", (S, S), 0)
    th = S * .026
    half = R * .60
    y = yw + S * .075
    ImageDraw.Draw(bar).rounded_rectangle(
        [cx - half, y - th / 2, cx + half, y + th / 2], radius=th / 2, fill=255)
    return tri, bar, .55


MARKS = [
    ("A", "水线切割", mark_slit),
    ("B", "波浪水线", mark_wave),
    ("C", "岛·倒影", mark_reflect),
    ("D", "弧抱岛", mark_cradle),
    ("E", "圆角山岛", mark_mount),
]


# ------------------------------------------------------------------ 合成
def render(fn, S, clip=None):
    S2 = S * 2
    main, second, smax = fn(S2)
    t = tile(S2)

    shadow = main.filter(ImageFilter.GaussianBlur(S2 * .010))
    sh = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (S2, S2), (0, 3, 12, 145)), (0, int(S2 * .007)), shadow)
    t.alpha_composite(sh)

    if second is not None and smax > 0:
        sa = second.point(lambda v: int(v * smax / 255.0))
        s2 = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
        s2.paste(Image.new("RGBA", (S2, S2), (0, 3, 12, 110)), (0, int(S2 * .007)), sa)
        t.alpha_composite(s2)

    grad = dgradient((S2, S2), (255, 255, 255), (222, 235, 255), angle=90).convert("RGBA")
    t.paste(grad, (0, 0), main)
    if second is not None and smax > 0:
        t.paste(grad, (0, 0), second.point(lambda v: int(v * smax / 255.0)))

    out = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    out.paste(t, (0, 0), clip if clip is not None else squircle_mask(S2))
    return out.resize((S, S), Image.LANCZOS)


def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def sheet():
    n = len(MARKS)
    W, H = 380 + 400 * (n - 1), 1120
    im = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(im)
    f_t, f_n, f_s = load_font(34), load_font(25), load_font(19)

    d.text((60, 42), "屿汀 OS · logo 候选（第二轮）", font=f_t, fill=(238, 244, 255))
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

    d.text((60, 862), "浅色背景下的表现（浅色任务栏 / 文件管理器 / 网页）", font=f_s, fill=(124, 150, 195))
    light = Image.new("RGB", (W - 120, 200), (242, 245, 250))
    im.paste(light, (60, 896))
    for i in range(n):
        x = xs[i]
        p = render(MARKS[i][2], 148)
        im.paste(p, (x + 10, 922), p)
        d.text((x + 176, 986), MARKS[i][0], font=f_n, fill=(58, 74, 98))
        im.paste(render(MARKS[i][2], 32), (x + 208, 984))

    p = PRE / "logo-candidates-2.png"
    im.save(p, "PNG", optimize=True)
    print("saved", p)


if __name__ == "__main__":
    sheet()
    for k, name, fn in MARKS:
        render(fn, 512).save(PRE / f"c2-{k}.png", "PNG", optimize=True)
    print("singles ok")
