# -*- coding: utf-8 -*-
"""屿汀 OS 品牌标记（唯一素材源）。

标记定义：半径 0.256S 的开口环，笔画沿圆周从 0.086S 渐变到 0.058S，
缺口 38° 位于右侧偏下，两端圆头。

所有对外素材（图标、引导图、安装器图、壁纸、官网 favicon）都必须从这里出，
避免出现"源码改了、烤进 PNG 的文字没改"这类不一致。

纯几何程序化绘制，零第三方图像素材。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "release" / "brand-assets"

# 标记参数（按 1.0 = 画布边长的比例）
R_RATIO = .256
W0_RATIO = .086
W1_RATIO = .058
A0 = 58.0          # 起笔角度（图像坐标，0°=右，90°=下）
SPAN = 322.0       # 弧长，留 38° 缺口

TILE_C1 = (44, 108, 242)
TILE_C2 = (6, 14, 40)
MARK_C1 = (255, 255, 255)
MARK_C2 = (222, 235, 255)


# ------------------------------------------------------------------ 基础绘制
def dgradient(size, c1, c2, angle=45):
    """线性渐变。小图计算后放大，平滑且快。"""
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
    d = ImageDraw.Draw(layer)
    cx, cy = center[0] // scale, center[1] // scale
    r = max(radius // scale, 4)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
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


def disc(S, cx, cy, r):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    return m


# ------------------------------------------------------------------ 标记
def tapered_mask(S, r_ratio=R_RATIO, w0=W0_RATIO, w1=W1_RATIO, a0=A0, span=SPAN, steps=1400):
    """渐细开口环遮罩。两端圆头，笔画宽度线性过渡。"""
    cx = cy = S / 2.0
    r_mid = S * r_ratio
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    outer, inner = [], []
    for i in range(steps + 1):
        t = i / steps
        th = math.radians(a0 + span * t)
        w = S * (w0 + (w1 - w0) * t)
        co, si = math.cos(th), math.sin(th)
        outer.append((cx + (r_mid + w / 2) * co, cy + (r_mid + w / 2) * si))
        inner.append((cx + (r_mid - w / 2) * co, cy + (r_mid - w / 2) * si))
    d.polygon(outer + inner[::-1], fill=255)
    for t, w_r in ((0.0, w0), (1.0, w1)):
        th = math.radians(a0 + span * t)
        w = S * w_r
        x, y = cx + r_mid * math.cos(th), cy + r_mid * math.sin(th)
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    return m


def mark_rgba(S, shadow=True):
    """透明底标记：白色微渐变 + 柔和投影。用于叠在渐变背景上。"""
    S2 = S * 2
    m = tapered_mask(S2)
    layer = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", (S2, S2), (0, 3, 12, 120)),
                 (0, int(S2 * .006)), m.filter(ImageFilter.GaussianBlur(S2 * .008)))
        layer.alpha_composite(sh)
    grad = dgradient((S2, S2), MARK_C1, MARK_C2, angle=90).convert("RGBA")
    layer.paste(grad, (0, 0), m)
    return layer.resize((S, S), Image.LANCZOS)


def tile(S, c1=TILE_C1, c2=TILE_C2):
    bg = dgradient((S, S), c1, c2, angle=50).convert("RGBA")
    bg = soft_glow(bg, (int(S * .70), int(S * .12)), int(S * .40), (170, 215, 255), 40, int(S * .30))
    bg = soft_glow(bg, (int(S * .06), int(S * 1.08)), int(S * .46), (0, 4, 16), 110, int(S * .26))
    return bg


def icon(S, shape="squircle"):
    """完整图标：底 + 标记，按超椭圆或圆形裁切。内部 2 倍超采样。"""
    S2 = S * 2
    t = tile(S2)
    m = tapered_mask(S2)

    shadow = m.filter(ImageFilter.GaussianBlur(S2 * .010))
    sh = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (S2, S2), (0, 3, 12, 145)), (0, int(S2 * .007)), shadow)
    t.alpha_composite(sh)

    grad = dgradient((S2, S2), MARK_C1, MARK_C2, angle=90).convert("RGBA")
    t.paste(grad, (0, 0), m)

    if shape == "circle":
        clip = Image.new("L", (S2, S2), 0)
        ImageDraw.Draw(clip).ellipse([0, 0, S2 - 1, S2 - 1], fill=255)
    else:
        clip = squircle_mask(S2)

    out = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    out.paste(t, (0, 0), clip)
    return out.resize((S, S), Image.LANCZOS)


SIZES = (16, 24, 32, 48, 64, 128, 256, 512)


def write_all(verbose=True):
    """生成全套：1024 方形/圆形 + 多尺寸图标。返回生成清单。"""
    OUT.mkdir(parents=True, exist_ok=True)
    made = []

    p = OUT / "yuting-logo.png"
    icon(1024, "squircle").save(p, "PNG", optimize=True)
    made.append(("yuting-logo.png", p.stat().st_size))

    p = OUT / "yuting-logo-round.png"
    icon(1024, "circle").save(p, "PNG", optimize=True)
    made.append(("yuting-logo-round.png", p.stat().st_size))

    ic = OUT / "icons"
    ic.mkdir(exist_ok=True)
    base1024 = icon(1024, "squircle")
    for sz in SIZES:
        q = ic / f"yuting-logo-{sz}.png"
        (base1024 if sz == 1024 else base1024.resize((sz, sz), Image.LANCZOS)).save(
            q, "PNG", optimize=True)
        made.append((f"icons/yuting-logo-{sz}.png", q.stat().st_size))

    if verbose:
        for n, s in made:
            print(f"  ✓ {n}  ({s // 1024} KB)")
        print(f"  → {len(made)} 个文件")
    return made


if __name__ == "__main__":
    print("生成屿汀品牌图标…")
    write_all()
