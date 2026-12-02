---
name: paper-annotated-reader
description: Use when 用户说「用 HTML 讲论文/做成网页/做单页」。论文批注件或通用单页。
version: 1.5.2
author: W
license: MIT
metadata:
  hermes:
    tags:
      - paper-reading
      - annotated-html
      - teaching
      - deliverable
    related_skills:
      - research/paper-reading-coaching
      - productivity/docx
      - note-taking/obsidian
---

# 论文双栏批注件（paper-annotated-reader）

## When to Use

命中以下任一说法就直接开工，不反问形式：

| 用户说法 | 动作 |
| --- | --- |
| 「用 HTML 讲论文」「做成网页」「html 版」「网页版精读」 | 直接走本流程 |
| 「双栏批注」「英中对照」「论证结构可视化」 | 直接走本流程 |
| 「中文论文做一份批注件」 | 走本流程，`MODE='zh'` |
| 「汉化版」「中文翻译全文」「图片保留，每张图下面配解说」 | 走本流程，`MODE='bilingual'`；图一张不落，图注按下方三段式写 |
| 「纯中文版」「只要中文」「不要英文对照」（通常已有双语件） | **不重做批注**：从已有双语 HTML 抽取中文译文重排单语 PDF，见 `references/derive-chinese-only.md` |
| 「转 PDF」「导出图片/长图」「和网页端排版一样」 | 已有 html 就只走导出（`references/export.md`），不重做内容 |
| 「出个网页」「做成单页」「讲个概念给个网页」「出份实测报告」 | 走 **mini 模式**（见下方「mini 模式」一节）：不是论文就不要再套批注契约 |
| 「把这个会话 / 之前讲的那篇论文做成网页」「它的几步走讲给我」 | 走 **mini 模式**；内容从已有批注件反抽（见下方「内容底本」），不重取原文、不重做批注 |
| 「把这张思维导图 / 课程导图 PDF 做成 html」 | 走 **mini 模式**；先按下方「思维导图类输入」拆层级，不要套批注契约（导图没有论证链，切不出段落） |

与 `paper-reading-coaching` 的分工：那个是**交互式领读**（一站一停、等「下一个」）；这个是**一次性静态交付**——不提问、不逐站推进，直接产出可双击打开、可打印、可微信发送的 `.html`。

判据：用户说「讲给我听、带着我读」→ coaching；说「做成 HTML/网页/批注件」→ 本 skill；两者都要时说「先做一页报纸再领读」，先交付后领读。

## 交付形态（固定，不要每次重新设计）

**读者机制以「先猜 / 先判断」为界**：静态交付件只做轻量停顿（读前问、停读点折叠），**不提供答案记录，也不做双向导航**。读前问靠「跳到落点」到正文批注自行核对，停读点靠折叠展开自己答案——两处在读者心里过，不落地，彼此不互相跳转。判据：任何新机制只要能让人「填下来」或「跳回去」，就不属于静态件。

- 单文件 `.html`，内容不依赖运行时 JS 才能看见
- **双语模式**：左栏英文原文（五色高亮）+ 紧跟中文译文（浅米块 `#f0ece2` + 左侧细竖线）
- **中文单语模式**：左栏直接是中文原文（`src`），不挂译文块
- 右栏：逐段批注（段落功能 / 逻辑角色 / 技巧·漏洞 / 替代解释）
- **停读点挂在关键证据段之后**（`blocks[].stop`），节末 `section.stop` 只作兜底
- 全文之前：**读前 3–5 问**（`PREQ`）——每问带 `anchor` 指到正文回答它的那一段，问题旁给一个「跳到落点」链接
- 文末：论证总览（问题→论点→证据→反驳→结论、一句话主张、最强 vs 最弱）
- 插图：原文关键图（分割示例、方法流程、生存曲线）**必须进件**，整幅排在它支撑的那段之后，图片内联 data URI，交付件保持单文件；**每张图右上角 `− 100% +` 缩放**（30%–100%，步长 10，**100% = `min(原图宽, 栏宽)`**，即适应栏宽的最大显示尺寸；点百分比回到 100%），选择按图记忆，无 JS 时不显示工具条；**不要退回「两栏 / 大 / 满宽 / 原图」那类离散宽度按钮**——用户明确要求改成加减步进；**图注按来源分三段**写（`〔原文图注〕` / `〔按读图〕` / `〔批注〕`），来源前缀不切归属——规则与坏例见 `references/annotation-rubric.md` §三
- **「汉化版」的口径**：全文逐段中译（原文与译文并存），不摘要化、不改写成讲义。图注沿用上面的三段式，但 `〔按读图〕` 必须回答"这张图在证明什么"、`〔批注〕` 必须回答"这对读者自己的课题意味着什么"——只把英文图注译成中文不算解说，用户要的是那两句判断。
- **「纯中文版」不是「汉化版」**：前者只要中译单语（无英文原文栏、无批注栏），是拿去直接读/手机看/发组会的，从已有双语件派生而不是重做；后者是拿来对读核证的。判错方向会交出一份用户明确说「不要」的双语件。流程见 `references/derive-chinese-only.md`。
- 顶部：**冷海军蓝 `#0f2137`** 导航 + 五色图例 + sticky 章节条；文末总览**底色与正文纸色一致**（`--paper`，深字 + `rgba(15,33,55,.05)` 淡蓝卡片），靠左竖线与留白分层，不另起深色块
- **三档配色**（**每档都要算对比度，小字标签也算**：11px@600 仍按 4.5 而非大字号 3.0）：纸色（默认）/ 护眼 / 暗色，右上角三个按钮切换，选择记 localStorage，首屏跟系统 `prefers-color-scheme`；三档共用一套语义变量（`--paper/--ink/--card/--zh-bg/--note-bg/--preq-bg/--fig-bg/--rule/--y..--p`），加新组件一律用变量，不许写死颜色（**内联 `style="background:#…"` 会逃出主题**，五色 chip 用 `.chip.fn-y/.fn-r/.fn-b/.fn-g/.fn-p`）；暗色档插图 `filter:brightness(.86)` 压掉白底发光；五色图例色块也用 `var(--y)…`，才能和正文高亮同色；打印时强制浅色，且**必须连带撤销 `filter` 等非颜色属性**（`print` 里 `.fig img{filter:none!important}`，少了 `!important` 压不过 `html[data-theme="dark"] .fig img`）
- **字重基线 500**：CJK 正文（`.zh-text`/`.preq li`/`.note-val`/`.stop-a`）与全部中文小字标签（章节条、图例、`.sk-sub`、`.sk-card h4`、`.flow-step .ds`、`.preq-sub`）都用 500；Noto Serif SC 在 Windows 上 400 会细到"只有一个像素"，深色档 light-on-dark 会把发虚再放大一档；最小字号不低于 11px
- **插图宽度是本机浏览器偏好，不进交付物**：缩放比例存在 `localStorage['par-figw']`，只有读者自己那个浏览器（含他自己按 Ctrl+P）生效。`export-pdf.sh` / `html-to-longshot.py` 用独立 headless profile，localStorage 为空；转发给他人也不随文件走——**导出 PDF、长图、转发一律按 100% 默认宽度显示**。交付说明里不要暗示调宽会固化进文件。
- **字体是外链，字重只保证在线态**：`fonts.googleapis.com` 提供 `wght@400;500;600`。断网或墙内慢网时回落到系统 serif（装过 Noto Serif SC 可变字体的机器仍是 500，干净的 Windows 只有 400/700 两档，500 会就近落到 400）。这是已知降级，交付说明里不要承诺"离线也保持字重"。
- **主题是用户定过的偏好：冷蓝是默认，暖墨褐试过并被用户否掉**，不要主动换色；`verify.py` 把 `--navy:#0f2137` 当锚点断言，暖色残留直接 FAIL
- 移动端单栏；`@media print` 单栏讲义版，`@page{size:A4;margin:12mm 13mm}` 与 `h3.sec{break-after:avoid}` 已在模板里（`verify.py` 会拦回归）
- 字体 Lora / IBM Plex Sans，中文回落 Noto Serif SC / Songti SC / 宋体

