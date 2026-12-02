#!/usr/bin/env python3
"""交付件静态门禁（verify.py）。

用法（三种入口）:
    python scripts/verify.py "<out.html>" [<data.js>]        # 结构门禁
    python scripts/verify.py "<out.html>" <data.js> --sample # 回归样张（豁免预算 WARN）
    python scripts/verify.py --pdf "<out.pdf>"               # PDF 三件套：页数 / A4 纸型 / 中文可抽取

分层（照 SKILL.md 的三层边界）：
  FAIL  结构类，机器可判，必须为 0 才算交付
  WARN  阈值类，落进人工复核清单，不阻塞
  人眼  内容质量（是否真是漏洞、alt 是否真排除一种、读前问能否被正文回答、译文失真、切点观感）
        —— 本脚本永不判这几项

给了 data.js 才对**源头**断言；不给则只做自洽检查（弱一档，不能当门禁用）。
"""
import json
import os
import re
import subprocess
import sys

COLORS = {"y", "r", "b", "g", "p"}

# ── 阈值真源：全项目只在这里写数值。校准那天只改这两行 ──
MARK_TARGET = (3, 6)      # 单段高亮目标区间（WARN）
MARK_HARD = (2, 7)        # 单段高亮硬限（build 与 verify 都按它判 FAIL）
ALT_MIN = (3, 2)          # alt 参考下限：(段数, 节数)
BLOCK_BUDGET = (20, 30)   # 全文段数预算（WARN）
META_KEYS = {"__PAPER_TITLE_CN__", "__COURSE__", "__SOURCE_LINE__", "__PAPER_TITLE_EN__",
             "__AUTHORS__", "__DS1__", "__DS2__", "__DS3__", "__DS4__", "__DS5__",
             "__ONE_LINER__", "__STRONG__", "__WEAK__"}
SAMPLE_MODE = "--sample" in sys.argv   # 回归样张：豁免预算 WARN
SEMANTIC = {"#ffe9a8", "#ffd2cd", "#cfe4ff", "#cfeccf", "#e4d7f8"}
AUDIT_KEYS = ("指标漂移", "显著性", "金标准", "比较公平", "选择性呈现", "置信区间", "样本量")

fails, warns, notes = [], [], []


def fail(m):
    fails.append(m)


def warn(m):
    warns.append(m)


