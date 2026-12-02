# 改版：主题色、区块顺序、字体

已交付的 html 被要求「换个主题色 / 把某块挪到前面 / 换个字体」时，只改 CSS 与 DOM 顺序，**不重跑内容生成**。

> 模板 `:root` 是冷海军蓝主题（`--navy:#0f2137 / --navy2:#17304e / --navy3:#22436a`）。**这是用户定过的偏好，不是"旧版"**：2026-11-11 曾整体试过暖墨褐（`--chrome:#2a2419`），用户明确否掉并要求恢复蓝主题。除非用户再提，不要主动换色。要换只动 `:root` 与总览块，语义五色始终不动。

## 主题色

```css
:root{
  --navy:#0f2137; --navy2:#17304e; --navy3:#22436a;
  --ink:#1b232e; --muted:#6c7079; --rule:#e2dbcc; --gold:#5f9ae0;
}
```

**改主题真要做时（用户明确要求），三步，缺一步门禁就 red：**

1. 只改 `:root` 与总览块。语义五色 `#ffe9a8/#ffd2cd/#cfe4ff/#cfeccf/#e4d7f8` 不动——它们是顶部图例的语义映射，换了读者就丢了对应关系
2. 冷色散落在 `.chip`、`.flow-step .no`、`.note-val.alt`、`details summary`、`rgba(255,255,255,.0x)` 半透明底里，肉眼查不全，改完直接跑 `verify.py`，别手写扫描脚本
3. **门禁是冷蓝专用的**：`verify.py:check_colors` 先断言 `--navy:#0f2137` 存在（缺失或写错即 FAIL），再**无条件**扫 6 个暖色 token（`#2a2419/#3a3325/#4b4231/#231f18/#6c6559/#c9a86a`），最后断言无 `--chrome*` 变量名。换主题必须同步改 `BLUE_ANCHOR` 与 `WARM_TOKENS`，否则新主题件必被判 fail

## 论证总览（底色与正文同色）

用户定过的形态：`.skeleton{background:var(--paper);color:var(--ink)}`，与正文纸色一致，靠 `.flow-step`/`.sk-card` 的 `rgba(15,33,55,.05)` 淡蓝底 + 蓝色左竖线分层，不另起深色块。

**为什么不用深底**：深底块在纸上是整页最重的色块，抢摘要与结论的位置；同色底能靠留白读结构，打印也不费墨。

若确实要改回深底（`var(--navy)` + 白字），同步改这 8 处浅色文字：`.sk-sub`、`.flow-step .no/.ds`、`.sk-card p/h4`、`.sk-card .big`、`.flow-step .nm`、`.skeleton h3`；否则深底浅字在白纸上打印等于丢内容（2026-11-11 就漏过 `.no` 与 `h4`）。

## 字体 / 字号

**字重与字体可用性**：正文与中文小字标签用 `font-weight:500`。字体走 Google Fonts 外链（`Noto+Serif+SC:wght@400;500;600`），**离线时字重会回落**——本机装了 Noto Serif SC 可变字体仍是 500，干净 Windows 只有 400/700，500 就近取 400。要么接受这个降级并在说明里写清，要么内联字体子集（体积会撞 6MB 门禁，不推荐）。改字号/字重后必须在**在线态三档 + 断网态**各截一张，只验在线态会漏掉回落。

先分清是**全局风格切换**还是**某处看着不对**。这套件的 Lora / Noto Serif SC 搭配本身就是交付形态，整页替换会把纸感排版抹掉。

1. 先备份：`cp x.html x.bak.html`。用户说「还是用原版」时从备份整体还原再单点改，不要在叠了几层的改动上做减法
2. 只改他指的那一处，截图给他看；确认要全局再扫全表
3. 学术体一条栈覆盖全表即可（CJK 自动回落第二个字体）：`font-family:"Times New Roman","SimSun","宋体",serif`；同时删掉 Google Fonts 那条 `<link>`，否则 Lora/Noto 仍被请求，慢网下先闪一版旧字形
4. 字号默认只动一处，`font-size` 与 `line-height` 一起给——只放大字号，中文行距立刻显挤

CJK 字号：中文字形满格、拉丁字母 x-height 小，同 px 下中文看着更小。`.zh-text` 15px 配 `.en-text` 16.5px 时读者会觉得译文偏小；要"看着一样大"给到英文正文的 1.0–1.05 倍，超过 1.1 倍译文块会压过原文。

改字号前 `grep -n "zh-text"` 把 `@media (max-width:680px)` 里的同名覆盖一起改——只改桌面值，手机上看不出变化。

## 挪区块位置

整段搬到别处后，**顶部章节条的锚点顺序必须同步改**，否则导航跳转和正文顺序对不上。搬完断言 `html.index('id="s-skeleton"') < html.index('id="content"')` 之类的位置关系，并重跑 `verify.py`（计数不变，搬动只改 DOM 位置，不许碰内容）。

## 改完的统一收口

```bash
python scripts/verify.py "<html>" <data.js>   # 必须 0 fail
```

`getComputedStyle` 回读目标元素的 `fontSize` / `fontFamily` / `backgroundColor` 是期望值再截图；样式表写了却被更高优先级规则盖掉，是这类改动最常见的静默失败。