## 流程

### 1 选篇

必须同时满足：

- 有可引用的全文：arXiv / PMC / 开放期刊 HTML、机构库或作者主页 PDF、CNKI 等用户提供的合法全文
- 论证链完整、有真争议可批注（AI 评测、医学影像、方法学论文尤其合适）
- 正文切成可控段数（预算见 `scripts/verify.py` 的 `BLOCK_BUDGET`）；60 页综述不整本做，选一章或围绕一个问题选若干节

中文材料不要求双来源交叉核对——只有一份 PDF 就照实写（`source_of_record=PDF`），不要宣称做过对照。

给用户一句选篇理由，然后直接开工——"做一篇试试"是执行指令，不是征询。

**取不到全文就不开工**：只有摘要就产出的"汉化件"等于伪造正文。出版方站点被 WAF 挡住时，先按 `web/blocked-page-recovery` §0 判 OA 档位；`bronze` 且只有出版方一处副本时，直接把下载链接开给用户、约定落点，拿到 PDF 再动工。

### 2 取全文，先定底本，再交叉核对

1. `web_extract` 取 PDF 全文（`char_limit` 给到 30000 以上）；英文论文同抓 `https://ar5iv.labs.arxiv.org/html/<arxiv-id>`（或 PMC HTML）
2. **指定一个底本**（`source_of_record`），`_data.js` 的 `en`/`src` 只从底本灌入，另一源只作证据补充。默认选**文本最完整、可定位页码**的那个；实测定 FairEval（arXiv 2305.17926v2）PDF 11 页、数字齐全，ar5iv 正文行内数字被吞（见第 3 条），底本必须取 PDF
3. 两边都会失真，方向相反，别预设谁更可信：
   - PDF 抽取会**吞段、合并图注、丢序号**——"First… Third…" 这种断裂先怀疑抽取
   - ar5iv/HTML 会把**行内数字**（`$9.8\%$` 这类数学模式）转成图片，文本层直接丢数字；表格里的数字是纯文本，保留
4. 判据：**任一方缺失，都不能单独证明原文缺失**；两源冲突时回到 PDF 页面图像或出版方 HTML 核验；两源皆无才判"原文缺陷"

判据落地例子：批注里写"66/80 次冲突"，ar5iv 正文查不到、PDF 有，以 PDF 底本为准，不判作者硬伤也不判抽取幻觉。

### 3 切段

- 按正文章节切，一个论证单元一段（摘要 1–3、引言 3–4、方法 3–5、结果 4–7、讨论 3–4、结论 0–2）；五节定稿常落在 22–25 段，方法/结果偏多是因为每段要独立成论证单元，而不是因为切得细
- 每段给一个稳定 id（`abs-1`、`method-2`…），全篇唯一；读前问的 `anchor` 与段落级停读点都靠它定位
- 段数是硬指标：`verify.py` 拿 `_data.js` 的 `blocks` 总数比对，不看渲染后元信息（那是同源自证）

### 4 写内容（质量线）

按 `references/annotation-rubric.md` 写，要点：

- `en`/`src`：原文 + 五色 `<mark>`，单段处数按 `verify.py` 的 `MARK_TARGET`/`MARK_HARD`（目标区间与硬限都在那一个地方），黄色每段最多 1 处
- `zh`：意译，像中文学术论文，术语保留英文，**不加高亮**
- 批注四段式：段落功能（4–6 字）/ 逻辑角色 / 技巧·漏洞 / 替代解释（`alt`）
- `note` 的合格判据是**可回指锚点**（数字、引文、指标名、可定位结构事实），不是措辞；直接引用的数字要能在原文查，派生数字进 `calc`，表格里的数字先把表抄进该段 `en`（见 rubric 第三节）
- `alt` 触发式必填：指标漂移 / 边缘显著 / 金标准是他人标注 / 比较公平性 / 选择性呈现
- 停读点对准本节最硬的一条证据；读前问必须能被某一段直接回答

### 5 写数据文件（不手改模板）

新建 `<paper>_data.js`（放 scratch，不入库，交付只给 html）：