def load_data(path):
    js = (
        "const vm=require('vm'),fs=require('fs');"
        "const s=fs.readFileSync(process.argv[1],'utf8');"
        "const c=vm.createContext({});"
        "vm.runInContext(s+';globalThis.__o={"
        "MODE:typeof MODE===\"string\"?MODE:\"bilingual\","
        "DATA:typeof DATA===\"undefined\"?[]:DATA,"
        "PREQ:typeof PREQ===\"undefined\"?[]:PREQ,"
        "META:typeof META===\"undefined\"?{}:META};',c);"
        "process.stdout.write(JSON.stringify(c.__o));"
    )
    r = subprocess.run(["node", "-e", js, path], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise RuntimeError("读取 data.js 失败: " + (r.stderr or "").strip()[:400])
    return json.loads(r.stdout)


def nums(text):
    return {n for n in re.findall(r"\d+(?:\.\d+)?", text or "")}


def check_structure(html):
    for pat, msg in [
        (r"__[A-Z0-9]+__", "占位残留（__XXX__）"),
        (r'id="data-src"', "数据脚本未剥离（id=data-src）"),
        (r'id="render-src"', "渲染脚本未剥离（id=render-src）"),
        (r"const\s+DATA\s*=", "正文里仍有 const DATA"),
    ]:
        hits = re.findall(pat, html)
        if hits:
            fail(f"{msg} ×{len(hits)}：{sorted(set(hits))[:6]}")

    if not re.search(r"@page\s*\{[^}]*size\s*:\s*A4", html):
        fail("缺 @page{size:A4}（导出的 PDF 会是 Letter 纸型）")
    if not re.search(r"@page\s*\{[^}]*margin\s*:\s*12mm\s+13mm", html):
        fail("缺 @page margin:12mm 13mm")
    # 允许写在基规则或 @media print 里（选择器列表含 h3.sec 即可）
    ok_break = False
    i = 0
    while True:                       # 线性扫描，避免正则在大文件上退化
        j = html.find("{", i)
        if j < 0:
            break
        k = html.find("}", j + 1)
        if k < 0:
            break
        body = html[j + 1:k].replace(" ", "")
        if "h3.sec" in html[max(0, j - 300):j] and "break-after" in body:
            ok_break = True
            break
        i = k + 1
    if not ok_break:
        fail("h3.sec 规则里缺 break-after:avoid（章节标题会孤悬页尾）")
    for pat, msg in [(r'<p class="title-en">\s*</p>', "空 title-en 元素"),
                     (r'<span class="en">\s*</span>', "空章节英文名 span"),
                     (r'<div id="preq" class="preq">\s*</div>', "读前问卡片为空")]:
        if re.search(pat, html):
            fail(f"{msg}（留空字段要连元素一起剥掉，别把空壳交给读者）")
    if "scroll-margin-top" not in html:
        fail("缺 scroll-margin-top（锚点会被 sticky 导航遮住）")


def check_counts(html, data):
    blocks = [b for s in data["DATA"] for b in s["blocks"]]
    n_blocks = len(blocks)
    counts = {
        "h3.sec": len(re.findall(r'<h3 class="sec"', html)),
        ".pair": len(re.findall(r'class="pair"', html)),
        ".note": len(re.findall(r'class="note"', html)),
        ".stop-card": len(re.findall(r'class="stop-card', html)),
        "mark": len(re.findall(r"<mark ", html)),
    }
    expect_stops = sum(1 for b in blocks if b.get("stop")) + sum(1 for s in data["DATA"] if s.get("stop"))
    expect_marks = sum(len(re.findall(r"<mark ", b.get("src" if data["MODE"] == "zh" else "en") or "")) for b in blocks)

    if counts["h3.sec"] != len(data["DATA"]):
        fail(f"节数 {counts['h3.sec']} != 数据源 {len(data['DATA'])}")
    if counts[".pair"] != n_blocks:
        fail(f".pair 数 {counts['.pair']} != 数据源段数 {n_blocks}")
    if counts[".note"] != n_blocks:
        fail(f".note 数 {counts['.note']} != 数据源段数 {n_blocks}")
    if counts[".stop-card"] != expect_stops:
        fail(f"停读点 {counts['.stop-card']} != 数据源 {expect_stops}")
    if counts["mark"] != expect_marks:
        fail(f"高亮总数 {counts['mark']} != 数据源 {expect_marks}")

    m = re.search(r"全文\s*(\d+)\s*段", html)
    if not m:
        fail("元信息缺「全文 N 段」")
    elif int(m.group(1)) != n_blocks:
        fail(f"元信息「全文 {m.group(1)} 段」!= 数据源 {n_blocks}（prerender 用 DOM 回填会自证，必须对源头比）")
    notes.append(f"结构计数：{len(data['DATA'])} 节 / {n_blocks} 段 / {expect_stops} 停读点 / {expect_marks} 处高亮")
    if not SAMPLE_MODE and not BLOCK_BUDGET[0] <= n_blocks <= BLOCK_BUDGET[1]:
        warn(f"全文 {n_blocks} 段，不在交付预算 {BLOCK_BUDGET[0]}–{BLOCK_BUDGET[1]} 段")
    if expect_stops == 0:
        warn("没有任何停读点：交付件缺教学回路")
    return blocks


def check_links(html):
    """所有内部锚点必须命中真实 id（章节条 / 读前问的「跳到落点」）。"""
    ids = set(re.findall(r'id="([^"]+)"', html))
    targets = re.findall(r'href="#([^"]+)"', html)
    bad = sorted({t for t in targets if t not in ids})
    if bad:
        fail(f"锚点指向不存在的 id：{bad}")
    else:
        notes.append(f"内部锚点全部命中（{len(set(targets))} 个目标）")


def check_block_ids(html, blocks):
    ids = re.findall(r'<div class="pair" id="b-([a-z0-9-]+)"', html)
    src_ids = [b["id"] for b in blocks]
    if len(ids) != len(set(ids)):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        fail(f"块 id 重复：{dup}")
    if set(ids) != set(src_ids):
        miss = sorted(set(src_ids) - set(ids))
        extra = sorted(set(ids) - set(src_ids))
        fail(f"块 id 与数据源不一致；缺 {miss} 多 {extra}")
    return ids


def check_preq(html, data, ids):
    preq = data["PREQ"]
    if not 3 <= len(preq) <= 5:
        fail(f"读前问 {len(preq)} 条，必须 3–5 条")
    for p in preq:
        if p.get("anchor") not in ids:
            fail(f"读前问锚点 #{p.get('anchor')} 在交付件里找不到段落")
    jumps = re.findall(r'class="pq-jump" href="#b-([a-z0-9-]+)"', html)
    if len(jumps) != len(preq):
        fail(f"读前问卡片 {len(jumps)} 条 != 数据源 {len(preq)}")



def check_marks(html, data):
    per_block = re.split(r'<div class="pair" id="b-', html)[1:]
    for chunk in per_block:
        bid = chunk.split('"', 1)[0]
        n = len(re.findall(r"<mark ", chunk))
        y = len(re.findall(r'<mark class="y"', chunk))
        if n < MARK_HARD[0]:
            fail(f"[{bid}] 高亮 {n} 处，低于硬限 {MARK_HARD[0]}")
        elif n > MARK_HARD[1]:
            fail(f"[{bid}] 高亮 {n} 处，超过硬限 {MARK_HARD[1]}")
        elif n < MARK_TARGET[0] or n > MARK_TARGET[1]:
            warn(f"[{bid}] 高亮 {n} 处，不在目标区间 {MARK_TARGET[0]}–{MARK_TARGET[1]}")
        if y > 1:
            warn(f"[{bid}] 黄色论点 {y} 处，每段最多 1 处")
        left = chunk.split('class="col-note"')[0]
        if re.search(r'class="zh-text"[^>]*>(?:(?!</p>)[\s\S])*?<mark', left):
            fail(f"[{bid}] 译文里出现高亮（译文块只负责读懂）")
    bad = {c for c in re.findall(r'<mark class="([^"]*)"', html) if c not in COLORS}
    if bad:
        fail(f"非五色 mark：{sorted(bad)}")


def check_lang(html, data):
    m = re.search(r'data-lang="([a-z]+)"', html)
    if not m:
        fail("html 缺 data-lang")
        return
    if m.group(1) != data["MODE"]:
        fail(f"data-lang={m.group(1)} != 数据源 MODE={data['MODE']}")
    n_blocks = sum(len(s["blocks"]) for s in data["DATA"])
    if data["MODE"] == "zh":
        if 'zh-block zh-trans' in html:
            fail("中文单语模式仍渲染了译文块")
        if len(re.findall(r'class="zh-text src-text"', html)) != n_blocks:
            fail("中文单语模式的 .src-text 数 != 段数")
    else:
        if len(re.findall(r'class="en-text"', html)) != n_blocks:
            fail("双语模式 .en-text 数 != 段数")
        if len(re.findall(r'class="zh-block zh-trans"', html)) != n_blocks:
            fail("双语模式译文块数 != 段数")


# 冷蓝主题专用门禁：交付件必须是 --navy:#0f2137 这套；暖墨褐是试过又被用户否掉的主题
BLUE_ANCHOR = "--navy:#0f2137"
WARM_TOKENS = {"#2a2419", "#3a3325", "#4b4231", "#231f18", "#6c6559", "#c9a86a"}


def _hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(rgb):
    def ch(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    a, b = _lum(_hex2rgb(fg)), _lum(_hex2rgb(bg))
    hi, lo = max(a, b), min(a, b)
    return round((hi + 0.05) / (lo + 0.05), 2)


# 8 处总览文字 + 批注/译文/读前问/停读点/图注，按「文字 × 底色」逐对枚举。
# 底色可以是 hex，也可以是 rgba（--card 三档都是 rgba/rgba-white），计算前按该档 paper 做 alpha 合成。
THEME_PAIRS = [
    ("ink", "paper"), ("ink", "zh-bg"), ("ink", "note-bg"), ("ink", "preq-bg"), ("ink", "fig-bg"),
    ("soft-ink", "paper"), ("muted", "paper"), ("muted", "note-bg"), ("muted", "preq-bg"),
    ("label", "paper"), ("label", "zh-bg"), ("label2", "note-bg"),
    ("em-ink", "note-bg"), ("alt-ink", "note-bg"),
    # 论证总览：6 处文字压在 --card 上（另一处 .big 用 ink、.sk-sub 用 muted）
    ("h-ink", "card"), ("no-ink", "card"), ("soft-ink", "card"), ("muted", "card"), ("ink", "card"),
    # 停读点 / 章节条
    ("stop-ink", "paper"),
    # 五色 chip / 图例
    ("chip-ink", "y"), ("chip-ink", "r"), ("chip-ink", "b"), ("chip-ink", "g"), ("chip-ink", "p"),
]


def _parse_color(val, paper_rgb):
    """hex / rgb() / rgba() → (r,g,b)；带 alpha 的先合成到 paper 上。解析不出返回 None。"""
    if not val:
        return None
    val = val.strip()
    if val.startswith("#"):
        h = val[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"rgba?\(([^)]+)\)", val)
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(",")]
    try:
        rgb = tuple(int(float(p)) for p in parts[:3])
        a = float(parts[3]) if len(parts) > 3 else 1.0
    except ValueError:
        return None
    if a >= 1:
        return rgb
    return tuple(int(round(rgb[i] * a + paper_rgb[i] * (1 - a))) for i in range(3))


def _block_tokens(html, start):
    """从 start 位置起到该规则块结束，取出 --token: 的值（hex / rgb / rgba 原样保留）。"""
    end = html.find("}", start)
    body = html[start:end]
    raw = re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{3,6}|rgba?\([^)]*\))", body)
    return {k: val for k, val in raw}


