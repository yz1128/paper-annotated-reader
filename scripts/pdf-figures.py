#!/usr/bin/env python3
"""
从论文 PDF 批量导插图：按「页 + pt 框」裁切，自动按非白包围盒再收一道白边。

用法:
    python scripts/pdf-figures.py paper.pdf <outdir> \
        --fig "fig1=4:88,84,534,348" --fig "fig2=6:86,82,292,312" \
        [--dpi 210] [--quality 88] [--pad 4] [--thr 246]

    页号从 1 开始；框按 PDF 点（pt）给，顺序 x0,y0,x1,y1。
    输出 <outdir>/fig1.jpg（体积优先，单文件 html 要内联）。

为什么要 bbox 再裁：整块页面区域裁下来的图四周仍有纸白，暗色档下会变成一块发光的白卡片。
为什么不能只按「图注上一行」截止：KM 图的 ≤median/>median 图例常排在坐标轴标签下方，会丢。
所以脚本裁完仍要人眼看一眼图例、色块、p 值是否齐全。
"""
import argparse
import os
import sys

try:
    import pymupdf
except ImportError:
    sys.exit("FAIL 缺 pymupdf：pip install pymupdf")


def white_bbox(pix, thr):
    """返回 (left, top, right, bot, w, h)：非白像素的包围盒（像素坐标）。"""
    w, h, n = pix.width, pix.height, pix.n
    s = pix.samples

    def row_white(y):
        base = y * w * n
        for x in range(0, w * n, n):
            if s[base + x] < thr or s[base + x + 1] < thr or s[base + x + 2] < thr:
                return False
        return True

    def col_white(x):
        for y in range(h):
            i = (y * w + x) * n
            if s[i] < thr or s[i + 1] < thr or s[i + 2] < thr:
                return False
        return True

    top = 0
    while top < h - 1 and row_white(top):
        top += 1
    bot = h - 1
    while bot > top and row_white(bot):
        bot -= 1
    left = 0
    while left < w - 1 and col_white(left):
        left += 1
    right = w - 1
    while right > left and col_white(right):
        right -= 1
    return left, top, right, bot, w, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("outdir")
    ap.add_argument("--fig", action="append", required=True,
                    help="name=PAGE:x0,y0,x1,y1，可重复；PAGE 从 1 开始，坐标单位 pt")
    ap.add_argument("--dpi", type=int, default=210)
    ap.add_argument("--quality", type=int, default=88)
    ap.add_argument("--pad", type=float, default=4.0, help="收白边后保留的边距（pt）")
    ap.add_argument("--thr", type=int, default=246, help="判白阈值，0-255")
    ap.add_argument("--no-trim", action="store_true", help="只按给的小框裁，不再收白边")
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf)
    os.makedirs(a.outdir, exist_ok=True)
    k = 72.0 / a.dpi

    for spec in a.fig:
        name, _, rest = spec.partition("=")
        page_s, _, box_s = rest.partition(":")
        try:
            page = int(page_s) - 1
            x0, y0, x1, y1 = (float(v) for v in box_s.split(","))
        except ValueError:
            sys.exit(f"FAIL 无法解析 --fig {spec}（应形如 fig1=4:88,84,534,348）")
        if not (0 <= page < len(doc)):
            sys.exit(f"FAIL {name}: 页号 {page + 1} 超出 1..{len(doc)}")

        box = pymupdf.Rect(x0, y0, x1, y1)
        pix = doc[page].get_pixmap(clip=box, dpi=a.dpi)
        if not a.no_trim:
            l, t, r, b, _, _ = white_bbox(pix, a.thr)
            if (l, t, r, b) != (0, 0, pix.width - 1, pix.height - 1):
                box = pymupdf.Rect(x0 + l * k - a.pad, y0 + t * k - a.pad,
                                   x0 + r * k + a.pad, y0 + b * k + a.pad)
                pix = doc[page].get_pixmap(clip=box, dpi=a.dpi)

        out = os.path.join(a.outdir, name + ".jpg")
        pix.save(out, jpg_quality=a.quality)
        print(f"{name}: {pix.width}x{pix.height}  {os.path.getsize(out) // 1024}KB  "
              f"clip=({box.x0:.0f},{box.y0:.0f},{box.x1:.0f},{box.y1:.0f})")

    print("下一步：用眼看一遍每张图——图例/色块/p 值是否齐全、有没有截断、装饰边框是否已去掉")


if __name__ == "__main__":
    main()
