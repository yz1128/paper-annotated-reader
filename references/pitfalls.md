# 坑（当前仍会踩的）

## 数据与脚本

- **反引号开头、单引号结尾的模板字符串**会让整个脚本不执行；症状是"只有骨架没有正文"。`node --check` 定位，别肉眼扫几千行（`verify.py` 已对内联脚本跑这一步）。
- **`file://` 打开正文为空，先怀疑脚本没执行**（`typeof DATA`、`window.__RAN` 一分钟定位），确认后走静态预渲染，不要换浏览器反复重试。
- **元信息段数靠手写必然错**：`prerender.js` 用渲染后的块数回填，所以「元信息 == DOM 计数」是**同源自证**，段数错了也照过。要判交付事故，只能拿 `_data.js` 的 `blocks` 总数跟 html 比——`verify.py` 就是这么做的。
- **`<title>` 是模板里硬编码的**（`MINI · 单页讲义` / `PAPER · 双栏批注`），模板占位体系管不到 `<head>`：不显式替换，浏览器标签页和「另存为」默认名就照抄模板名，正文标题写得再对也不显示。`build-mini.js` 与 `build-from-data.js` 现在各自把 `<title>` 换成 `META.title` / `META.__PAPER_TITLE_CN__`，`verify.py` 与 `verify-mini.py` 把「title 仍等于模板默认值或为空」判 FAIL。改标题只改数据文件，别去动模板那行。
- **数据文件里不能出现 `</script`**；`build-from-data.js` 会直接拒绝。
- **`META` 的 key 就是正文占位符本身**（`'__PAPER_TITLE_CN__'`）。漏一个 key 就残留一个字面占位给读者看；`build` 与 `verify.py` 都会拦。
- **中文单语模式不要往 `en` 里塞中文**：用 `blocks[].src`。渲染、校验、导出都按 `MODE` 分支。
- **手写 data.js 先用 `node --check <data.js>` 过一遍**：最常见的错是往带 `stop:` 的块里插 `calc:`/`alt:` 时漏了逗号，报 `Unexpected identifier 'stop'`。`build` 也会报，但行号指向块中间，`node --check` 更直接。
- **重建已有交付件前先 `rm -f <out.html>`**：`build` 失败时不写文件，`prerender` 会对桌上那份旧件报 `SKIP 已经是预渲染过的文件`——看着像成功，其实交付件还是上一版。
- **别把 `build`/`prerender` 串进 `| head` 或 `&&` 链里**：`node … | head -1` 会 SIGPIPE 掉 node，生成没跑完；紧接着的 `verify.py` 对着旧件报一片 fail，看起来像模板崩了，其实是文件没更新。生成三步各自独立跑、看退出码，再跑门禁；怀疑时先看输出文件字节数/时间戳有没有变。

## 渲染与样式

- **`.note` 里加新行只改模板**：`prerender.js` 在 DOM 桩里执行模板自带的渲染脚本，预览与交付是同一份代码，不会再出现「预览有、交付没有」。
- **中文长段落撑破双栏**：两侧 grid 列都要 `minmax(0, …)` + `min-width:0`，否则右栏被挤没。
- **sticky 头部高度会变**（图例换行时）：锚点偏移用 CSS 变量 `--navH` 动态量，别写死。
- **`@media` 里藏着同名选择器的字号覆盖**（`max-width:680px` 的 `.zh-text{font-size:14.2px}`）：只改外面桌面值，手机完全看不出变化。
- **字号/字体验收用 `getComputedStyle` 回读**，不要只读 CSS。
- **Google Fonts 断网**：字体栈必须写全回落，否则离线打开是默认 serif 排版。

## 截图与导出

- **截图验收前先断言 `scrollY === 0`**：切到 390px 模拟后浏览器会恢复上次滚动位置，截出来像被导航遮住，其实是滚过了。
- **CDP 截图不设窗口宽度会触发响应式断点**：headless 默认 innerWidth≈756px，`@media (max-width:1080px)` 把 `.pair` 打成单栏，导出的"长图"是单栏版而且看起来像样式坏了。传 `--window-size=1560,1200`，截图前 `Runtime.evaluate` 回读 `innerWidth` 断言。
- **浏览器会话的默认视口只有 ~764px**：直接量 `scrollWidth <= innerWidth` 会在窄布局下通过，桌面版根本没验。桌面断言必须先 `Emulation.setDeviceMetricsOverride({width:1440,height:900,mobile:false})` **再** `location.reload()`——先 reload 后改 metrics 读到的是上一轮宽度的布局，回读的 `innerWidth` 与 `scrollWidth` 都还是旧的。
- **禁止 `taskkill /IM msedge.exe`**：会连带杀掉用户正在浏览的所有窗口。用独立 `--user-data-dir`（放 scratch）起实例，只 `terminate()` 自己那个 PID。
- **漏 `--no-pdf-header-footer`**：每页页脚会印 `file:///C:/...` 和打印时间，交付件不能带。
- **`page-break-inside:avoid` 把 23 段撑成 25 页**（每页下半空着）。这是不把英文/译文/批注撕开的取舍，默认保留；用户明确要压页数时才改 `break-inside:auto`，并说明会出现一段跨两页。

