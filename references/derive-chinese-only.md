# 派生「纯中文单语版」

用户已经拿过双语批注件、又说「给我一个纯中文版」时走这条。不重做批注、不重切段：**从已有双语 HTML 反向抽取中文译文重排成单语 PDF**。

## 判据

| 用户说法 | 交付 |
| --- | --- |
| 「汉化版」「中文翻译全文」（首次） | 双语批注件，`MODE='bilingual'` |
| 「纯中文版」「只要中文」「不要英文对照」 | **单语派生件**：中文译文 + 中文图注，无英文原文栏、无批注栏，通常只给 PDF |

区别不是排版偏好，是用途：双语件用于对读核证，单语件用于直接读、手机看、发给组会同学。单语件不要塞读前问、停读点、论证总览——那些是批注件的机制。

## 数据从哪来

**scratch 里的 `_data.js` 与 `figs/` 是 24 小时就清的一次性目录，不要指望它还在。** 生成好的双语 HTML 是自包含的：`zh` 译文是渲染后的 `<p class="zh-text">`，图片是内联 `data:image/...;base64`。所以数据源就是那份 HTML。

不要为了拿译文去重新抓一遍论文或重跑 build——重抓会引入新的抽取偏差，和图注、段号对不上。

## 抽取（stdlib 足够，不需要 bs4）

DOM 是扁平且稳定的，按三个锚点正则切块、按出现位置排序即可：

```python
import re
s = open(SRC, encoding="utf-8").read()
s = s[s.find('<div id="content">'):]

tokens = []
for m in re.finditer(r'<h3 class="sec" id="(s-[\w-]+)">'
                      r'|<div class="pair" id="(b-[\w-]+)">'
                      r'|<figure class="fig" id="(f-[\w-]+)">', s):
    kind = "sec" if m.group(1) else ("pair" if m.group(2) else "fig")
    tokens.append((m.start(), kind, m.group(1) or m.group(2) or m.group(3)))
tokens.sort()
```

每个 chunk 取到下一个 token 起点为止，再按 kind 取：

- `sec` → `<h3>` 文本，去掉 `<span class="en">`
- `pair` → `<p class="zh-text">(.*?)</p>`，这是完整中译，含 `<br><br>` 抄录的表
- `fig` → `<img src="(data:image/[^"]+)"` + `<figcaption>`

高亮标签 `mark.r/b/p/y/g` 改成轻量 `em.hl.r/...`（浅底、不换字色），单语件不需要五色图例。

## 图注必须重写，不能照搬

双语件的图注是三段式：`〔原文图注〕`（**英文原句**）/ `〔按读图〕`（中文）/ `〔批注〕`（评论）。单语件要：

1. 把〔原文图注〕的英文**译成中文**，不能留英文原句；
2. **切掉〔批注〕整段**——那是给读者的判断，不是论文内容；
3. 保留〔按读图〕，改标签为「读图：」。

直接 `re.split(r"〔批注〕", read)[0]` 切掉批注；漏这一步，图注里会混进整段评论，和「纯中文」自相矛盾（实测就是漏在这里）。图内元素名（Habitat Generation、Training set、CET1…）保留原文，那是图上印着的字。

重写后图注结构：`图 N · 标题` / `图注：<中文图注>` / `读图：<中文读图>`，三段各自成 `<p>`，需要 `figcaption p{text-indent:0}`，否则继承正文缩进。

## 排版（一次定好，后续复用）

- A4，`@page{margin:20mm 18mm 18mm 18mm}`
- 正文 10.8pt / 行高 1.85 / `text-align:justify` / `p{text-indent:2em}`
- 正文宋体（Source Han Serif SC → SimSun），`h1/h2` 用 Microsoft YaHei
- 封面单页：中文题名 + 英文原题（保留作对照）+ 期刊/DOI/单位/作者/样本
- 表格抄录段（`〔表 N 原表〕`、`〔图 N 原始数据〕`）给浅灰左竖条，与正文区分
- `figure{page-break-inside:avoid}`，`img{max-height:152mm}`——给 165mm 时末页会出现整页空白

规模参考：23 段 + 6 图 + 封面 ≈ 9 页 A4，PDF 约 1.6MB（图是原图 base64，不重压）。

## 导出 PDF

Chrome/Edge headless 对中文文件名不稳，先复制成 ASCII 临时名再打印：

```bash
cp "$OUT" "$TMPDIR/_cn_tmp.html"
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu \
  --no-sandbox --no-pdf-header-footer \
  --print-to-pdf="C:/Users/Yanz/Desktop/_cn_tmp.pdf" \
  "file:///C:/Users/Yanz/Desktop/_cn_tmp.html"
```

`--no-pdf-header-footer` 必带，否则页眉会印出 `file:///` 路径。打印完 `mv` 成中文名、删临时件。

## 验收

`pymupdf` 只在 hermes venv 里有，系统 python / execute_code 内核都没有：

```bash
"$LOCALAPPDATA/hermes/hermes-agent/venv/Scripts/python.exe" - <<'EOF'
import pymupdf
d = pymupdf.open(r"<out.pdf>")
print("pages", d.page_count, "imgs", sum(len(p.get_images()) for p in d))
t = "".join(p.get_text() for p in d)
for k in ("〔批注〕", "〔原文图注〕", "verbatim", "Abstract"):
    print(k, t.count(k))          # 期望全 0
EOF
```

四项断言：页数 >1、图片数 = 原文图数、残留标记全 0、`get_text()` 抽得出中文（字体没嵌坏）。再渲染封面/含图页/末页三张 PNG 人眼看一遍：图注齐、无整页空白、无文字被裁。

## 交付话术

一句话交代结构（几节几段几图）+ 绝对路径 + `MEDIA:`，再补一句旧件还在（双语 HTML 留着供核对）。不要复述译文内容，用户马上要读它。