def check_theme_contrast(html):
    """逐主题（纸/护眼/暗/print）算「文字 × 底色」对，<4.5 报 WARN。
    各档只用自己的字面值（禁跨档复用常量）；--card 按本档 paper 做 alpha 合成；
    任一侧取不到值 → warn 出声（静默跳过就等于没测）。"""
    blocks = {"light": html.find(":root{")}
    for name in ("sepia", "dark"):
        blocks[name] = html.find('html[data-theme="%s"]{' % name)
    blocks["print"] = html.find("html[data-theme]{--paper:#fff")
    for name, pos in blocks.items():
        if pos < 0:
            warn(f"找不到 {name} 档变量块，对比度未校验")
            continue
        tokens = _block_tokens(html, pos)
        paper = _parse_color(tokens.get("paper"), (255, 255, 255))
        if paper is None:
            warn(f"{name} 档解析不出 --paper，该档对比度未校验")
            continue
        bad, unresolved, checked = [], [], 0
        for fg, bg in THEME_PAIRS:
            fgc = _parse_color(tokens.get(fg), paper)
            bgc = _parse_color(tokens.get(bg), paper)
            if fgc is None or bgc is None:
                unresolved.append(f"{fg} on {bg}")
                continue
            checked += 1
            l1, l2 = _lum(fgc), _lum(bgc)
            r = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
            if r < 4.5:
                bad.append(f"{fg} on {bg} = {r:.2f}")
        if bad:
            warn(f"{name} 档对比度不足 4.5：" + "；".join(bad))
        if unresolved:
            warn(f"{name} 档有 {len(unresolved)} 对取不到色值（未测）：" + "、".join(unresolved[:6]))
        print(f"  · {name} 档对比度：{checked} 对已测，{len(bad)} 对不足")