```js
const MODE = 'bilingual';            // 或 'zh'

const DATA = [
{id:'s-abs', title:'摘要', en:'Abstract', blocks:[
  {id:'abs-1',
   en:`...<mark class="y">论点</mark>...`,   // 双语模式必填；zh 模式不写
   zh:`...中文意译，不加高亮...`,              // 双语模式必填；zh 模式不写
   src:`...中文原文 + 五色高亮...`,            // zh 模式必填
   fn:'结论先行',                             // 3–8 字
   role:'这段在论证链里的位置。',
   note:'可核查的技巧或漏洞，必须含锚点。',
   alt:'这段结果还能怎么解释；排除了哪种、留下哪种。',  // 触发式必填
   calc:'0.931 - 0.815 = 0.116',                     // 派生数字记算式
   stop:{q:'读者能自己动手判的问题', a:'可操作的下一步'} // 挂到这一段之后
  }
], stop:{q:'...', a:'...'}}                          // 节末兜底，可省略
];

const PREQ = [                                       // 3–5 条
{q:'先猜：AUC 会掉 0.01 还是 0.15？', anchor:'abs-1'}
];

const META = {                                       // 13 个占位，缺一 build 就报错
'__PAPER_TITLE_CN__':'中文标题', '__COURSE__':'副标题/场景',
'__SOURCE_LINE__':'期刊 · 年份 · doi', '__PAPER_TITLE_EN__':'英文全名',
'__AUTHORS__':'作者列表',
'__DS1__':'问题', '__DS2__':'论点', '__DS3__':'证据', '__DS4__':'反驳处理', '__DS5__':'结论',
'__ONE_LINER__':'一句话主张', '__STRONG__':'最强处', '__WEAK__':'最弱处'
};
```

原文有图就加 `FIGS`（第五个顶层 const，可省略）：

```js
const FIGS = {
  fig1: {file:'figs/fig1.jpg',           // 相对数据文件目录
         alt:'六幅轴位 MRI，肿瘤区用绿线勾出',
         cap:'图 1 · 肿瘤感兴趣区勾画示例',
         note:'原文 Figure 1：…；读图提示：上下两排是同批患者的两套序列'}
};
// 段落里引用：{id:'method-3', fig:'fig1', en:…, zh:…, fn:…}
```

build 把 `file` 读成 base64 注入 `FIGS_IN`，html 因此自包含、离线可看。`alt`/`cap` 必填（门禁查），`note` 写进图注当读图锚点——图不是装饰，要说清它支撑哪条论断、哪一处最该警惕。裁图用 `scripts/pdf-figures.py`（按页 + pt 框批量导出、自动收白边），裁完必须人眼看图例与边框。

`MODE` 与 `META`/`DATA`/`PREQ` 是四个必填的顶层 `const`（渲染脚本会读 `MODE`），别把模式塞进 `META`；`FIGS` 是可选的第五个。

### 6 生成 + 静态预渲染（两条命令）

```bash
OUT="C:/Users/Yanz/Desktop/xxx-annotated.html"
rm -f "$OUT"          # 先删旧件：build 失败不写文件，prerender 会对旧件报 SKIP，看着像成功
node scripts/build-from-data.js <data.js> "$OUT"
node scripts/prerender.js "$OUT"
```

`build` 校验不通过就退出、不生成半成品（缺字段/坏 id/锚点指不到段/mark 数越界/占位缺失，错误一次列全）。`prerender` 在最小 DOM 桩里**执行模板自带的渲染脚本**，所以预览与交付是同一份渲染逻辑，再不会出现"预览有、交付没有"。

内容不能靠运行时 JS 生成：JS 被禁、CSP 收紧、内嵌查看器不执行脚本时，纯 JS 渲染的页面是整页空白，看起来像文件坏了。

### 7 验收（缺一不可）

```bash
python scripts/verify.py "<out.html>" <data.js>
```

**必须 0 fail 才能交付。** WARN 口径以 `verify.py` 为唯一来源（`build` 只报 FAIL，不再重复告警）。

**改完模板/脚本/文档，手上已有的交付件全部重生成（html 再导 PDF）并在产物层复核**——旧产物里的旧文案、旧样式不会因为源码改了就消失，源码 grep 全绿不代表用户手上那份是新版。三层边界写死在脚本里：

| 层 | 查什么 | 处置 |
| --- | --- | --- |
| FAIL（结构） | 占位残留、脚本未剥离；**存在内联 `background` 色值**（逃出主题变量，暗色档必现浅底浅字）；**主题规则设了 `filter` 而 print 块没有 `!important` 撤销**；`@page` 与 `break-after` 在位（按选择器匹配，写在 `@media print` 里也算）；节/段/停读点/高亮计数对 `_data.js`；**META 与页头散文自称的「N 节 / N 段」必须等于源数据计数**；块 id 唯一且与源一致；读前问 3–5 条且 anchor 全部命中、卡片条数与源一致；mark 色值 ∈ 五色、译文无高亮、黄 ≤1/段；`data-lang` 与模式一致、zh 模式无译文块；**主题锚点 `--navy:#0f2137` 断言 + 无条件扫暖色残留 + 无 `--chrome*` 变量名**（冷蓝专用门禁）；内联脚本 `node --check`；插图 `<figure>` 与 `<img>` 同数、全部 `data:image/` 内联无外链、`alt` 非空、每张有 `− / 百分比 / +` 三个控件、宽度由缩放脚本按 `min(原图宽, 栏宽)` 算、不写死 `width` 属性；三档主题块齐备且切换按钮在；顶层 `const` 未撞 window 保留名（`top/self/window/document/name/length/parent/frames/status`，撞了整个 script 静默不执行）；**`<title>` 仍是模板默认值（`PAPER · 双栏批注`）或为空**（`check_title`） | 阻塞交付 |
| WARN（阈值） | **对比度 `check_theme_contrast`**：纸/护眼/暗/print 四套底色各按**自己那套字面值**算 25 对「文字 × 底色」（正文、译文、批注、读前问、图注、停读点、总览 6 处、五色 chip），`--card` 这类 `rgba` 先按本档 `--paper` 做 alpha 合成再算；任一侧取不到色值必须 `warn` 出声，不许 `continue` 静默跳过；**禁跨档复用常量**。单段高亮不在目标区间、`alt` 覆盖低于参考下限、段数不在预算、无停读点、`note` 无锚点、`note` 数字在全文与 `calc` 里都查不到、`calc` 算式算术不成立、审计关键词段落缺 `alt`、html 超 6MB（插图内联撑大） | 进人工复核清单，不阻塞。**这些是粗筛线索，不是触发判据**——`显著` 既可能是被批注的引文也可能是空结论，词表/正则分不清，谁把它们升成 FAIL 就是重演误杀 |
| 人眼（脚本永不判） | `note` 是否真构成可核查漏洞、`alt` 是否真排除一种留下一种、读前问能否被正文直接回答、停读点是否读者能自己判、译文失真、五色语义用对与否、长图切点观感 | 必须自己看 |

