#!/usr/bin/env python3
"""生成屿汀 OS 全套品牌图（原创绘制，不含任何第三方商标）。

产出目录由命令行参数指定，默认 release/brand-assets：
  - splash.png      ISOLINUX 启动背景（640x480）
  - welcome.png     Calamares 欢迎页背景（800x520）
  - slide1.png      Calamares 安装过程幻灯片（800x520）
  - product-wallpaper.png  品牌壁纸（1920x1080）

标记本身来自 tools/brand_mark.py —— 唯一素材源，图标与这些图必须同源，
否则会出现"源码改名了、烤进 PNG 的旧字还在"的不一致。

字体合规（重要）：
  只用随仓库附带的 Noto Sans SC（思源黑体，SIL OFL 1.1），字体在 assets/fonts/，
  许可证见同目录 OFL.txt。绝不回退到 Windows 商业字体（微软雅黑等）。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import brand_mark  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "release" / "brand-assets"
OUT.mkdir(parents=True, exist_ok=True)

BRAND_BLUE = (0x1E, 0x6F, 0xD8)
BRAND_DARK = (0x0E, 0x2A, 0x5A)
BRAND_LIGHT = (0xE8, 0xF1, 0xFD)
WHITE = (0xFF, 0xFF, 0xFF)

FONT_BD = ROOT / "assets" / "fonts" / "NotoSansSC-Bold.otf"
FONT_RG = ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf"


def font(path, size):
    # 故意不静默降级：字体缺失会明确报错，避免有人改动后偷偷用回商业字体
    if not Path(path).is_file():
        raise FileNotFoundError(
            f"开源字体缺失: {path}。请确认 assets/fonts/ 下的 Noto Sans SC "
            f"两个 OTF 文件齐全（SIL OFL 1.1）。禁止改用系统商业字体。"
        )
    return ImageFont.truetype(str(path), size)


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def paste_mark(img, cx, cy, size, shadow=True):
    """把品牌标记贴到 (cx, cy) 中心，size 为标记外接边长。"""
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    m = brand_mark.mark_rgba(size, shadow=shadow)
    img.alpha_composite(m, (int(cx - size / 2), int(cy - size / 2)))
    return img


# ---------- 1. ISOLINUX 启动图 640x480 ----------
img = gradient(640, 480, BRAND_DARK, BRAND_BLUE)
img = brand_mark.soft_glow(img, (470, 90), 260, (120, 180, 255), 40, 120)
img = paste_mark(img, 320, 148, 132)
d = ImageDraw.Draw(img)
d.text((320, 232), "屿汀 OS", font=font(FONT_BD, 42), fill=WHITE, anchor="mm")
d.text((320, 282), "YUTING LINUX  1.0.0", font=font(FONT_RG, 18), fill=BRAND_LIGHT, anchor="mm")
d.line([(180, 312), (460, 312)], fill=BRAND_LIGHT, width=2)
d.text((320, 420), "简单 · 顺手 · 自由", font=font(FONT_RG, 16), fill=BRAND_LIGHT, anchor="mm")
img.convert("RGB").save(OUT / "splash.png", "PNG", optimize=True)
print("✓ splash.png (640x480)")

# ---------- 2. Calamares 欢迎页 ----------
wel = gradient(800, 520, BRAND_DARK, BRAND_BLUE)
wel = brand_mark.soft_glow(wel, (700, 60), 300, (120, 180, 255), 42, 140)
wel = paste_mark(wel, 108, 106, 104)
wd = ImageDraw.Draw(wel)
wd.text((178, 84), "屿汀 OS", font=font(FONT_BD, 44), fill=WHITE, anchor="lm")
wd.text((178, 134), "YUTING LINUX", font=font(FONT_RG, 20), fill=BRAND_LIGHT, anchor="lm")
wd.line([(60, 196), (740, 196)], fill=BRAND_LIGHT, width=2)
wd.text((60, 250), "欢迎安装屿汀 OS", font=font(FONT_BD, 34), fill=WHITE)
wd.text((60, 312), "版本 1.0.0  ·  基于 Debian 12  ·  全中文桌面", font=font(FONT_RG, 20), fill=BRAND_LIGHT)
wd.text((60, 462), "系统与应用均为开源发布，详见随附许可证", font=font(FONT_RG, 14), fill=BRAND_LIGHT)
wel.convert("RGB").save(OUT / "welcome.png", "PNG", optimize=True)
print("✓ welcome.png (800x520)")

# ---------- 3. 安装幻灯片 ----------
sld = gradient(800, 520, BRAND_DARK, BRAND_BLUE)
sld = brand_mark.soft_glow(sld, (400, 120), 300, (120, 180, 255), 36, 150)
sld = paste_mark(sld, 400, 158, 150)
sd = ImageDraw.Draw(sld)
sd.text((400, 272), "正在安装屿汀 OS", font=font(FONT_BD, 32), fill=WHITE, anchor="mm")
sd.text((400, 322), "请稍候，正在为您配置系统…", font=font(FONT_RG, 18), fill=BRAND_LIGHT, anchor="mm")
sd.text((400, 470), "屿汀 OS · 简单 · 顺手 · 自由", font=font(FONT_RG, 14), fill=BRAND_LIGHT, anchor="mm")
sld.convert("RGB").save(OUT / "slide1.png", "PNG", optimize=True)
print("✓ slide1.png (800x520)")

# ---------- 4. 品牌壁纸 ----------
wp = gradient(1920, 1080, (8, 20, 48), (28, 86, 210))
wp = brand_mark.soft_glow(wp, (1400, 200), 700, (120, 180, 255), 40, 320)
wp = brand_mark.soft_glow(wp, (300, 1000), 700, (0, 6, 24), 90, 260)
wp = paste_mark(wp, 960, 430, 320)
pd = ImageDraw.Draw(wp)
pd.text((960, 660), "屿汀 OS", font=font(FONT_BD, 88), fill=WHITE, anchor="mm")
pd.text((960, 752), "YUTING LINUX  1.0.0", font=font(FONT_RG, 28), fill=BRAND_LIGHT, anchor="mm")
wp.convert("RGB").save(OUT / "product-wallpaper.png", "PNG", optimize=True)
print("✓ product-wallpaper.png (1920x1080)")

print("ALL_ASSETS_DONE ->", OUT.resolve())