def check_print_overrides(html):
    """主题规则（html[data-theme…] / html.js）设了覆盖敏感属性时，print 块必须有覆盖同一末端目标的撤销。

    - 属性：display / filter 等（加新主题状态规则时留意）
    - 匹配末端目标而非 selector 全等：主题规则带状态前缀，print 撤销刻意用更宽泛的 selector + !important
    - 逐条对应：每条主题规则单独判定，不能靠「print 块里存在任意一条 prop:none!important」放行
    """
    print_start = html.find("@media print{")
    if print_start < 0:
        fail("找不到 @media print 块")
        return
    print_body = html[print_start:html.find("\n}", print_start)]
    print_rules = [(sel.strip(), decl) for sel, decl in
                   re.findall(r"([^{}]+)\{([^{}]*)\}", print_body)]

    props = ("display", "filter")
    for m in re.finditer(r"(html\[data-theme[^{]*|html\.js[^{]*)\{([^}]*)\}", html):
        theme_sel, theme_decl = m.group(1), m.group(2)
        targets = []
        for one in theme_sel.split(","):
            one = one.strip()
            for prop in props:
                if prop + ":" in theme_decl:
                    target = re.sub(r"^html\[(data-theme[^\]]*)\]\s*", "", one)
                    target = re.sub(r"^html\.js\s*", "", target).strip()
                    targets.append((prop, target, one))
        for prop, target, full in targets:
            ok = False
            for sel, decl in print_rules:
                if not re.search(r"\b" + prop + r"\s*:\s*(none|initial)\s*!important", decl):
                    continue
                for s in [x.strip() for x in sel.split(",")]:
                    if s == target or s.endswith(" " + target) or target.endswith(" " + s):
                        ok = True
                        break
                if ok:
                    break
            if not ok:
                fail(f"主题规则 `{full}` 设置了 {prop}，但 print 块没有覆盖 `{target}` 的 {prop}:none!important 撤销"
                     f"（媒体查询不加特异性，会一路继承到打印）")