## 已经由模板保证，不要再手工做

历史交付件上这些是手工补丁，现在是模板/脚本自带，重做只会引入偏差：

| 项 | 现状 |
| --- | --- |
| `@page{size:A4;margin:12mm 13mm}` | 在模板 print 块；`verify.py` 断言 |
| `h3.sec{break-after:avoid}` | 基规则 + print 块都有；`verify.py` 断言 |
| 冷蓝导航与浅底总览 | `:root` 是 `--navy:#0f2137`；总览底色 = `--paper`、深字 + `rgba(15,33,55,.05)` 淡蓝卡片，靠左竖线分层 |
| 五色高亮语义 | `mark.y/r/b/g/p` 与顶部图例一一对应 |
| 打印时展开停读点答案 | print 块 `.stop-card details{display:block}` + beforeprint 脚本 |
| 章节条锚点顺序 | `prerender.js` 按 `DATA` 重排 |

## 改文档 / 引用既有内容

- **`str.replace` 不校验命中会静默 no-op**：旧句已被前轮改过时它原样返回，脚本照样打印「done」，人以为改了。每条替换后 `assert old in s`，事后 `grep` 目标句 + `git show --stat` 确认文件进了提交。
- **引用既有句式/行号前先 grep 确认它还在**：文档会漂，机制会删。「照抄 L47 那个句式」里的 L47 可能已是别的段落；「这一步会自动带上」必须先指出注入点，否则就是每次手打。行号与「自动」都是待验前提，不是事实。
- **`str.find(anchor)` 返回 -1 时切片会把内容插错位置**：想「插在某小节标题前」而实际文本不带那个前导字符（`| 字段口径：` 找不到，真身是 `字段口径：`）时，`s[:i]` 变成 `s[:-1]`，行被塞到文件末尾、表格当场断掉，而脚本一路打印成功。插入前 `assert i >= 0`；台账/表格按**最后一行数据行**（`| 2026-` 开头那行）定位，写完断言行数 +1、文件结尾仍是原小节。
- **从旧交付件反抽内容，先打印一段原始 chunk 确认标记名**：批注件的 `.note-row` 子元素是 `<div class="note-key">` / `<div class="note-val">`，按 `<span>` 写正则会**静默匹配 0 条**，产出「有段落、无批注」的空壳件而 build 与门禁都照过。抽完先 `assert len(notes) == 段数` 再往下写单页。

## 运行时偏好 ≠ 交付物

- **`localStorage` 里的偏好不随文件走**：插图缩放、配色选择都存在读者本机浏览器。`export-pdf.sh` / `html-to-longshot.py` 用独立 headless profile（或干脆没有 profile 参数），localStorage 必空 → 导出件一律默认值；转发给他人同样读不到。
- 因此交付话术不能说「打印保留你选的宽度」这类只在同 profile 手按 Ctrl+P 才成立的句子。正确说法：「宽度/配色只在你本机生效：你自己 Ctrl+P 会带上，随件附的 PDF / 长图 / 转发一律按 100% 默认宽度」。
- 想把偏好固化进文件，就必须把它写进 html（inline style 或生成参数），代价是「一个 html 多处分发」失效——这是产品取舍，交给用户定。

## 加交互与配色