浏览器侧仍需人眼确认（脚本查不了观感）：

- 桌面 1440 截图 + 移动 390 截图：无横向溢出（`scrollWidth <= innerWidth`），双栏正确塌成单栏
- 截图前断言 `scrollY === 0`
- 点一个章节锚点，确认标题 `top ≥ --navH`
- 配色观感：三档各截一张，确认没有深底压深字、没有漏改的浅色块（结构项已由 `verify.py` 查）；**改过任何颜色变量或加了带底色的组件后，跑一遍 `scripts/contrast-audit.js`**——它在浏览器里按实际合成底色逐元素算 cr，能抓到 token 级门禁看不见的三类漏网：内联 `style="background:#…"` 写死的浅色、祖先链上的半透明叠加、某选择器实际引用错了 token。三档都要 0 处 <4.5；11px@600 的小字标签也按 4.5 判，不算大字号
- 插图观感：图有没有被切、图例（KM 图的 `≤ median / > median` 常在坐标轴下方）在不在、期刊装饰边框与四周纸白有没有裁掉、小图有没有被放大糊掉、`−`/`+` 点着是不是真的变宽变窄、手机小屏上还能不能缩小（基准必须是 `min(原图宽, 栏宽)` 再乘百分比）、打印时工具条有没有消失（结构项已由 `verify.py` 查）
- 新增或改动任何 JS 交互（配色三档、插图 −/+ 缩放、回顶、进度条）必须在浏览器里真点一遍并回读状态（`data-theme`、`aria-pressed`、`img.style.width`、`scrollY`、`innerWidth`）：`node --check` 只证明语法合法，不证明跑起来——顶层 `const top` 撞 window 保留名时脚本整段不执行，静态检查全绿而功能全瘫。状态键、可复制的回读片段、以及「暗色 + print 双条件」的打印态验法见 `references/interaction.md`；小屏必须另跑一遍缩放断言
- 汇报改动给数值不给形容词：宽度写 px、缩放写百分比、字号写 `font-weight` 与最小 px、对比度写 cr 值。用户说「太细」「太大」都是在指某处具体数值，回「已优化」等于没说
- 交付：绝对路径 + `MEDIA:`，一句话说明怎么用（双击打开 / Ctrl+P 导出）；**交付消息里必须带一句「图宽只在你本机生效：你自己 Ctrl+P 会带上调过的比例，随件附的 PDF / 长图 / 转发一律按 100% 默认宽度」**——漏这句，读者调完宽导出发现没变会以为文件坏了
- **交付前核「正文之外的两处」**：`<title>`（浏览器标签页与「另存为」默认名）与 `@page`（打印纸型）。这两处各有模板硬编码的默认值，不跟正文标题/样式走，build 期才被注入——正文标题写得再对，标签页照样显示「MINI · 单页讲义」。第一处已由 `check_title` 拦，第二处靠 `@page{size:A4}` 断言

## 导出 PDF / 长图

见 `references/export.md`（宽度先算、Chromium headless、微信与桌面两套交付口径）。导出后用门禁复查：

```bash
python scripts/verify.py --pdf "<out.pdf>"    # 页数 / A4 纸型 / 中文可抽取 / 无 file:// 页眉
# 这一支要 import pymupdf；shell 里的 python 若是别处的 venv（报「缺 pymupdf」），
# 换 "$LOCALAPPDATA/hermes/hermes-agent/venv/Scripts/python.exe" 跑，别去装包
python - <<'EOF'    # 文本层反查：该隐藏的控件、该换掉的旧文案，一个都不该被印出来
import pymupdf
t = "".join(p.get_text() for p in pymupdf.open(r"<out.pdf>"))
print({k: t.count(k) for k in ("100%", "原图", "两栏", "闭环")})   # 期望全 0
EOF
```

**PDF 文本层是「隐藏元素是否真的隐藏」的唯一机器证据**：`display:none` 的内容不会被绘制、抽不出字；抽到了就是打印媒体查询没生效（最常见是特异性被打败——`html.js .x{display:flex}` (0,2,1) 压过 print 里 `.x{display:none}` (0,1,0)，必须加 `!important`）。别靠截图核——控件字小、贴着图注，人眼会放过，而它真的会被印在纸上。

## mini 模式（任意单页，不走批注链）

论文的双栏批注契约（段落 id、五色 mark、读前问、停读点、`alt`）是给**论证链**用的。日常「出个网页讲个概念 / 出份实测报告 / 做张对比表」，套那套契约会变成 25 段论文格式，写的人累、读的人也累。

mini 模式复用同一套视觉语言（冷蓝 `#0f2137`、三档配色、A4 打印块、静态预渲染），但数据模型只有两层，正文一律写 Markdown：

