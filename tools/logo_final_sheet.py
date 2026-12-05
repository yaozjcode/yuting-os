# -*- coding: utf-8 -*-
"""屿汀 logo 终选对比图（给用户拍板用）。排版按坐标严格计算，避免压字。"""
from PIL import Image, ImageDraw

import logo_candidates as base
from logo_candidates4 import mk_weak_taper, mk_strong_taper, mk_crescent, mk_cut_ring

PRE = base.PRE
OUT = base.OUT


def render(fn, S):
    return base.render(lambda s: (fn(s), None, 0), S)


OPTIONS = [
    ("①  收笔渐细", "均匀里带一点流动，最稳、最耐看", mk_weak_taper, True),
    ("②  强渐细", "收笔更细，动势强，小尺寸略脆", mk_strong_taper, False),
    ("③  双头渐细", "两端收细如一道水湾，水感最强", mk_crescent, False),
    ("④  斜切断口", "平口斜切，气质更硬朗、更工业", mk_cut_ring, False),
]

f_t = base.load_font(36)
f_n = base.load_font(25)
f_d = base.load_font(19)
f_s = base.load_font(17)
f_xs = base.load_font(15)

COL_W = 400
X0 = 60
ICON = 340

W = X0 + COL_W * 4 - (COL_W - ICON) + 60
H = 1000
im = Image.new("RGB", (W, H), (10, 15, 30))
d = ImageDraw.Draw(im)

d.text((X0, 40), "屿汀 OS · logo 终选", font=f_t, fill=(240, 245, 255))
d.text((X0, 92), "说编号就行；也可以提“再细一点 / 缺口再大一点 / 开口换到左上”这类微调",
       font=f_s, fill=(126, 152, 196))

cols = [X0 + COL_W * i for i in range(4)]

# ---- 大图
for i, (name, desc, fn, rec) in enumerate(OPTIONS):
    x = cols[i]
    big = render(fn, ICON)
    im.paste(big, (x, 134), big)
    d.text((x, 494), name, font=f_n, fill=(226, 236, 253))
    if rec:
        tw = d.textlength(name, font=f_n)
        d.rounded_rectangle([x + tw + 12, 492, x + tw + 74, 524], radius=6, fill=(58, 126, 255))
        d.text((x + tw + 24, 498), "推荐", font=f_d, fill=(255, 255, 255))
    d.text((x, 530), desc, font=f_d, fill=(139, 162, 202))

# ---- 小尺寸条：96 / 48 / 32 / 16，左侧起排，间距固定
d.text((X0, 592), "小尺寸实测（左 → 右：96 / 48 / 32 / 16 px）", font=f_s, fill=(126, 152, 196))
strip_y = 622
for i, (name, desc, fn, rec) in enumerate(OPTIONS):
    x = cols[i]
    cur = x
    for sz in (96, 48, 32, 16):
        p = render(fn, sz)
        im.paste(p, (cur, strip_y + (96 - sz) // 2), p)
        cur += sz + 16

# ---- 浅色背景
d.text((X0, 748), "浅色背景（浅色任务栏 / 文件管理器 / 网页）", font=f_s, fill=(126, 152, 196))
panel = Image.new("RGB", (W - 120, 150), (241, 244, 249))
im.paste(panel, (X0, 776))
for i, (name, desc, fn, rec) in enumerate(OPTIONS):
    p = render(fn, 92)
    im.paste(p, (cols[i] + 24, 802), p)
    p32 = render(fn, 32)
    im.paste(p32, (cols[i] + 140, 830), p32)
    d.text((cols[i] + 188, 838), name.split("  ")[1], font=f_xs, fill=(88, 104, 130))

# ---- 说明
d.text((X0, 946), "选定后我出全套：16~512 全套图标 + 圆形徽标 + 引导/安装器用图 + 官网 favicon，再一起打进 ISO",
       font=f_xs, fill=(104, 128, 168))

p = PRE / "logo-final-choice.png"
im.save(p, "PNG", optimize=True)
print("saved", p, im.size)

for i, (name, desc, fn, rec) in enumerate(OPTIONS):
    render(fn, 1024).save(PRE / f"final-{i + 1}.png", "PNG", optimize=True)
print("1024 previews ok")