def check_themes(html):
    """三档配色必须齐备；每档 --ink 对 --paper 的对比度 ≥4.5（只读字面 hex，不做变量解析）。"""
    root = re.search(r":root\{([^}]*)\}", html)
    if not root:
        fail("找不到 :root 变量块")
        return
    blocks = dict(re.findall(r'html\[data-theme="(\w+)"\]\{([^}]*)\}', html))
    for need in ("sepia", "dark"):
        if need not in blocks:
            fail(f"缺配色档 html[data-theme=\"{need}\"]（纸色/护眼/暗色三档必须齐）")
    if "data-theme" not in html or ".themes button" not in html:
        fail("缺配色切换按钮（读者改不了配色等于没做）")

    def last(block, name):
        found = re.findall(r"--" + name + r":\s*(#[0-9a-fA-F]{6})", block)
        return found[-1] if found else None

    for name, extra in [("light", "")] + [(k, v) for k, v in blocks.items()]:
        merged = root.group(1) + "\n" + extra
        paper, ink = last(merged, "paper"), last(merged, "ink")
        muted = last(merged, "muted")
        if not paper or not ink:
            warn(f'配色 {name} 解析不出 --paper/--ink，跳过对比度')
            continue
        r = contrast(ink, paper)
        if r < 4.5:
            warn(f"配色 {name} 正文对比度 {r} < 4.5（{ink} on {paper}）")
        if muted:
            rm = contrast(muted, paper)
            if rm < 4.5:
                warn(f"配色 {name} --muted 对比度 {rm} < 4.5（小字会发虚）")

RESERVED_GLOBALS = ("top", "self", "window", "document", "location", "name",
                        "length", "parent", "frames", "status", "origin", "history")


def check_globals(html):
    """顶层 const/let 撞 window 不可配置属性会让整个 <script> 解析失败——
    node --check 查不出（Node 没有 window.top），浏览器里表现为「进度条、回顶、配色全不工作」。"""
    for m in re.finditer(r"<(?:script|SCRIPT)\b[^>]*>([\s\S]*?)</", html):
        body = re.sub(r"//[^\n]*|/\*[\s\S]*?\*/", "", m.group(1))
        # 逐条顶层声明（含逗号链式、跨行）拆出被声明的标识符
        for decl in re.finditer(r"(?m)^\s*(?:const|let|var)\s+([\s\S]*?);", body):
            names = re.findall(r"(?:^|,)\s*([A-Za-z_$][\w$]*)\s*=", decl.group(1))
            for g in RESERVED_GLOBALS:
                if g in names:
                    fail(f"顶层声明了保留名 `{g}`（window.{g} 不可配置，整个 script 会解析失败）：换成 btnTop 这类名字")


