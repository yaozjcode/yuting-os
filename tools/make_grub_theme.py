# -*- coding: utf-8 -*-
"""生成 GRUB 引导主题素材：1024x768 背景图 + theme.txt + 九宫格选中态。

构图约定：左半区整列留白给菜单（菜单从 top 20% 排下来），品牌信息压到右下角，
右中偏上放一枚极淡的大号标记水印，避免与菜单文字打架。

纯几何 + Noto Sans SC（SIL OFL 1.1）绘制，零第三方素材。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import brand_mark as bm  # noqa: E402

A = ROOT / "release" / "brand-assets"
TH = A / "grub-theme"
FBD = ROOT / "assets" / "fonts" / "NotoSansSC-Bold.otf"
FRG = ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf"

W, H = 1024, 768


def make_background():
    img = bm.dgradient((W, H), (7, 17, 42), (28, 88, 205), angle=56).convert("RGBA")
    img = bm.soft_glow(img, (900, 80), 480, (135, 190, 255), 36, 230)
    img = bm.soft_glow(img, (40, 780), 520, (0, 4, 16), 120, 210)

    # 右侧极淡水印
    mark = bm.mark_rgba(430, shadow=False)
    mark.putalpha(mark.split()[3].point(lambda v: int(v * 0.10)))
    img.alpha_composite(mark, (560, 150))

    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(str(FBD), 27)
    f2 = ImageFont.truetype(str(FRG), 14)

    # 右下角品牌块（右对齐到 x=966）
    right = 966
    d.text((right, 604), "屿汀 OS 1.0.3", font=f1, fill=(255, 255, 255), anchor="ra")
    d.text((right, 648), "YUTING LINUX", font=f2, fill=(178, 204, 244), anchor="ra")
    d.line([(right - 208, 672), (right, 672)], fill=(140, 178, 236), width=2)
    d.text((right, 686), "简单 · 顺手 · 自由", font=f2, fill=(178, 204, 244), anchor="ra")

    img.convert("RGB").save(A / "splash-grub.png", "PNG", optimize=True)
    print(f"✓ splash-grub.png ({(A / 'splash-grub.png').stat().st_size // 1024} KB)")


def rounded_png(path, w, h, radius, fill):
    """生成带圆角的半透明小图，供九宫格拉伸使用。"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=fill)
    im.save(path, "PNG", optimize=True)


def make_pixmaps():
    TH.mkdir(parents=True, exist_ok=True)
    fill = (255, 255, 255, 26)
    r = 8
    # 中心与四边：实色块，拉伸填充
    rounded_png(TH / "select_c.png", 16, 16, 0, fill)
    rounded_png(TH / "select_n.png", 16, r, 0, fill)
    rounded_png(TH / "select_s.png", 16, r, 0, fill)
    rounded_png(TH / "select_w.png", r, 16, 0, fill)
    rounded_png(TH / "select_e.png", r, 16, 0, fill)
    # 四角：只画圆角那一块
    for name, (ax, ay) in (("nw", (0, 0)), ("ne", (1, 0)), ("sw", (0, 1)), ("se", (1, 1))):
        im = Image.new("RGBA", (r, r), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 2 * r - 1, 2 * r - 1], radius=r, fill=fill)
        box = (0, 0, r, r) if ax == 0 and ay == 0 else \
              (r, 0, 2 * r, r) if ax == 1 and ay == 0 else \
              (0, r, r, 2 * r) if ax == 0 and ay == 1 else (r, r, 2 * r, 2 * r)
        im.paste(im.crop(box), (0, 0))
        im.save(TH / f"select_{name}.png", "PNG", optimize=True)

    print(f"✓ 九宫格 {len(list(TH.glob('select_*.png')))} 张")


THEME = '''# 屿汀 OS GRUB 主题
title-text: "启动菜单"
desktop-image: "../splash-grub.png"
title-color: "#ffffff"
title-font: "Yuting Sans 24"
message-font: "Yuting Sans 16"
terminal-font: "Yuting Sans 16"

+ boot_menu {
    left = 8%
    top = 24%
    width = 46%
    height = 54%
    item_font = "Yuting Sans 16"
    item_color = "#aebfe0"
    selected_item_color = "#ffffff"
    selected_item_font = "Yuting Sans 16"
    item_height = 42
    item_padding = 16
    item_spacing = 8
    icon_width = 0
    icon_height = 0
    item_icon_space = 0
    selected_item_pixmap_style = "select_*.png"
}

+ label {
    left = 8%
    top = 80%
    width = 50%
    height = 22
    text = "未操作将自动启动第一项"
    align = "left"
    color = "#7f97bd"
    font = "Yuting Sans 16"
}

+ label {
    left = 8%
    top = 88%
    width = 60%
    height = 22
    text = "↑↓ 选择      Enter 启动      e 编辑启动参数      c 命令行"
    align = "left"
    color = "#9db4d8"
    font = "Yuting Sans 16"
}
'''



def make_theme():
    (TH / "theme.txt").write_text(THEME, encoding="utf-8")
    print("✓ theme.txt")


if __name__ == "__main__":
    TH.mkdir(parents=True, exist_ok=True)
    make_background()
    make_pixmaps()
    make_theme()