```js
const META = {title:'必填', sub:'一句话结论', kicker:'顶栏小标签',
              hero_kicker:'标题上方小标', meta:'来源 · 日期', source:'页脚左', stamp:'页脚右'};
const DATA = [
  {id:'s-xxx', title:'节标题', blocks:[
    {type:'p',        md:'段落，支持 **粗**、*斜*、`code`、[链接](url)、- 列表、> 引用'},
    {type:'cards',    cols:3, items:[{h:'标题', md:'正文', tag:'可选小标'}]},
    {type:'table',    head:['指标','A','B'], rows:[['x','1','2']], caption:'表 1 · …', align:['','num','num']},
    {type:'timeline', items:[{when:'Step 1', h:'标题', md:'正文'}]},
    {type:'callout',  tone:'info|warn|good', h:'小标', md:'正文'},
    {type:'code',     code:'原样文本'},
    {type:'figure',   key:'fig1'}
  ]}
];
const FIGS = {fig1:{file:'figs/x.png', alt:'…', cap:'图 1 · …', note:'可选'}};   // 可选
// 也可用 url 代替 file：{url:'https://cdn…/x.png'}，走外链图床，交付件只剩几十 KB
// 两者同时给时以 url 优先；url 必须是 https（build 会拦）
```

**八条硬约束**

1. **只写 md，不写块级 HTML**。`build-mini` 见到 `<div>`/`<p>`/`<table>` 直接 fail——排版一律由模板渲染器生成，模型不碰 CSS。
2. **行内高亮只用五色语义**（`<mark class="y|r|b|g|p">`），别写 `<span style="color:…">`。
3. **节 id 用 `s-xxx`**，目录自动生成并做断链校验。
4. **节标题同时是顶部章节条的文字，控到 6 个汉字以内**。章节条不换行、只横滑，11 节即使每节 5–9 字，1440 视口下最后 1–2 条仍落在横滑区——这是预期，别为塞下全部条目而把标题压成缩写。长解释放到下面正文第一段。
5. **`cards.cols` 只能是 2 / 3 / 4**。单条卡片不要写 `cols:1`（`build-mini` 直接 FAIL，报「cols 只能是 2/3/4」），改成 `p` + 列表。
6. **渲染器没有嵌套列表**：md 只认平级 `-` 与 `1.`，缩进不产生子列表。层级比 `cards` 深时（导图常见的 4 层），用卡片 `h` 承担二级主题、卡内 `**标签**：内容` 扁平条目承担三/四级，不要指望缩进表达。
7. **表格不留“同上”空单元格**，见下方「表格与窄屏」。
8. **`cards` 单块最多 8 张**：超了 `build-mini` 直接 FAIL（「10 张卡，超过 8（改用表格或分节）」）。10 条并列要点拆成两个 `cards` 块（5 + 5），别压成一张长表——拆块更接近复习时的扫读节奏。

**思维导图类输入（XMind 导出的单页超长 PDF）**

- 识别：`page_count == 1`、页面高宽比 ≥ 3（实测 1607×6716 pt）、`get_text()` 几千字、`get_images()` 为 0 而 `get_drawings()` 几百条——连线和圆角框都是矢量，所以「无内嵌图」不等于「无结构」。
- 文本层是主题树的**深度优先遍历**，不带任何层级标记：拿它当内容清单，别当目录树。
- 层级靠看图定：`get_pixmap(dpi=100)` 后竖切 8 等分、每片缩到 1100px 宽逐片读，一片能读清 2–3 层。不要用文本坐标聚类推父子——连线是曲线，聚类出的「列」会把括号注、浮动附注和同级主题混在一起。
- 转录纪律：保留原图写法（`【基本观点】`、`(一)(二)`、`&&`），页码照抄；原图自身的缺陷（编号断号、错别字）**照录并在件内单独一句说明**，不静默修正——它是读者复习时要核对的锚点。
- 卡片分工：一节 = 导图的一条主线分支；`cards` 的 `h` = 二级主题（导图的 `【xxx】`），卡内 `**标签**：内容` = 三/四级；`p` + `ol` 只留给 5 条以上的连续原理（如八条基本观点）；跨主体的对应关系（提法 → 归类）用 `table`。

**内容底本：优先复用已交付的批注件**

同一篇论文已经交过双语/单语批注件时，它就是现成底本：`b-<id>` 里的 `.zh-text` 与批注行（段落功能 / 逻辑角色 / 技巧·漏洞 / 替代解释）已经含齐全部数字、算式和判断，直接反抽重排成走读单页即可，**不要重跑 `web_extract` 取原文**。好处是数字与用户手上那份完全一致，省一遍取全文与核数；代价是素材不能超出批注件已覆盖的范围——需要新数字才回原文补。反抽的选择器与「匹配 0 条」的坑见 `references/pitfalls.md`（改文档 / 引用既有内容）。

**第二份底本：把打印提要 / 讲义并进已交付件**

用户丢来第二份材料说「结合这个」「在 html 里面结合」时，是**合订**，不是重做：

- **两源分工固定**：骨架件（导图 / 已有批注件）给层级与考点归属；提要 / 讲义给**可写进卷面的定型句子**。同一知识点两边都有时留提要的措辞，导图独有的细节（历史地位三条、科学划界、选题五原则）保留。
- **每条内容标来源**：卡片 `tag` 写 `'提要 三'` / `'导图'`，读者才知道哪句是原文口径、哪句是重排补的。不标就变成两份材料混成一锅。
- **节数是硬约束不是软目标**：`verify-mini.py` 在 >12 节告警。合订必然超，靠**合并维度相近的章**回到 12 节（朴素 + 机械 → 一节「形态演进」；问题 + 选题 + 方法 → 一节），而不是删内容或让节数破线。
- **第二份材料常是「无文字层」的打印件**：`get_text()` 空、`get_images()` 0、`get_drawings()` 上千条 = 文字被导出工具转成了矢量轮廓（整页 A4 打印版最常见）。判据看 `get_drawings` 的量，不是看页数。转录走 `dpi=260` 渲染 + 上下 **52% / 45% 重叠**切块逐块视读——重叠那 7% 是防跨块断行，不能省；别指望低 dpi 读小字级要点。
- **源件自身的矛盾写进件内，别静默处理**：标题写「十大」实列 8 项、编号从（五）跳到（七）这类，用表 `caption` 或 `callout` 记一句「按 8 项记，别去找缺的两条」。静默补齐读者复核时找不到原处，照抄则把错带下去。