- **顶层 `const top = …` 会让整个 `<script>` 解析失败**：`top/self/window/document/name/length/parent/frames/status` 都是 window 的不可配置属性，`const` 重名在浏览器里直接 SyntaxError，`node --check` 查不出（Node 没这些全局）。后果是进度条、回顶、配色切换**一起静默失效**——本 skill 就这么瘫了很久没人发现。名字换成 `btnTop`，`verify.py:check_globals` 静态拦。
- **插图内联后正则退化**：400KB 无花括号的 base64 会让 `([^{}]+)\{([^{}]*)\}` 这类模式跑到 O(n³)，`verify.py` 曾因此卡死 30 秒以上。校验前先把 `base64,<payload>` 换成占位符（`data:image/` 前缀保留，断言不受影响），CSS 规则扫描改用 `str.find` 线性遍历。
- **深色/护眼不是改 `--paper` 就完事**：中文译文块、批注卡、读前问卡、插图卡、五色高亮、chip、停读点竖线各自有底色，漏一个就是深底上压深字。加任何新组件都用 `var(--card)` 这类语义变量，别写死 hex。
- **内联 background 会绕过主题**：`.chip` 原本用 `style="background:${fnColor()}"` 写死浅色系，暗色档文字跟着 `--chip-ink` 变浅，得 1.19:1（几乎看不见）。五色语义色一律走 `var(--y/--r/--b/--g/--p)` + class 切换，`verify.py` 会拦内联背景色回潮。
- **小字标签的 4.5 也是 4.5**：11px@600 不算 WCAG 大字号（要 18.66px 粗体才降到 3.0），`--label`/`--label2` 压在纸色上只有 3.32–3.66，全篇 119 处不合格。`--label/--label2/--jump/--muted` 都要按各自底色校到 ≥4.5。
- **单值常量不能跨维度复用**：配色从一档变三档后，「8 对文字×底色」变成 32 对，各档 `--card` 合成值、语义色取值全不同。拿纸色档的浅底常量去算 dark 档浅字，会得出 1.79/1.32/1.15 这种自信的错数（真值 7.39/10.03/14.48）。写进校验规格的常量必须标清所属档位。
- **打印必须强制浅色**：`@media print` 里把三档变量一起收回白底黑字，否则读者开着暗色按 Ctrl+P 就是整页黑。

- **点 `+` 在 100% 下宽度不变是正常的**：100% 就是 `min(原图宽, 栏宽)`，30–100 的步进没有 110%。验缩放走 `−` 这条路径（1102 → 992(90%) → 882(80%) → 点百分比回 1102），断言写「缩小后变窄、点百分比回满」，别写「点 + 应该变宽」——后者会把正确实现判成坏的。
- **`elementFromPoint` 之前必须先把目标滚进视口**：长页里 `scrollIntoView` 常滚不到位（回读 `getBoundingClientRect().y` 得到 -2798），坐标落在视口外时 `elementFromPoint` 返回 `null`，脚本抛 `TypeError: Cannot read properties of null`，看着像断言崩了而不是断言失败。改用 `window.scrollTo(0, rect.top + window.scrollY - 200)`，重新取一次 `rect` 再算中心坐标。
- **一次 `js()` 里做完「滚动 + 点击 + 回读」不可靠**：滚动是异步生效的，同一拍里取的 `rect` 还是滚动前的。拆成两次调用，中间 `time.sleep(0.5)`。

## 取原文插图