def check_figs(html):
    """插图：必须内联 data URI、alt/cap 非空、figure 与 img 同数，且不留外链。"""
    imgs = re.findall(r"<img\b[^>]*>", html)
    figs = re.findall(r'<figure class="fig"', html)
    if len(imgs) != len(figs):
        fail(f"<figure> {len(figs)} 个 vs <img> {len(imgs)} 个，插图结构不配对")
    for i, im in enumerate(imgs, 1):
        if 'src="data:image/' not in im:
            fail(f"第 {i} 张图不是内联 data URI（交付件必须单文件自包含）")
        m = re.search(r'alt="([^"]*)"', im)
        if not m or not m.group(1).strip():
            fail(f"第 {i} 张图缺 alt")
    for c in re.findall(r"<figcaption>(.{0,40})", html):
        if not c.strip():
            fail("插图 figcaption 为空（图注是对照物，不是装饰）")
    if re.search(r'src="(?!data:image/)', html):
        fail("存在非 data URI 的 src（外链图片离线会裂）")
    inline_bg = re.findall(r'class="([^"]*)"[^>]*style="[^"]*\bbackground', html)
    if inline_bg:
        fails = sorted({c or "(无 class)" for c in inline_bg})
        fail("存在内联 background 色值（暗色档会变成浅底浅字，逃出主题变量）："
             + "、".join(fails[:5]) + "——改成语义 class / var(--y/--r/--b/--g/--p)")
    for n, fig in enumerate(re.findall(r'<figure class="fig"[\s\S]*?</figure>', html), 1):
        steps = len(re.findall(r'data-step="-?1"', fig))
        if steps < 2:
            fail(f"第 {n} 张图缺缩放按钮（要「− 100% +」三个控件，读者改不了大小）")
        if 'class="fig-pct"' not in fig:
            fail(f"第 {n} 张图缺百分比读数（点它回到 100% 默认宽度）")
        if re.search(r'<img[^>]*\swidth="\d+', fig):
            fail(f"第 {n} 张图用了写死的 width 属性，宽度应由缩放脚本算")
    if len(html) > 6 * 1024 * 1024:
        warn(f"html {len(html)/1024/1024:.1f}MB，插图内联后体积偏大")


def check_title(html):
    """<title> 是浏览器标签页与「另存为」默认名的唯一来源，模板里那行是硬编码的，必须被 build 换掉。"""
    m = re.search(r"<title>([\s\S]*?)</title>", html)
    if not m or not m.group(1).strip():
        fail("缺 <title>：标签页与另存为默认名会退化成文件名")
    elif m.group(1).strip() in ("MINI · 单页讲义", "PAPER · 双栏批注"):
        fail(f"<title> 还是模板硬编码的「{m.group(1).strip()}」：build 没注入 META 标题")


def check_colors(html):
    """先断言主题锚点，再无条件扫残留——不做「锚点缺失就跳过扫描」的静默放行。"""
    if BLUE_ANCHOR not in html.replace(" ", ""):
        fail("冷蓝主题锚点 `--navy:#0f2137` 缺失或写错（交付件必须是冷蓝主题；暖墨褐不是默认）")
    warm = sorted({c for c in re.findall(r"#[0-9a-fA-F]{6}", html) if c.lower() in WARM_TOKENS})
    if warm:
        fail(f"冷蓝主题里混入暖色残留：{warm}")
    if "--chrome" in html:
        fail("CSS 变量名仍是暖色主题的 --chrome*，应为 --navy*")


def check_content_signals(data):
    blocks = [b for s in data["DATA"] for b in s["blocks"]]
    all_nums = set()
    for b in blocks:
        all_nums |= nums(b.get("src") or "") | nums(b.get("en") or "") | nums(b.get("zh") or "")
    alt = [b["id"] for b in blocks if b.get("alt")]
    alt_sections = {i for i, s in enumerate(data["DATA"]) if any(b.get("alt") for b in s["blocks"])}
    if not alt:
        warn("全文 0 条 alt（触发式必填：指标漂移/显著性/金标准/公平性/选择性呈现 五类结果段必须有）")
    elif len(alt) < ALT_MIN[0] or len(alt_sections) < ALT_MIN[1]:
        warn(f"alt 覆盖 {len(alt)} 段 / {len(alt_sections)} 节，低于参考下限 {ALT_MIN[0]} 段 / {ALT_MIN[1]} 节")
    for s in data["DATA"]:
        for b in s["blocks"]:
            note = b.get("note") or ""
            src = b.get("src") if data["MODE"] == "zh" else b.get("en")
            has_signal = any(k in note for k in AUDIT_KEYS)
            if has_signal and not b.get("alt"):
                warn(f"[{b['id']}] note 命中审计关键词但无 alt（替代解释）")
            if not re.search(r"\d|「|“|\"|[A-Z]{2,}|摘要|正文|表\s*\d|图\s*\d|第[一二三四五六七八九十0-9]+[节段]", note):
                warn(f"[{b['id']}] note 里没有任何可回指锚点（数字/引文/指标名/结构事实）")
            missing = {n for n in (nums(note) - nums(src) - nums(b.get("calc") or ""))
                       if len(n) > 1 and n not in all_nums}
            if missing:
                warn(f"[{b['id']}] note 里的数字 {sorted(missing)} 在全文原文与 calc 里都找不到（直接引用需可在原文核对；派生数字写进 calc）")
    for k in (data.get("META") or {}):
        if k not in META_KEYS:
            warn(f"META 里有多余键 {k}（模板不替换它，注意别撞进正文）")
    for b in blocks:
        if b.get("fn") and len(str(b["fn"])) > 8:
            warn(f"[{b['id']}] fn「{b['fn']}」超过 8 字，段落功能应 4–6 字")
    notes.append(f"内容信号：alt {len(alt)} 段 / {len(alt_sections)} 节")


