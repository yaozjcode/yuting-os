#!/usr/bin/env python3
"""生成屿汀 OS 原创桌面壁纸 + 系统 logo。

全部为程序化绘制的纯渐变/几何图形，不使用任何第三方图片、字体图形或
版权素材，因此输出文件不含任何第三方版权内容（CC0 / 随本项目 MIT 发布）。

字体仅用于 logo 上的文字（Noto Sans SC，SIL OFL 1.1，见 assets/fonts/OFL.txt）。
即使如此，logo 文字本身不构成字体分发。

用法: python3 tools/make_wallpapers.py [输出目录]
默认输出到 release/brand-assets/wallpapers/
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "release" / "brand-assets"
WP_DIR = OUT / "wallpapers"
WP_DIR.mkdir(parents=True, exist_ok=True)

W, H = 2560, 1440          # 2K，够清晰且体积可控
FONT_BD = ROOT / "assets" / "fonts" / "NotoSansSC-Bold.otf"
FONT_RG = ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf"

BRAND_BLUE = (30, 111, 216)
BRAND_DEEP = (14, 42, 90)


def load_font(path, size):
    """字体缺失时明确报错，绝不静默降级到系统商业字体。"""
    try:
        return ImageFont.truetype(str(path), size)
    except Exception as exc:
        raise SystemExit(
            f"[错误] 无法加载开源字体 {path}：{exc}\n"
            "请确认 assets/fonts/ 下的 Noto Sans SC 字体文件存在（SIL OFL 1.1）。"
        )


def vgradient(size, top, bottom):
    """垂直线性渐变。"""
    w, h = size
    base = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.point((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return base.resize((w, h), Image.BILINEAR)


def dgradient(size, c1, c2, angle=45):
    """对角线性渐变。先出小图再放大——渐变放大后完全平滑，速度提升几十倍。"""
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
    """柔和光晕。在小图上做模糊再放大合成，避免大图高斯模糊过慢。"""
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


def finish(img, name):
    p = WP_DIR / name
    img.convert("RGB").save(p, "PNG", optimize=True)
    print(f"  ✓ {name}  ({p.stat().st_size // 1024} KB)")


# ---------------------------------------------------------------- 壁纸 1
def wp_morning_mist():
    """晨雾蓝：浅蓝渐变（有明确蓝调，不惨白）+ 两个光晕。"""
    img = dgradient((W, H), (176, 210, 240), (236, 246, 255), angle=30).convert("RGBA")
    soft_glow(img, (int(W * 0.74), int(H * 0.26)), 560, (255, 255, 255), 150, 280)
    soft_glow(img, (int(W * 0.18), int(H * 0.80)), 660, (120, 178, 236), 80, 320)
    finish(img, "01-morning-mist.png")


# ---------------------------------------------------------------- 壁纸 2
def wp_mint():
    """薄荷青：青绿到浅青的渐变 + 大柔光。"""
    img = dgradient((W, H), (168, 224, 212), (232, 250, 246), angle=115).convert("RGBA")
    soft_glow(img, (int(W * 0.30), int(H * 0.25)), 560, (255, 255, 255), 130, 280)
    soft_glow(img, (int(W * 0.80), int(H * 0.72)), 640, (150, 226, 210), 80, 320)
    finish(img, "02-mint-breeze.png")


# ---------------------------------------------------------------- 壁纸 3
def wp_sunset():
    """暖霞：淡橙粉渐变（极浅，不刺眼）。"""
    img = dgradient((W, H), (252, 220, 204), (255, 246, 238), angle=60).convert("RGBA")
    soft_glow(img, (int(W * 0.68), int(H * 0.82)), 700, (255, 214, 190), 90, 340)
    soft_glow(img, (int(W * 0.18), int(H * 0.18)), 480, (255, 255, 255), 120, 240)
    finish(img, "03-sunset-glow.png")


# ---------------------------------------------------------------- 壁纸 4
def wp_pure_white():
    """极简线：近白底 + 淡蓝同心弧 + 细圆轮廓（有层次但克制）。"""
    img = Image.new("RGBA", (W, H), (246, 248, 251, 255))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 右上淡蓝大圆弧填充块（很淡，营造层次）
    cx1, cy1 = int(W * 0.80), int(H * 0.16)
    d.ellipse([cx1 - 760, cy1 - 760, cx1 + 760, cy1 + 760], fill=(206, 224, 245, 60))
    d.ellipse([cx1 - 560, cy1 - 560, cx1 + 560, cy1 + 560], fill=(246, 248, 251, 255))
    # 多层细弧线
    for i, r in enumerate([420, 540, 660, 780]):
        d.arc([cx1 - r, cy1 - r, cx1 + r, cy1 + r], start=100, end=300,
              fill=(30, 111, 216, 55 + i * 18), width=3)
    # 左下描边圆
    cx2, cy2 = int(W * 0.14), int(H * 0.78)
    d.ellipse([cx2 - 110, cy2 - 110, cx2 + 110, cy2 + 110],
              outline=(40, 60, 100, 40), width=2)
    d.ellipse([cx2 - 46, cy2 - 46, cx2 + 46, cy2 + 46], fill=(30, 111, 216, 30))
    img = Image.alpha_composite(img, layer)
    finish(img, "04-pure-lines.png")


# ---------------------------------------------------------------- 壁纸 5
def wp_deep_sea():
    """深海：深蓝渐变 + 星点（暗色壁纸，护眼）。"""
    img = dgradient((W, H), (16, 32, 64), (8, 18, 40), angle=100).convert("RGBA")
    soft_glow(img, (int(W * 0.70), int(H * 0.22)), 560, (46, 108, 190), 70, 300)
    rnd = random.Random(20261129)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.choice([1, 1, 1, 2, 2, 3])
        a = rnd.randint(40, 160)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 220, 255, a))
    img = Image.alpha_composite(img, layer)
    finish(img, "05-deep-sea.png")


# ---------------------------------------------------------------- 壁纸 6
def wp_violet():
    """紫罗兰：淡紫渐变（柔和清新）。"""
    img = dgradient((W, H), (210, 202, 242), (246, 243, 255), angle=40).convert("RGBA")
    soft_glow(img, (int(W * 0.75), int(H * 0.70)), 620, (206, 190, 246), 85, 320)
    soft_glow(img, (int(W * 0.20), int(H * 0.24)), 520, (255, 255, 255), 110, 260)
    finish(img, "06-violet-haze.png")


# ---------------------------------------------------------------- 壁纸 7
def wp_mountains():
    """远山：淡雅分层山峦剪影（用正弦叠加生成平滑山脊）。"""
    img = vgradient((W, H), (206, 228, 246), (250, 252, 255))
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img)
    layers = [
        (0.60, (178, 206, 234), 1.20, 0.30, 0.14, 0),
        (0.70, (146, 182, 220), 0.95, 0.42, 0.10, 90),
        (0.80, (112, 152, 200), 0.75, 0.55, 0.08, 210),
    ]
    for base_y, color, amp1, amp2, amp3, phase in layers:
        pts = [(0, H)]
        step = 6
        for x in range(0, W + step, step):
            nx = x / W
            y = (H * base_y
                 - H * amp1 * 0.055 * math.sin(nx * 2 * math.pi * 1.1 + phase)
                 - H * amp2 * 0.045 * math.sin(nx * 2 * math.pi * 2.3 + phase * 0.7)
                 - H * amp3 * 0.035 * math.sin(nx * 2 * math.pi * 4.1 + phase * 1.3))
            pts.append((x, y))
        pts.append((W, H))
        d.polygon(pts, fill=color + (255,))
    finish(img, "07-distant-hills.png")


# ---------------------------------------------------------------- 壁纸 8
def wp_grid():
    """几何网格：米白底 + 细网格 + 彩色圆点（有明确存在感但不喧闹）。"""
    img = Image.new("RGBA", (W, H), (247, 249, 251, 255))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    gap = 56
    for x in range(0, W, gap):
        d.line([(x, 0), (x, H)], fill=(30, 40, 60, 16), width=1)
    for y in range(0, H, gap):
        d.line([(0, y), (W, y)], fill=(30, 40, 60, 16), width=1)
    rnd = random.Random(11)
    palette = [(30, 111, 216), (70, 150, 214), (90, 190, 176), (240, 160, 120)]
    for _ in range(42):
        x = rnd.randrange(gap, W - gap, gap)
        y = rnd.randrange(gap, H - gap, gap)
        r = rnd.choice([10, 14, 18, 24, 30])
        c = rnd.choice(palette)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (rnd.randint(70, 130),))
    img = Image.alpha_composite(img, layer)
    finish(img, "08-geo-grid.png")


# ---------------------------------------------------------------- Logo
def _squircle_mask(S, n=5.0):
    """超椭圆遮罩。比 Pillow 的圆角矩形更柔和，接近 Win11 / macOS 图标观感。

    |x/a|^n + |y/b|^n = 1，n=5 时介于圆角矩形与圆之间，四角过渡自然。
    """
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


def _logo_tile(S):
    """图标底：深空蓝 → 电光蓝 对角渐变，右上高光 + 左下暗角。"""
    bg = dgradient((S, S), (38, 102, 238), (7, 16, 44), angle=50).convert("RGBA")
    bg = soft_glow(bg, (int(S * .70), int(S * .13)), int(S * .40), (175, 218, 255), 38, int(S * .28))
    bg = soft_glow(bg, (int(S * .08), int(S * 1.06)), int(S * .44), (0, 5, 18), 100, int(S * .24))
    return bg


def _logo_mark(S):
    """标记遮罩：一个开口圆环。

    环用「大圆减小圆」生成（不是 ImageDraw.arc(width=)），边缘绝对平滑、
    无 arc 的平头台阶。缺口用扇形精确裁切，切口沿半径方向，利落干净。

    缺口在右下 45°：既暗示 Yuting 的 Q，又像一轮尚未闭合的环——
    「启」而未满，留出继续生长的余地。
    """
    cx = cy = S / 2
    r_out = S * .272
    w = S * .086
    gap = 26.0

    ring = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(ring)
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=255)
    d.ellipse([cx - r_out + w, cy - r_out + w, cx + r_out - w, cy + r_out - w], fill=0)

    sec = Image.new("L", (S, S), 0)
    ImageDraw.Draw(sec).pieslice(
        [cx - r_out * 1.5, cy - r_out * 1.5, cx + r_out * 1.5, cy + r_out * 1.5],
        start=45 - gap / 2, end=45 + gap / 2, fill=255)

    return ImageChops.subtract(ring, sec)


def _render_logo(S, clip_mask):
    """合成完整图标：底 + 投影 + 白色微渐变标记，最后按 clip_mask 裁形状。"""
    tile = _logo_tile(S)
    mark = _logo_mark(S)

    # 投影：让标记在深色底上浮起来
    shadow = mark.filter(ImageFilter.GaussianBlur(S * .009))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (S, S), (0, 3, 12, 150)), (0, int(S * .008)), shadow)
    tile.alpha_composite(sh)

    # 标记本体：纯白到极淡蓝的纵向微渐变，避免死白、增加质感
    grad = dgradient((S, S), (255, 255, 255), (226, 238, 255), angle=90).convert("RGBA")
    tile.paste(grad, (0, 0), mark)

    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(tile, (0, 0), clip_mask)
    return out


def make_logo():
    """原创系统 logo：超椭圆底 + 开口圆环标记。

    完全由几何图形程序化生成，不含任何第三方图像素材，无版权风险。

    内部按 2 倍尺寸渲染再降采样：超椭圆遮罩是逐像素判定的硬边，
    直接输出会有阶梯锯齿，超采样后由 LANCZOS 自然抗锯齿。
    """
    SS = 2
    S = 1024
    S2 = S * SS

    # 方形圆角（超椭圆）版：桌面、应用菜单、安装器
    sq = _render_logo(S2, _squircle_mask(S2, n=5.0)).resize((S, S), Image.LANCZOS)
    p = OUT / "yuting-logo.png"
    sq.save(p, "PNG", optimize=True)
    print(f"  ✓ 系统 logo: yuting-logo.png ({p.stat().st_size // 1024} KB, {S}x{S})")

    # 圆形徽标版：头像、圆形图标槽位
    cmask = Image.new("L", (S2, S2), 0)
    ImageDraw.Draw(cmask).ellipse([0, 0, S2 - 1, S2 - 1], fill=255)
    circ = _render_logo(S2, cmask).resize((S, S), Image.LANCZOS)
    circ.save(OUT / "yuting-logo-round.png", "PNG", optimize=True)
    print("  ✓ 圆形徽标: yuting-logo-round.png")

    # 多尺寸图标：构建镜像里没有 ImageMagick 的 convert，若只靠 hook 现场缩放
    # 会退化成"只有 256 一份原图"。这里预生成，build-iso.sh 直接放进制定路径。
    ic_dir = OUT / "icons"
    ic_dir.mkdir(exist_ok=True)
    for sz in (16, 24, 32, 48, 64, 128, 256):
        sq.resize((sz, sz), Image.LANCZOS).save(
            ic_dir / f"yuting-logo-{sz}.png", "PNG", optimize=True)
    print(f"  ✓ 多尺寸图标 {len(list(ic_dir.glob('*.png')))} 个 → icons/")


def main():
    print("生成原创壁纸（纯渐变/几何，零第三方素材）…")
    wp_morning_mist()
    wp_mint()
    wp_sunset()
    wp_pure_white()
    wp_deep_sea()
    wp_violet()
    wp_mountains()
    wp_grid()
    print("生成系统 logo…")
    make_logo()
    print(f"全部完成，输出目录: {WP_DIR.parent}")


if __name__ == "__main__":
    main()