- **别整页截图**：按图注定位区域裁切（`page.get_pixmap(clip=pymupdf.Rect(...), dpi=200~210)`），先渲一张用眼看确认没截断、没带正文。
- **期刊 PDF 的图有装饰边框**（本刊是粉色圆角框），不内缩裁掉会把这个颜色带进件里，跟主题色打架。裁完再看一眼。
- **PNG 太大**：同一张图 PNG 1100KB、JPEG q88 只 170KB。要发微信就用 JPEG，三张压到 ~400KB。
- **`img{width:100%}` 会把小图上采样糊掉**：用 `width:auto;max-width:100%;margin:0 auto`，原图比容器窄就按原尺寸居中。
- **print 覆盖主题规则必须带 `!important`**：`html[data-theme="dark"] .fig img` 是 (0,2,2)，print 里写 `.fig img{filter:none}` 只有 (0,1,1)，媒体查询又不加特异性 → 暗色档按 Ctrl+P 时 MRI 仍被压暗 14% 印在白纸上。同一根已发两案（`.fig-tools` 的 `display`、插图的 `filter`），`verify.py:check_print_overrides` 静态拦。
- **print 撤销用「宽泛 selector + `!important`」是正确写法**：主题规则带状态前缀（`html[data-theme="dark"] .fig img`），撤销只需 `.fig img{filter:none!important}`——`!important` 压特异性，不必复述前缀。判据若要求「selector 全等」会把合规件判死；正确判法是**剥掉状态前缀取末端目标**（`.fig img` / `.fig-tools`）再逐条对应，且不能退化成「print 块里存在任意一条 `prop:none!important`」（邻居 `#progress,.toTop,.chapters{display:none!important}` 会造成假通过）。
- **验收要同时构造两个条件**：`filter` 只在「暗色 + print」这条路径出问题，默认导出链是 light（`data-theme` 根本没进 DOM），所以「重导后看像素亮度」恒通过；屏幕态 `getComputedStyle` 恒读到 `brightness(.86)`（那正是要的效果）而恒失败。正确做法：CDP `Emulation.setEmulatedMedia({media:'print'})` + 设 `data-theme="dark"` 再回读，并做负例——删掉那条 print 规则后必须读回 `brightness(.86)`，否则证明测试没命中目标路径。
- **print 里的 `display:none` 会被 `html.js xxx{display:flex}` 压过**：媒体查询不加特异性，`.fig-tools{display:none}` 是 (0,1,0)，`html.js .fig-tools{display:flex}` 是 (0,2,1)，打印时工具条照常绘制——本 skill 的 26 页 PDF 里真的印出了 `− 100% +` 按钮字，靠 PDF 文本层 grep 才发现。print 块里隐藏带 `html.js` 前缀组件的规则一律加 `!important`。
- **缩放基准是 `min(原图宽, 栏宽)`，不是原图宽**：写成 `width = min(nat × 百分比, 栏宽)` 时，手机（栏宽 328、原图 1074）从 100% 按到 30% 宽度只在 328→322 之间动，读者以为按钮坏了。正确：先 `base = min(nat, 栏宽)`，再 `base × 百分比`；别再加 `Math.max(80, …)` 地板，否则读数与实宽不符。
- **按内容 bbox 再收一道白边**：整块页面区域裁下来的图四周仍有纸白，暗色档会变成一块发光的白卡片。检出非白像素包围盒再回裁一次（像素 × 72/dpi 换回 pt），留 4pt 边距。
- **图例常在图外**：KM 图的 `≤ median / > median` 多排在坐标轴标签**下方**，按「图注上一行截止」裁必丢。
- **「看着清晰」不等于「信息完整」**：裁完逐项核五项——① 轴标签与刻度 ② 图例及其色块与线条的对应 ③ 图内 P 值/统计标注 ④ CI 阴影带或误差条 ⑤ ROI 轮廓/箭头标注。五项全在才算过，只回一句「清晰可读」会漏掉图例这种判读关键件。
- **`loading="lazy"` 让静态检查读到 `naturalWidth=0`**：核图时改成 `loading='eager'` 再读 `naturalWidth`，别误判成图没进件。
- **数据里已有 `const FIGS`**：build 注入的必须叫 `FIGS_IN`，同名会 `Identifier 'FIGS' has already been declared`，prerender 整体失败。

## 改底色 / 改主题之后（对比度）

- **底色一动，压在它上面的每处文字都要重算 WCAG**，不能只看色值本身。同一个 `#6c7079` 压米纸 `#faf7f0` 是 **4.64**（达标），压卡片底 `rgba(15,33,55,.05)` 合成后的 `#eeece7` 只有 **4.20**（不达 4.5）——复用一个 `--muted` 变量就会把这种差异藏起来，改的时候以为改了一处。
- **`rgba` 底必须先按 alpha 合成到纸张色再算**：`rgba(15,33,55,.05)` over `#faf7f0` = `#eeece7`（**此值仅 light 档**；sepia 是 `#e3dccb`、dark 是 `#202428`）。
- **已知最脆项 `.sk-sub`**：`--muted` 压米纸 4.64，离 4.5 只差 0.14。纸色或底色再动一丝，它第一个塌。（light 档数值）
- 改完用浏览器 `getComputedStyle` 回读实际 fg/bg 再算，别只读 CSS——层叠与继承会让实际值不同于声明值。
- 打印层的白字问题**没有门禁**：`check_pdf` 只查页数/纸型/文本层，不读颜色，白字白纸在文本层照样抽得出。只能渲染页面图人眼看，或按本文件的「逐一转深」清单核。

## 删机制之后（读者可见层）

- **功能删了、文案没删，等于向读者承诺一个不存在的机制**。清扫顺序：结构/断言/文档 → **读者可见文案** → 注释。文案包括读前问卡片副标题、停读点标题、图例、章节条、示例数据里的演示句——`verify.py` 只断言结构，查不出这些句子。
- **残留一旦进了已交付产物，改模板不够**：必须重生成 html，再重导 PDF，并在**产物文本层**再 grep 一遍旧句（`pymupdf` 抽 PDF 文本 / 直接 grep html）。源码里 grep 全绿，用户手上那份可能还是旧版。

## 改门禁本身（`verify.py`）