CALC_RE = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*([-+×x*/÷])\s*(-?\d+(?:\.\d+)?)\s*(=|≈)\s*(-?\d+(?:\.\d+)?)(?![\d:])"
)


def eval_calc(expr):
    """验算 calc 里的 A op B = C / ≈ C。只认能完整解析的两操作数形态，其余静默跳过。

    返回 (ok, detail)；无法解析的子句返回 (None, None)。
    """
    # 链式算式（A op B op C）不判：解析边界不可靠，按约定静默跳过
    lhs = re.split(r"[=≈]", expr)[0]
    ops = re.findall(r"[-+×x*/÷]", lhs.lstrip("-"))
    if len(ops) != 1:
        return None, None
    m = CALC_RE.search(expr)
    if not m:
        return None, None
    a, op, b, rel, c = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    a, b, c = float(a), float(b), float(c)
    if op == "-":
        got = a - b
    elif op == "+":
        got = a + b
    elif op in "×x*":
        got = a * b
    else:
        if b == 0:
            return None, None
        got = a / b
    if m.end() < len(expr) and expr[m.end()] == "%":   # 结果以百分比书写
        got *= 100
    tol = max(0.05, abs(c) * 0.015) if rel == "≈" else 1e-6
    return abs(got - c) <= tol, f"{a} {op} {b} = {round(got, 4)}, 写作 {c}"


def check_calc_math(data):
    """calc 是数字白名单的输入，算式写错会把错值洗成"可核对"。WARN 层，不阻塞。"""
    n_ok = n_bad = n_skip = 0
    for s in data["DATA"]:
        for b in s["blocks"]:
            calc = b.get("calc") or ""
            if not calc:
                continue
            for clause in re.split(r"[；;]", calc):
                ok, detail = eval_calc(clause)
                if ok is None:
                    n_skip += 1
                elif ok:
                    n_ok += 1
                else:
                    n_bad += 1
                    warn(f"[{b['id']}] calc 算式算术不成立：{clause.strip()}（{detail}）"
                         f" —— 人工复核要对照该块 fn/role 的批注意图确定改结果还是改操作数，"
                         f"并核对两个操作数分别属于哪个模型/条件，别只求算式自洽")
    if n_ok or n_bad:
        notes.append(f"calc 验算：{n_ok} 条成立 / {n_bad} 条不成立 / {n_skip} 条跳过（比值、链式、带单位）")


def check_meta_prose(data, html, n_blocks, n_sections):
    """META 与页面头部 prose 里手写的「N 节 / N 段」必须等于实际计数。

    这是「同一事实多处手写」的漏网面：prerender 只回填「全文 N 段」，
    __COURSE__ 之类的散文自述不会被回填，写错就会在页面上并置两个数。
    """
    def scan(text, where):
        for num in re.findall(r"(\d+)\s*段", text):
            if int(num) != n_blocks:
                fail(f"{where} 自称「{num} 段」，实际 {n_blocks} 段")
        for num in re.findall(r"(\d+)\s*节", text):
            if int(num) != n_sections:
                fail(f"{where} 自称「{num} 节」，实际 {n_sections} 节")

    for k, v in (data.get("META") or {}).items():
        if isinstance(v, str):
            scan(v, f"META{k}")
    for cls in ("sub", "pm-r"):
        for frag in re.findall(r'class="%s"[^>]*>([\s\S]*?)</(?:span|div)>' % cls, html):
            scan(re.sub(r"<[^>]+>", " ", frag), f"页面 {cls}")