**先判是删减还是重写。** 用户点名一份底本说「只用它」「用这份重写」时，直接按那份底本自己的章号与措辞重建 `DATA`：章数照它、节标题照它、每节要点照它的原文。不要在已合订好的骨架上按来源标注做减法——删减留下的是「新底本的章号 + 旧稿的章节切分 + 没有被标注却属于另一份底本的内容」这种中间态，用户看到后必然再要求重写一遍，白跑一轮。只有要求确实是「去掉一部分、其余不动」时才走删减。

底本原件已不在磁盘时，先找上一轮的渲染产物：scratch 里的 `hd_*.png`（dpi260、页面上/下半）与 `zl_*.png`（整页 dpi150）就是原文，配合当时的 `crop*.py` / `probe*.py` 可还原页序与切分（`probe_z.py` 里写着原 PDF 路径，`crop.py` 的索引列表就是被高清渲染过的页）。直接视读重录，别因此回头找用户要文件。

确实要删减时，删的是「那份底本独有的块」，不是把另一份也削掉：

- **判据在数据文件自己的来源标注上**：`tag:'导图'` 一类卡片、正文里「××补：」「原文编号」「旁批」开头的句子，就是那份底本独有的，整块移除；另一份底本的句子只改措辞（去掉「另外一个底本说」这类叙述），不删内容。
- **删块用行号批删 + 替换表全量预检**：先把要删的行号列成集合一次删完，再对剩余文本做 old→new 替换；替换表**先校验每处命中数 == 1 再统一 apply**。逐条 `assert` 会在第一条不匹配处中断，改一处跑一次，删过的行号还会漂移。
- **cards 删到只剩 1 张时保持 `cols:2`**：`build-mini` 只认 2/3/4，顺手改成 `cols:1` 会直接 FAIL；单卡在 `cols:2` 下本来就会占满一栏。
- **删完必须扫导航层**：`s-*` 总览表里的「关键考点」是手写文本，不跟着块一起删，会留下已移除的考点名（页面显示清单里有、正文里没有）。删完 grep 被删块的标题名词（如「科学共同体」「五形态」），命中就同步改表格。
- **回报删了什么**：交付时按章列一份「已移除的 ×× 独有考点」清单，用户扫一眼就能说「第 3 条加回来」。只说「已按要求只保留提要」等于把核对成本推回给用户。
- **重写后回报「底本缺什么」**：底本没有、旧稿有、且属常见考点的内容（选题五原则、科学划界、默顿四规范这类），按章列清单交回去，一句话就能决定补不补。重写不等于丢弃——把判断权交回用户，比默默少一块内容安全。

**图：正文提到就必须进件**

- 只要正文出现「图 1 显示…」「六张图各自证明什么」这类叙述，`FIGS` 就不是可选项，必须把原文位图导出并以 data URI 内嵌。漏图时门禁照样 `0 fail`——`verify-mini.py` 只查「有图时结构对不对」，查不出「该有图却没有」。交付前把正文里的「图 N」逐个点一遍，和 `<figure>` 数量对齐。
- 优先用 `pymupdf` 抽 PDF 内嵌位图，无损且比按坐标裁页快：
  ```python
  import pymupdf
  doc = pymupdf.open(pdf)
  for i, page in enumerate(doc):
      for img in page.get_images(full=True):
          info = doc.extract_image(img[0])   # width / height / ext / image
  ```
- 同一页可能压着两张图，`get_images` 的返回顺序与图注顺序无关（流程图和架构图同页时最容易弄反）：每张导出来看一眼再命名，不要按顺序猜。期刊页眉横幅、logo 条不是插图，按尺寸与内容剔除。
- 图注沿用三段式（`〔原文图注〕` / `〔按读图〕` / `〔批注〕`），`note` 至少写一句「这张图在证明什么」和一句「哪里最该警惕」。
- **图内文字是可以直接核对的事实来源**：流程图各分支相加是否等于总数、ROC 曲线与表中指标是否同向、坐标轴标签有没有被裁。顺手验算，不一致就是审稿级发现，值得单独写成一条批注。

**表格与窄屏**（`verify-mini.py` 只查行列数一致，查不出溢出）

- **表格最多 5 列**。指标多的表拆成「主表 5 列 + 一行纯文本补 recall/precision」；7 列表在 390px 下会挤出容器被裁掉，而门禁仍是 `0 fail / 0 warn`。
- **不要用空单元格表示“同上”**：首列留空渲染出来是一片空白，读者以为是漏内容；窄屏下被压成逐字换行（「马克思／主义／自然／观」）。把维度并进类型列（`求解 · 是什么`、`学科性质 · 基础理论问题`），或拆成两张各带小标题的表。
- 桌面整页观感一次拍完再切：`msedge --headless=new --window-size=1440,10000 --screenshot` 出一张，再用 PIL 按 1100–1200px 高切片逐片看，比逐屏滚动省掉一半工具调用。
- 断溢出要量元素，不是量文档：`document.documentElement.scrollWidth` 可能仍是 390（容器裁切），真正超界的是 `table.getBoundingClientRect().right > innerWidth`。用 CDP `Emulation.setDeviceMetricsOverride({width:390,mobile:true})` 后逐个元素取 right 值，列出超界项再改数据。
- **重建后先 `page.reload()` 再测量**。同一标签页里的旧文档不会因为磁盘文件变了就重排，拿旧布局下结论会误判成「修了也没用」。
- **`--window-size=390` 的 headless 截图不能用来验窄屏**：Chromium 窗口有约 500px 的最小宽度，布局按 500 排、图片按 390 裁，看起来像长句被右边界切断，实际没有溢出。窄屏只认两种证据：CDP `Emulation.setDeviceMetricsOverride({width:390,mobile:true})` 之后截图（`Page.captureScreenshot` + `captureBeyondViewport`/`clip`，base64 落盘），或逐元素 `getBoundingClientRect().right` 与 `innerWidth` 比。`--window-size` 只用来拍桌面整页（≥1000）。
- 路径要 URL 编码（中文文件名必做）。

三条命令，和批注件同一套节奏：

