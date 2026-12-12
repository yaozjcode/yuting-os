# -*- coding: utf-8 -*-
"""把新 logo 合成到"真实使用场景"里，便于确认观感。

场景：桌面壁纸 + 底部任务栏 + 开始菜单面板。图标按真实像素尺寸使用（32/40/60），
不是等比放大。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import brand_mark as bm  # noqa: E402

A = ROOT / "release" / "brand-assets"
FONT_BD = ROOT / "assets" / "fonts" / "NotoSansSC-Bold.otf"
FONT_RG = ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf"

_fc = {}


def f(path, size):
    k = (str(path), size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(str(path), size)
    return _fc[k]


W, H = 1440, 810
TASKBAR = 54

wp = Image.open(A / "product-wallpaper.png").convert("RGB").resize((W, H), Image.LANCZOS)
im = wp.convert("RGBA")

# ------------------------------------------------------------------ 开始菜单
PANEL_W, PANEL_H = 420, 392
px = 14
py = H - TASKBAR - PANEL_H - 10

panel = Image.new("RGBA", (PANEL_W, PANEL_H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle([0, 0, PANEL_W - 1, PANEL_H - 1], radius=14, fill=(26, 30, 40, 238))
pd.rounded_rectangle([0, 0, PANEL_W - 1, PANEL_H - 1], radius=14,
                     outline=(255, 255, 255, 26), width=1)

panel.alpha_composite(bm.icon(40), (22, 18))
pd.text((74, 22), "屿汀 OS", font=f(FONT_BD, 17), fill=(240, 245, 255))
pd.text((74, 44), "YUTING LINUX 1.0.3", font=f(FONT_RG, 10), fill=(140, 164, 204))

pd.rounded_rectangle([22, 74, PANEL_W - 22, 108], radius=8, fill=(40, 46, 60, 220))
pd.text((38, 83), "搜索应用与文件", font=f(FONT_RG, 12), fill=(130, 152, 190))

TILE, GAP = 86, 12
gx0, gy0 = 22, 128
PITCH_X = TILE + GAP
PITCH_Y = 118
neutral = [(64, 120, 220), (120, 96, 200), (52, 150, 140), (196, 120, 72),
           (90, 100, 118), (150, 76, 110), (58, 130, 190)]
names = ["屿汀中心", "浏览器", "文件", "终端", "设置", "商店", "截图", "计算器"]

for i in range(8):
    r, c = divmod(i, 4)
    x = gx0 + c * PITCH_X
    y = gy0 + r * PITCH_Y
    if i == 0:
        panel.alpha_composite(bm.icon(60), (x + (TILE - 60) // 2, y + 2))
    else:
        pd.rounded_rectangle([x + 7, y + 8, x + TILE - 7, y + TILE - 8],
                             radius=13, fill=neutral[i - 1] + (255,))
        pd.ellipse([x + 27, y + 28, x + 59, y + 60], fill=(255, 255, 255, 46))
    tw = pd.textlength(names[i], font=f(FONT_RG, 11))
    pd.text((x + (TILE - tw) / 2, y + 82), names[i], font=f(FONT_RG, 11), fill=(206, 220, 240))

pd.line([(22, PANEL_H - 44), (PANEL_W - 22, PANEL_H - 44)], fill=(255, 255, 255, 20), width=1)
pd.ellipse([24, PANEL_H - 34, 46, PANEL_H - 12], fill=(64, 120, 220, 255))
pd.text((30, PANEL_H - 31), "屿", font=f(FONT_BD, 10), fill=(255, 255, 255))
pd.text((56, PANEL_H - 30), "屿汀用户", font=f(FONT_RG, 12), fill=(220, 232, 250))

# 面板投影
sh = Image.new("RGBA", (PANEL_W + 80, PANEL_H + 80), (0, 0, 0, 0))
sh.paste(Image.new("RGBA", (PANEL_W, PANEL_H), (0, 0, 0, 150)), (40, 40))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (px - 40, py - 34))
im.alpha_composite(panel, (px, py))

# ------------------------------------------------------------------ 任务栏
bar = Image.new("RGBA", (W, TASKBAR), (16, 19, 27, 216))
im.alpha_composite(bar, (0, H - TASKBAR))

# 半透明元素必须画在独立图层：直接往 RGBA 底图上以 alpha 填充会覆盖掉底图
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
od.rounded_rectangle([8, H - TASKBAR + 6, 50, H - 6], radius=8, fill=(255, 255, 255, 26))
od.rounded_rectangle([W - 42, H - TASKBAR + 18, W - 22, H - TASKBAR + 36], radius=3,
                     fill=(255, 255, 255, 40))
im.alpha_composite(ov)

im.alpha_composite(bm.icon(32), (13, H - TASKBAR + 11))

d = ImageDraw.Draw(im)
x = 62
for i in range(5):
    d.rounded_rectangle([x, H - TASKBAR + 11, x + 32, H - TASKBAR + 43],
                        radius=8, fill=neutral[i] + (255,))
    d.ellipse([x + 10, H - TASKBAR + 21, x + 22, H - TASKBAR + 33], fill=(255, 255, 255, 50))
    x += 44

d.text((W - 112, H - TASKBAR + 11), "19:32", font=f(FONT_RG, 12), fill=(226, 234, 248))
d.text((W - 112, H - TASKBAR + 29), "2026/11/29", font=f(FONT_RG, 10), fill=(160, 178, 206))

im.convert("RGB").save(ROOT / ".build" / "mock-desktop.png", "PNG", optimize=True)
print("saved .build/mock-desktop.png", im.size)