def check_scripts(html):
    bad = 0
    for i, m in enumerate(re.finditer(r"<script(?![^>]*src=)[^>]*>([\s\S]*?)</script>", html), 1):
        code = m.group(1).strip()
        if not code:
            continue
        p = os.path.join(os.environ.get("TMPDIR", "."), f"_verify_{i}.js")
        with open(p, "w", encoding="utf-8") as f:
            f.write(code)
        r = subprocess.run(["node", "--check", p], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
        if r.returncode != 0:
            bad += 1
            fail(f"内联脚本 #{i} 语法错误：{(r.stderr or '').strip().splitlines()[0] if r.stderr else ''}")
        os.unlink(p)
    if not bad:
        notes.append("内联脚本 node --check 通过")


def check_pdf(path):
    """PDF 三件套：页数 > 0、A4 纸型、中文可抽取（且没印出 file:// 页眉页脚）。"""
    try:
        import pymupdf
    except ImportError:
        fail("缺 pymupdf，PDF 无法校验（计 FAIL，不是跳过）：pip install pymupdf")
        return
    doc = pymupdf.open(path)
    if doc.page_count < 1:
        fail("PDF 页数为 0")
        return
    p = doc[0]
    w, h = p.rect.width / 72 * 25.4, p.rect.height / 72 * 25.4
    notes.append(f"PDF: {doc.page_count} 页, {w:.1f} x {h:.1f} mm")
    if not (abs(w - 210) <= 1.5 and abs(h - 297) <= 1.5):
        fail(f"纸型不是 A4：{w:.1f} x {h:.1f} mm（@page 没生效，大概率输出成 Letter 216x279）")
    text = "".join(pg.get_text() for pg in doc)
    if not re.search(r"[\u4e00-\u9fff]", text):
        fail("PDF 里抽不出中文（字体未嵌入或整页是图片）")
    if "file:///" in text or "about:blank" in text:
        fail("PDF 里印出了 file:/// 页眉页脚（漏了 --no-pdf-header-footer）")
    if len(text.strip()) < 200:
        fail(f"PDF 可抽取文字只有 {len(text.strip())} 字符，疑似整页图片")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    if "--pdf" in sys.argv:
        target = [a for a in sys.argv[1:] if not a.startswith("--") and a.lower().endswith(".pdf")]
        if not target:
            print("用法: python scripts/verify.py --pdf <out.pdf>")
            sys.exit(2)
        check_pdf(target[0])
        print(f"== {os.path.basename(target[0])} (pdf) ==")
        for n in notes:
            print("  · " + n)
        for f in fails:
            print("  FAIL " + f)
        print(f"--- {len(fails)} fail")
        sys.exit(1 if fails else 0)

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    html_path = args[0]
    raw = open(html_path, encoding="utf-8").read()
    # 内联插图会把 html 撑到几百 KB 的无花括号文本，正则在这些区域会退化到 O(n^3)：
    # 统一把 base64 载荷换成占位符再校验，src="data:image/..." 前缀保留，断言不受影响。
    html = re.sub(r"base64,[A-Za-z0-9+/=]+", "base64,PAYLOAD", raw)
    html = re.sub(r"<!--[\s\S]*?-->", "", html)  # 注释里的示例标签不参与计数
    data = None
    if len(args) > 1:
        data = load_data(args[1])
    else:
        warn("未给 data.js：只做自洽检查，段数/锚点无法对源头断言")

    check_structure(html)
    check_links(html)
    check_title(html)
    check_colors(html)
    check_figs(html)
    check_themes(html)
    check_theme_contrast(html)
    check_print_overrides(html)
    check_globals(html)
    check_scripts(html)
    if data:
        blocks = check_counts(html, data)
        ids = check_block_ids(html, blocks)
        check_preq(html, data, ids)
        check_marks(html, data)
        check_lang(html, data)
        check_content_signals(data)
        check_calc_math(data)
        check_meta_prose(data, html, sum(len(x["blocks"]) for x in data["DATA"]), len(data["DATA"]))

    print(f"== {os.path.basename(html_path)} ==")
    for n in notes:
        print("  · " + n)
    for w in warns:
        print("  WARN " + w)
    for f in fails:
        print("  FAIL " + f)
    print(f"--- {len(fails)} fail / {len(warns)} warn")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