```bash
OUT="C:/Users/Yanz/Desktop/xxx.html"
rm -f "$OUT"
node scripts/build-mini.js <data.js> "$OUT"
node scripts/prerender-mini.js "$OUT"
python scripts/verify-mini.py "$OUT" <data.js>     # 必须 0 fail 才能交付
```

**mini 与批注件的分工**

| 判据 | 走批注件 | 走 mini |
| --- | --- | --- |
| 对象 | 一篇有论证链的论文 | 概念、方案、实测、对比、流程 |
| 模型要写的 | en/zh + fn/role/note/alt/calc | 只有 md |
| 段数 | 22–25 段（预算门禁） | 不设下限，12 节以上告警 |
| 读者机制 | 读前问、停读点、论证总览 | 无（单页只求读完） |

导出 PDF / 长图沿用 `scripts/export-pdf.sh`、`scripts/html-to-longshot.py`。html 侧断言 `@page{size:A4}`、`break-after/inside:avoid`、`filter:none!important`；导出后跑一次 PDF 门禁，用文本层反查控件有没有被印上去：

```bash
bash scripts/export-pdf.sh "$OUT" "${OUT%.html}.pdf"
"$LOCALAPPDATA/hermes/hermes-agent/venv/Scripts/python.exe" scripts/verify-mini.py --pdf "${OUT%.html}.pdf"
# 期望：A4 每页、中文可抽取、纸色/护眼/暗色/回到顶部/100% 全 0 次
```

**mini 门禁查什么**（`scripts/verify-mini.py`）

- FAIL：`data-src`/`render-src` 未剥离、`__占位__` 残留、主题锚点 `--navy:#0f2137` 缺失、缺 sepia/dark 主题块或三个配色按钮、缺 `@media print`/`@page A4`、打印未撤销 `filter`、**内联 `background:#…`**、图片既非 data URI 也非 https 外链或缺 alt、`<figure>` 与 `<img>` 数不等、**插图缺 `− / 100% / +` 缩放工具条**、图注为空、section id 重复或缺 `h2.sec`、目录项数与节数不等或锚点断链、表格行列数不一致、卡片栅格非 `c2/c3/c4`、时间线某项缺标题、非法 callout tone、内联脚本 `node --check` 失败、**`<title>` 仍等于模板默认值（`MINI · 单页讲义`）或为空**、文件 >6MB。
- WARN：三档 + 打印共 16 对「文字 × 底色」对比度 <4.5、节数 >12、段落数 >90。
- 人眼：观感、窄屏塌陷、分页、文案是否读得通。

改模板或脚本后跑 `bash scripts/regress.sh`，四张样张（双语 / 中文 / mini 三布局 / mini 纯文字）都要 `0 fail / 0 warn`。

**什么时候不值得走 mini**：省的是模型输出，不是文件体积——省下来的那部分正好等于样式表的体积，所以收益随**模板复用率**放大。判据只有一条：**这次交付会不会被再次打开、打印或转发**。会，就值得生成单页；只是聊天里回一段话，直接回文字（多出的 3 次工具调用比省下的 token 更贵）。拆分的成立条件同样是这一条：出错时错误能否收敛到模板——能收敛，拆分就成立；错误仍分散在每次输出里，拆分只是换了个地方出错。

## 改版：主题色 / 字体 / 挪区块

见 `references/restyle.md`。模板 `:root` 已是冷海军蓝主题（`--navy:#0f2137`），换色只动 `:root` 与总览块，别逐个选择器改。

## 坑

见 `references/pitfalls.md`。那里同时列了「已由模板保证、不要再手工做」的清单。

- **外链图床优先用 `gcore.jsdelivr.net`**：本机无代理时 `cdn.jsdelivr.net`、`fastly.jsdelivr.net`、`raw.githubusercontent.com` 全是 `ERR_CONNECTION_RESET`，`gcore.jsdelivr.net` 正常。PicGo 返回的 `cdn.jsdelivr.net` 链接把域名换掉、路径不动即可；换完要在真实浏览器里断言 `img.naturalWidth > 0`，别只信上传脚本的 success。
- **浏览器标签页的标题来自 `<title>`，不来自正文标题**：模板 head 里那行是硬编码的，`build-mini.js` / `build-from-data.js` 已在 build 期换成 `META.title` / `__PAPER_TITLE_CN__`，门禁也判了 FAIL；仍显示「MINI · 单页讲义」就是拿了旧 build 产物或手改过 html。改标题只改数据文件。
- **mini 与批注件的插图缩放共用 `par-figw`、figure id 都是 `f-<key>`**：同一浏览器里两套页面的同名 key 会互相继承百分比。需要隔离就改 mini 的 KEY。
- **暗色档 `filter:brightness()` 会让 `<img>` 自成一个 stacking context，压住没写 `z-index` 的绝对定位工具条**。症状很具体：浅色档六张图都有 −/100%/+，暗色档只剩那几张没铺满栏宽的图有。两条一起做：`.fig-tools{z-index:2}`，且**工具条节点放在 `<img>` 之后**（DOM 顺序兼作兼容），改完用 `document.elementFromPoint(工具条中心)` 逐图断言拿回的是 `BUTTON.fig-pct`，别只看 `display:flex`（那只证明渲染，不证明没被遮）。

## 交付台账与改动台账

改了什么、做没做，看 `references/changelog.md`；交付了哪几篇、带没带齐机制，看 `references/paper-index.md`。两份表都只追加，不靠群聊记忆。


每交付一件往 `references/paper-index.md` 追加一行。表有两套列：`features`（读前问/段落停读点/单语三个布尔，给选篇看）与 `trigger_blocks / trigger_sections / alt_on_trigger`（给阈值校准看，分母是人工判定的「本该写 alt 的段数」，不是全文段数）。无触发段或只有 1 个触发节记 **N/A**，不记 0%。阈值只在 `verify.py` 顶部四组常量（`MARK_TARGET` / `MARK_HARD` / `ALT_MIN` / `BLOCK_BUDGET`）里改，文档与 build 不复述数字。

## 发布到 GitHub

