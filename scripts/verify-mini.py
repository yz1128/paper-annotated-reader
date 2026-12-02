#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mini 单页交付门禁。

用法:
    python verify-mini.py <out.html> [data.js] [--sample]

三层：
  FAIL  结构（占位残留、脚本未剥离、主题锚点、打印块、内联底色、图注、表列数、TOC 断链…）
  WARN  阈值（对比度、篇幅、段落数）
  人眼  脚本永不判（观感、文案质量）

--sample 只豁免「篇幅预算」这一条 WARN（回归样张天然短）。
退出码：0 = 0 fail；1 = 有 fail。
"""
import re
import sys
import json
import subprocess
import shutil

MODE_SAMPLE = '--sample' in sys.argv

# ---- PDF 分支：python verify-mini.py --pdf <file.pdf>
if '--pdf' in sys.argv:
    i = sys.argv.index('--pdf')
    pdf = sys.argv[i + 1] if len(sys.argv) > i + 1 else ''
    if not pdf:
        print('usage: python verify-mini.py --pdf <file.pdf>')
        sys.exit(2)
    try:
        import pymupdf
    except ImportError:
        print('FAIL 缺 pymupdf：用 "$LOCALAPPDATA/hermes/hermes-agent/venv/Scripts/python.exe" 跑')
        sys.exit(2)
    pf, pw = [], []
    d = pymupdf.open(pdf)
    if d.page_count < 1:
        pf.append('PDF 没有页面')
    for n, pg in enumerate(d, 1):
        r = pg.rect
        if abs(r.width - 595.28) > 3 or abs(r.height - 841.89) > 3:
            pf.append(f'第 {n} 页 {r.width:.0f}×{r.height:.0f}pt，不是 A4（595×842）')
    text = ''.join(pg.get_text() for pg in d)
    if len(text) < 200:
        pw.append(f'文本层仅 {len(text)} 字符（疑似整页图片化）')
    if not re.search(r'[一-鿿]', text):
        pf.append('文本层没有中文：字体没嵌或中文不可抽取')
    if 'file://' in text:
        pf.append('文本层出现 file:// 页眉（打印参数没关）')
    for ctrl in ('纸色', '护眼', '暗色', '回到顶部', '100%'):
        if ctrl in text:
            pf.append(f'控件「{ctrl}」被印进 PDF：打印媒体查询没生效')
    print(f'pdf={pdf}  pages={d.page_count}  chars={len(text)}')
    if pf:
        print(f'\nFAIL {len(pf)} 项：')
        for m in pf:
            print('  ✗ ' + m)
    if pw:
        print(f'\nWARN {len(pw)} 项：')
        for m in pw:
            print('  ! ' + m)
    print(f'\n{len(pf)} fail / {len(pw)} warn')
    sys.exit(1 if pf else 0)

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if not args:
    print('usage: python verify-mini.py <out.html> [data.js] [--sample]')
    sys.exit(2)
HTML = args[0]
DATA = args[1] if len(args) > 1 else None

fails, warns = [], []
F = fails.append
W = warns.append

try:
    html = open(HTML, encoding='utf-8').read()
except OSError as e:
    print(f'FAIL 读不到 {HTML}: {e}')
    sys.exit(2)

# ---------------------------------------------------------------- 结构 FAIL
if re.search(r'<script id="data-src">', html):
    F('data-src 未剥离：先跑 prerender-mini.js')
if re.search(r'<script id="render-src">', html):
    F('render-src 未剥离：先跑 prerender-mini.js')

residue = set(re.findall(r'__[A-Z0-9_]+__', html))
if residue:
    F('占位残留: ' + ' '.join(sorted(residue)))

_t = re.search(r'<title>([\s\S]*?)</title>', html)
if not _t or not _t.group(1).strip():
    F('缺 <title>：浏览器标签页与另存为默认名会退化成文件名/空白')
elif _t.group(1).strip() in ('MINI · 单页讲义', 'PAPER · 双栏批注'):
    F(f'<title> 还是模板硬编码的「{_t.group(1).strip()}」：build 没注入 META.title')

if '--navy:#0f2137' not in html.replace(' ', ''):
    F('主题锚点缺失：--navy:#0f2137 不在 CSS 里（模板被换色或改坏）')
if 'html[data-theme="dark"]' not in html:
    F('缺暗色主题块 html[data-theme="dark"]')
if 'html[data-theme="sepia"]' not in html:
    F('缺护眼主题块 html[data-theme="sepia"]')

for th in ('light', 'sepia', 'dark'):
    if f'data-th="{th}"' not in html:
        F(f'缺配色按钮 data-th="{th}"')
if html.count('aria-pressed=') < 3:
    F('配色按钮缺 aria-pressed 状态')

if '@media print' not in html:
    F('缺 @media print 块')
if not re.search(r'@page\s*\{[^}]*size:\s*A4', html):
    F('缺 @page{size:A4}（导出 PDF 会走浏览器默认纸型）')
if 'break-after:avoid' not in html:
    F('缺标题 break-after:avoid（打印时标题会落在页底）')
if not re.search(r'filter:\s*none\s*!important', html):
    F('打印块没有撤销图片 filter 的 !important（暗色档插图会压暗上纸）')

inline_bg = re.findall(r'style="[^"]*background\s*:\s*#[0-9a-fA-F]{3,8}', html)
if inline_bg:
    F(f'存在内联 background 色值 {len(inline_bg)} 处（逃逸主题变量，暗色档必漏底）')

# 图片
imgs = re.findall(r'<img\b[^>]*>', html)
remote_imgs = 0
for tag in imgs:
    if 'src="data:image/' in tag:
        pass
    elif re.search(r'src="https://', tag):
        remote_imgs += 1
    else:
        F('图片既非内联 data URI 也非 https 外链: ' + tag[:80])
    alt = re.search(r'alt="([^"]*)"', tag)
    if not alt or not alt.group(1).strip():
        F('图片缺 alt: ' + tag[:80])
if remote_imgs:
    W(f'{remote_imgs} 张图走外链图床：断网或 CDN 被墙时图不显示（文件本身仍可读）')
figs = re.findall(r'<figure\b[^>]*>', html)
if len(figs) != len(imgs):
    F(f'<figure> {len(figs)} 个 ≠ <img> {len(imgs)} 个')
for fe in re.findall(r'<figure[^>]*>(.*?)</figure>', html, re.S):
    if 'class="fig-tools"' not in fe:
        F('插图缺缩放工具条（− / 100% / +）')
    elif not ('data-step="-1"' in fe and 'data-step="1"' in fe and 'fig-pct' in fe):
        F('插图工具条控件不全：需要 −、百分比、+ 三个')
for cap in re.findall(r'<figcaption>(.*?)</figcaption>', html, re.S):
    if not re.sub(r'<[^>]+>', '', cap).strip():
        F('图注为空')

# 小节与目录
sec_ids = re.findall(r'<section id="(s-[a-z0-9-]+)"', html)
if not sec_ids:
    F('没有任何 <section id="s-...">，正文没渲染出来')
if len(sec_ids) != len(set(sec_ids)):
    F('section id 有重复')
for sid in sec_ids:
    if f'<h2 class="sec"' not in html.split(f'id="{sid}"', 1)[-1][:400]:
        F(f'节 {sid} 缺 <h2 class="sec">')

toc_ids = re.findall(r'<div class="toc-in" id="toc-in">(.*?)</div>', html, re.S)
if not toc_ids:
    F('缺目录容器 toc-in')
else:
    anchors = re.findall(r'href="#([^"]+)"', toc_ids[0])
    if len(anchors) != len(sec_ids):
        F(f'目录 {len(anchors)} 项 ≠ 正文 {len(sec_ids)} 节')
    for a in anchors:
        if f'id="{a}"' not in html:
            F(f'目录锚点 #{a} 在正文里找不到')
all_ids = re.findall(r'\bid="([^"]+)"', html)
if len(all_ids) != len(set(all_ids)):
    dup = {i for i in all_ids if all_ids.count(i) > 1}
    F('id 重复: ' + ', '.join(sorted(dup)))

# 表格列数
for t_i, table in enumerate(re.findall(r'<table>(.*?)</table>', html, re.S), 1):
    head = re.search(r'<thead>(.*?)</thead>', table, re.S)
    ncol = len(re.findall(r'<th\b', head.group(1))) if head else 0
    if not ncol:
        F(f'表 {t_i}: 没有表头')
        continue
    for r_i, row in enumerate(re.findall(r'<tr>(.*?)</tr>', table, re.S), 1):
        if '<td' not in row:
            continue
        n = len(re.findall(r'<td\b', row))
        if n != ncol:
            F(f'表 {t_i} 第 {r_i} 行: {n} 列 ≠ 表头 {ncol} 列')

# 卡片 / 时间线 / callout 的基础结构
for cls in re.findall(r'<div class="cards (c\d)">', html):
    if cls not in ('c2', 'c3', 'c4'):
        F(f'非法卡片栅格 {cls}')
for cards in re.findall(r'<div class="cards c\d">(.*?)</div>\s*(?=<)', html, re.S):
    if cards.count('class="card"') > 8:
        F('单组卡片超过 8 张')
for tl in re.findall(r'<ol class="tl">(.*?)</ol>', html, re.S):
    n_li = tl.count('<li>')
    n_h = tl.count('class="h"')
    if n_li != n_h:
        F(f'时间线 {n_li} 项，其中 {n_h} 项缺标题')
for tone in re.findall(r'<div class="callout (?:\w+)', html):
    t = tone.split()[-1]
    if t not in ('info', 'warn', 'good'):
        F(f'非法 callout tone: {t}')

# 内联脚本语法
node = shutil.which('node')
if node:
    for i, body in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S), 1):
        if not body.strip():
            continue
        r = subprocess.run([node, '--check', '-'], input=body, text=True,
                           capture_output=True)
        if r.returncode != 0:
            F(f'内联脚本 #{i} 语法错误: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
else:
    W('找不到 node，跳过内联脚本语法检查')

size = len(html.encode('utf-8'))
if size > 6 * 1024 * 1024:
    F(f'文件 {size/1048576:.1f}MB 超过 6MB（插图内联撑大，压图或降 dpi）')

# ---------------------------------------------------------------- 数据一致性
if DATA:
    try:
        src = open(DATA, encoding='utf-8').read()
    except OSError:
        src = ''
    if src:
        n_data_sec = len(re.findall(r"\{id:\s*'s-[a-z0-9-]+'", src))
        if n_data_sec and n_data_sec != len(sec_ids):
            F(f'数据文件 {n_data_sec} 节 ≠ 渲染 {len(sec_ids)} 节')
        n_fig_block = len(re.findall(r"type:\s*'figure'", src))
        if n_fig_block != len(figs):
            F(f'数据文件 {n_fig_block} 个 figure 块 ≠ 渲染 {len(figs)} 个图')

# ---------------------------------------------------------------- 阈值 WARN
n_sec, n_p = len(sec_ids), len(re.findall(r'<p>', html))
if not MODE_SAMPLE:
    if n_sec > 12:
        W(f'{n_sec} 节超过 12 节：单页读不完，考虑拆页或合并小节')
    if n_p > 90:
        W(f'{n_p} 个段落：篇幅已像长文而非单页')

# 对比度：按每档自己的字面值算
CSS_VAR = re.compile(r'--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,8})')


def block_after(start_pat, text):
    m = re.search(start_pat, text, re.M)
    if not m:
        return ''
    i = text.find('{', m.start())
    depth, j = 0, i
    while j < len(text):
        if text[j] == '{':
            depth += 1
        elif text[j] == '}':
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1
    return ''


def hx(c):
    c = c.lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    if len(c) == 8:
        c = c[:6]
    return tuple(int(c[k:k + 2], 16) for k in (0, 2, 4))


def lum(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cr(a, b):
    la, lb = lum(hx(a)), lum(hx(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


base = dict(CSS_VAR.findall(block_after(r'^:root', html)))
themes = {
    '纸色': dict(base),
    '护眼': {**base, **dict(CSS_VAR.findall(block_after(r'html\[data-theme="sepia"\]', html)))},
    '暗色': {**base, **dict(CSS_VAR.findall(block_after(r'html\[data-theme="dark"\]', html)))},
}
print_block = block_after(r'@media print', html)
print_vars = {**base, **dict(CSS_VAR.findall(print_block))}
themes['打印'] = print_vars

PAIRS = [
    ('ink', 'paper'), ('muted', 'paper'), ('soft-ink', 'paper'), ('h-ink', 'paper'),
    ('top-ink', 'navy'), ('top-link', 'navy2'), ('top-sub', 'navy'),
    ('label', 'paper'), ('info-ink', 'info-bg'), ('warn-ink', 'warn-bg'), ('good-ink', 'good-bg'),
    ('ink', 'y'), ('ink', 'r'), ('ink', 'b'), ('ink', 'g'), ('ink', 'p'),
]
for name, v in themes.items():
    missing = [k for p in PAIRS for k in p if k not in v]
    if missing:
        W(f'{name} 档取不到色值: ' + ', '.join(sorted(set(missing))))
        continue
    for fg, bg in PAIRS:
        ratio = cr(v[fg], v[bg])
        if ratio < 4.5:
            W(f'{name}: --{fg} on --{bg} 对比度 {ratio:.2f} < 4.5')

# ---------------------------------------------------------------- 输出
print(f'file={HTML}  bytes={size/1024:.1f}KB  sections={n_sec}  paragraphs={n_p}'
      f'  figures={len(figs)}  themes={len(themes) - 1}')
if fails:
    print(f'\nFAIL {len(fails)} 项：')
    for m in fails:
        print('  ✗ ' + m)
if warns:
    print(f'\nWARN {len(warns)} 项（进人工复核清单，不阻塞）：')
    for m in warns:
        print('  ! ' + m)
if not fails and not warns:
    print('\n0 fail / 0 warn ✓')
elif not fails:
    print(f'\n0 fail / {len(warns)} warn')
else:
    print(f'\n{len(fails)} fail / {len(warns)} warn')

print('\n人眼仍须过：三档各截一张、移动 390 无横向溢出、Ctrl+P 预览分页、'
      '卡片/表格/时间线在窄屏的塌陷观感、文案是否真读得通。')
sys.exit(1 if fails else 0)