- **前提用正面断言，不要用布尔开关决定「这项检不检」**。写成 `theme = '--navy:#0f2137' in html` 再 `if theme: …` 时，token 缺一个字符整段检查就被跳过，`bad` 恒空、门禁全绿——这正是它本该拦住的手误。正确形态：先 `fail('锚点缺失或写错')`，然后**无条件**执行扫描，开关变量删掉。
- **解析型检查解析失败必须出声**（`warn('无法解析 <选择器> 的 fg/bg')`），不许 `continue` 静默跳过。对固定结构（自家模板的 CSS、自家 `calc` 字段）来说，解析不了本身就是异常；静默跳过等于把「没检查」当成「通过」。作者的**自由文本**字段可以静默跳过（链式算式、比值、带单位），固定结构不行——这是两类字段的分界。
- **只校准能完整解析的形态**：`A op B = C` 算，`A op B / C ≈ D` 不算，多于一个运算符直接跳过。宁可漏算，不可误报，误报会逼人改掉正确的交付件。
- **文档不许承诺代码没有的形态**：「按主题方向双向扫描」写了但代码只有单向分支，下一个改门禁的人会照着去找不存在的 `else`。改门禁时文案与代码同一次提交改完。
- **改完门禁必须跑负例**：删一条 `@page`、断一个锚点、把主题 token 写错一个字符、塞一张外链图，逐条确认各自报的是预期那条失败。全绿只证明没崩，不证明能拦。

## 内容侧（不靠脚本，靠纪律）

- **两个源失真方向相反，别预设 HTML 更可信**：PDF 会吞段、合并图注、丢序号；ar5iv 会把行内数字（`$9.8\%$` 这类数学模式）转成图片，文本层直接丢数字，表格数字因为是纯文本反而保留。判据是「任一方缺失都不单独算原文缺失，两源皆无才判缺陷」——先按 SKILL §2 定底本，再拿另一源补证据。
- **把抽取断裂当作者失误写进批注**：PDF 里 "First… Third…" 先怀疑抽取，两边都缺才算原文缺陷。
- **拿派生数字当原文数字**：CI 宽度、差值、按阳性数估的半宽都要进 `calc`，`verify.py` 只对 `note` 里的数字做"原文可查"提示。
- **表格里的数字不在任何 `en` 段里**：`note` 引用表 2 的 HR/P 值会刷一片「数字在全文原文与 calc 里都找不到」。做法是把该表逐行抄进引用它的那段 `en`，前置 `[Table 2, verbatim]` 标记——这是原文，不是派生，别塞进 `calc`。
- **表格抄录只能进 `en`/`src`，进 `zh` 会直接 build 失败**（译文不许带高亮，也不该夹英文表行）。改完先看 `build` 的报错行，别靠肉眼找那几行抄错位置。
- **抄表时逐格区分「值」和「P」**：`HR 1.00 (1.00–1.01), P = .25` 里 0.25 是 P 不是系数；写成「age HR 1.00（0.25）」就是把 P 当效应量，读者回原文一核就废。

## mini 模板（单页）

- **`@media (max-width:860px)` 会连打印一起命中**。A4 在 CSS 里只有 595px 宽，响应式断点不加 `screen and` 就会让打印稿把三栏卡片塌成单栏，一张页面变成三张。写完响应式先导一次 PDF 看分页，别只在浏览器窗口里缩。
- **h2 的 `break-after:avoid` 拦不住「编号留在上页、标题跑到下页」**。标题内部分成 `.num` + 标题文字两段时，浏览器可以在两行之间断开。`break-inside:avoid` 也要加在 `h2` 上。
- **表格单元格不能走块级 `md()`**。`<td>` 里塞 `<p>` 会把行高和 margin 全带偏（还会被 `td p` 规则再压一次）。表格用内联变体 `mdi()`：不包 `<p>`，换行转 `<br>`。
- **`regress.sh` 在 git-bash 下 `pwd` 出的是 `/c/...`**，node/python 是原生程序，不认这种路径，四张样张会全部报「build 失败」。用 `pwd -W` 取 Windows 形态（`{ pwd -W 2>/dev/null || pwd; }` 兼容 PowerShell 环境）。
- **改 mini 模板后要连 PDF 一起重生成**：`@page`/`break-*`/字号都在 print 块里，只刷 html 看不出分页变化。
- **章节条溢出是门禁盲区**：`verify-mini.py` 只查目录项数与锚点，查不出「第 6–9 节被挤出视口点不到」。长标题的典型症状是 1440 截图里章节条右侧被硬切。验收回读 `nav.scrollWidth === nav.clientWidth`，并确认最后一个 `<a>` 的文本能读到；不相等就压短节标题，别去改模板加横向滚动。
- **相对路径靠数据文件所在目录解析**：`FIGS.file` 是相对 `<data.js>`，数据文件放 scratch、图放 `scratch/mini_figs/` 时写 `mini_figs/x.png`；把图散在别处再写绝对路径会让 build 读不到（报缺 file），而 `verify-mini.py` 的失败信息只说图没进件。