仓库：`https://github.com/yz1128/paper-annotated-reader`（private）。

skill 本体在 hermes 仓库维护，发布是单向导出，**不要把 hermes 整个仓推上去**——它的历史里有 71 个版本的 `config.yaml` 和 `memories/USER.md`。

```bash
SRC="$LOCALAPPDATA/hermes/skills/paper-annotated-reader"
DST="$LOCALAPPDATA/hermes/cache/scratch/gh-skill-repo"
rm -rf "$DST"/{scripts,templates,references} "$DST"/SKILL.md
cp -r "$SRC"/. "$DST"/
cd "$DST" && git add -A && git commit -m "sync: $(date +%F)" && git push
```

推前 `export HTTPS_PROXY=http://127.0.0.1:7890`（FlClash）。验证推送用 `git ls-remote origin refs/heads/main` 对比本地 HEAD，别靠 curl 打 API（匿名配额很低）。

## 支持文件

- `templates/annotated-reader.html` — 完整骨架（冷蓝主题 CSS + print 块 + DATA/PREQ/META 占位 + 渲染脚本）
- `templates/mini-page.html` — **mini 单页骨架**（独立 CSS + Markdown-lite 渲染器 + cards/table/timeline）
- `templates/example-mini.js` — mini 回归样张（三种布局 + callout/code/figure）
- `templates/example-mini-plain.js` — mini 纯文字样张（默认块类型、列表、五色 mark）
- `templates/figs/demo.png` — mini 样张用插图（回归用，4.7KB）
- `templates/example-data.js` — 双语回归样张（3 节 7 段，含段落级/节末停读点、alt、calc、读前问锚点）
- `templates/example-data-zh.js` — 中文单语回归样张（4 段）
- `scripts/build-from-data.js` — 数据文件 → 待预渲染 html，含全部字段校验
- `scripts/prerender.js` — 在 DOM 桩里执行模板渲染脚本，产出静态 DOM 并剥离脚本
- `scripts/verify.py` — 交付门禁（FAIL / WARN / 人眼 三层）
- `scripts/build-mini.js` — mini 数据文件 → 待预渲染 html（块类型、列数、id、图注校验）
- `scripts/prerender-mini.js` — mini 的静态预渲染（执行模板 render-src 后剥离）
- `scripts/verify-mini.py` — mini 门禁；`--pdf` 分支查 A4/中文/控件漏印
- `scripts/export-pdf.sh` — html → A4 PDF（自动挑 Edge/Chrome，缺 `@page` 会告警）
- `scripts/html-to-longshot.py` — html → 整页长图（CDP captureBeyondViewport）
- `scripts/pdf-figures.py` — 论文 PDF 按「页 + pt 框」批量导插图，自动按内容 bbox 收白边（见 pitfalls「取原文插图」）
- `scripts/regress.sh` — 一键回归（四张样张必跑：2 批注 + 2 mini；真件与 PDF 可选传参）
- `scripts/contrast-audit.js` — 浏览器内「渲染真值」对比度审计（逐元素合成实际底色算 cr，三档一组跑完），改过任何颜色后必跑
- `references/interaction.md` — 配色/缩放/进度的状态键与浏览器回读片段（含小屏重跑）
- `references/annotation-rubric.md` — 五色边界、锚点判据、alt 触发条件、数字纪律、中文套话
- `references/export.md` — PDF / 长图 / 宽度决策 / 交付口径
- `references/derive-chinese-only.md` — 从双语件派生纯中文单语 PDF（DOM 抽取、图注去英文/去批注、headless 导出与验收）
- `references/restyle.md` — 换色、换字体、挪区块
- `references/pitfalls.md` — 仍会踩的坑 + 已模板化清单
- `references/paper-index.md` — 交付台账（features + 校准列 + 底本）
- `references/changelog.md` — 改动台账（状态 / 落地行号 / 判不做的理由）

## 回归自检（改脚本后必跑）

```bash
cd "$LOCALAPPDATA/hermes/skills/paper-annotated-reader"
bash scripts/regress.sh                                  # 四张样张（2 批注 + 2 mini）
bash scripts/regress.sh "$OUT" "<真件.html>" "<真件_data.js>" "<真件.pdf>"   # 连真件与 PDF 一起
```

脚本内部就是 build → prerender → verify 两条锁路，任一非 `0 fail / 0 warn` 返回非零。手写命令等价于：

```bash
OUT="${LOCALAPPDATA:-$HOME/AppData/Local}/hermes/cache/scratch/par-regress"; mkdir -p "$OUT"
node scripts/build-from-data.js templates/example-data.js "$OUT/ex.html"
node scripts/prerender.js "$OUT/ex.html"
python scripts/verify.py "$OUT/ex.html" templates/example-data.js --sample   # 期望 0 fail 0 warn

node scripts/build-from-data.js templates/example-data-zh.js "$OUT/zh.html"
node scripts/prerender.js "$OUT/zh.html"
python scripts/verify.py "$OUT/zh.html" templates/example-data-zh.js --sample # 期望 0 fail 0 warn

node scripts/build-mini.js templates/example-mini.js "$OUT/mini1.html"
node scripts/prerender-mini.js "$OUT/mini1.html"
python scripts/verify-mini.py "$OUT/mini1.html" templates/example-mini.js --sample

node scripts/build-mini.js templates/example-mini-plain.js "$OUT/mini2.html"
node scripts/prerender-mini.js "$OUT/mini2.html"
python scripts/verify-mini.py "$OUT/mini2.html" templates/example-mini-plain.js --sample
```

`--sample` 只豁免「段数不在预算」这一条 WARN——回归样张 7 段/4 段本来就不在交付预算内；其它断言照常跑。不带 `--sample` 就该看到 1 warn，看到 0 warn 说明预算断言被改坏了。
改门禁后额外跑一个坏样本（删一条 `@page`、断一个锚点、把页头改成「6 段」），确认失败信息指向预期那一条——只看到全绿等于没验证门禁。

注意给 node/python 的路径用 `C:/…` 形式（MSYS 路径不会被这两个原生程序翻译）。
