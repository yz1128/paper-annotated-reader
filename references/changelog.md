# 改动台账（changelog）

一张表裁定「做没做」，不再靠群聊记忆或每轮 grep。新增条目只追加，不改旧行；判不做的必须写理由。

状态口径：**已完成**＝文件里有实现（带行号）；**待办**＝还没做；**不做**＝明确拒掉并给理由。

## v1.3.x（2026-11-11）

| # | 改动项 | 状态 | 落地位置 | 备注 |
| --- | --- | --- | --- | --- |
| 1 | 模板 print 块补 `@page{size:A4;margin:12mm 13mm}` 与 `break-after:avoid` | 已完成 | `templates/annotated-reader.html:137`；断言 `verify.py:80-96` | 断言按选择器匹配，写在 `@media print` 里也算 |
| 2 | 模板回写暖墨褐、总览去深色底 | 已完成 | `templates/annotated-reader.html:22`（`--chrome:#2a2419`） | 冷色扫描含五色白名单 |
| 3 | `verify.py` 结构门禁（对照 `_data.js`，非渲染后元信息） | 已完成 | `verify.py:69-311` | 三层边界：FAIL / WARN / 人眼 |
| 4 | `stop` 口径统一：`blocks[].stop` + `section.stop` 兜底 | 已完成 | 模板 `:287`；`SKILL.md:43` | 停读点贴在证据段之后 |
| 5 | 显式 `blocks[].id` 契约 | 已完成 | `build-from-data.js:61-100`；`verify.py:149` | 不用自动序号，插段不会错指 |
| 6 | `MODE='zh'` 中文单语模式（`blocks[].src`） | 已完成 | `build-from-data.js:31`；模板 `data-lang` 分支 | 留空的 `__PAPER_TITLE_EN__` 连元素剥掉 |
| 7 | `build` fail-fast 校验（占位/字段/id/锚点/mark 数） | 已完成 | `build-from-data.js:61-160` | 错误一次列全，不出半成品 |
| 8 | `prerender` 在 DOM 桩里执行模板渲染脚本 | 已完成 | `prerender.js:40-95` | 预览与交付同一份逻辑 |
| 9 | `alt` 触发式必填（五类语义） | 已完成 | `annotation-rubric.md` §二 alt | 只标 WARN，分母进台账 |
| 10 | `note` 合格判据改「可回指锚点」，弃黑名单正则 | 已完成 | `annotation-rubric.md` §二；`verify.py:237-268` | 黑名单降级为教学坏例 |
| 11 | 读前问 3–5 条 + `anchor` 可回指 | 已完成 | `SKILL.md:94-140`（§5 数据契约）；`verify.py:162-181` | anchor 指不到段落 build 就报错 |
| 12 | 文末读后闭环表（问 / 落点 / 我的自答空槽） | 已完成 | 模板 `:227`；`verify.py:178-181`；`SKILL.md:45` | 自答槽是真渲染出来的 |
| 13 | 闭环表锚点单向 → 答案段双回跳链接 | 已完成 | 模板 `:60-62,287`；`verify.py:172-175` | 「↑ 读前第 N 问」「✎ 写第 N 问的自答」 |
| 14 | 自答槽定性「临时、不持久化」 | 已完成 | `SKILL.md:47` | 不引入 localStorage |
| 15 | 台账 `features` 四列（读前问/停读点/闭环表/单语） | 已完成 | `paper-index.md` 表头 | ✗＝版本没带，不是没达标 |
| 16 | 台账校准三列 + N/A 语义 | 已完成 | `paper-index.md` 字段口径 | 分母是 `trigger_blocks`，不拿全文段数 |
| 17 | `META`/页头散文「N 节 / N 段」必须等于实际计数 | 已完成 | `verify.py:270-290` | 负例实测能抓 |
| 18 | 阈值收敛到单一真源（四组常量） | 已完成 | `verify.py:24-27` | WARN 只认 verify，build 不再告警 |
| 19 | WARN 层注记「粗筛线索、非触发判据」 | 已完成 | `SKILL.md:150` | 防被升成 FAIL 重演「显著」误杀 |
| 20 | `verify.py --pdf`（页数 / A4 / 中文可抽取 / file:// 页眉） | 已完成 | `verify.py:311-340` | 负例：去掉 `@page` 后 215.9×279.4 被抓 |
| 21 | 导出链纳入回归（PDF + 长图 + 切段） | 已完成 | `SKILL.md` 回归自检节 | 实跑 6 页 A4、1536×3632 → 2 段 |
| 22 | 文档拆分：export / restyle / pitfalls / paper-index | 已完成 | `references/*.md` | SKILL 299 → 218 行 |
| 23 | 阈值数值校准（MARK_TARGET / ALT_MIN） | 待办 | `verify.py:24-27` | 需要真实样本；两篇只给候选值 |
| 24 | `trigger_*` 实填 | 待办 | `paper-index.md` | 首篇真样本产出台账首行 |
| 25 | 首篇真样本（FairEval 2305.17926v2 候选） | 待用户定 | — | 若用户手头有正在啃的论文，优先替换 |
| 26 | 首样本（Tam 2021）`abs-2` 的 `calc` + `note` 同块修正 | 已完成 | `tam2021_data.js`（scratch，非仓库） | 原算式 `0.68 − 0.59 = 0.11` 算术不成立（实为 0.09）；且 0.68 与 0.59 分属训练·影像组学与测试·联合两个模型，note 改为「表面差 0.09／同模型真实迁移 0.68→0.55＝0.13」 |
| 27 | `calc` 算式验算进 WARN 层 | 已完成 | `verify.py:def eval_calc / check_calc_math` | 只解析 `A op B = C`/`≈ C`；比值、链式、带单位静默跳过；`≈` 给 1.5% 容差、`%` 结果自动换算；不进 FAIL（人工需对照 fn/role 定操作数并标注模型） |
| 28 | 读者层规则：注释声明须自带核对路径 | 已完成 | `annotation-rubric.md` §三 通则、§五 读前问 | 合并「派生数字写全 A vs B + 模型标注」与「跨段问题列全锚点」；单锚点 schema 下多锚点是已知待优化项 |
| 29 | 按用户指令移除读后闭环表与答案段回跳链接 | 已完成 | 模板（`.pair-links`/`.close-tbl` 全删）、`prerender.js`、`verify.py:check_preq` | 保留读前问卡片及其「跳到落点」链接；#12/#13/#14/#15 的对应实现已被本条取代，changelog 只追加不改旧行 |
| 30 | 清残留 + 立「先猜/先判断」设计准则 | 已完成 | 模板 `:272` i18n 文案、`example-data*.js:1`、`verify.py:141`、`SKILL.md:37-39` | `preq-sub` 原句「读完回来看自己答得对不对」承诺已删的自答机制，且已烧进交付 html+PDF，改后重生成两份；准则用正向句式（不提供答案记录与双向导航），双载体各自闭合、互不跳转。实测 tam 真件 4 问 × 4 停读点：逐字同题 1、同题异文 2、无对应 1（Q2 的 71 vs 58）——schema 不保证对应，故不能写成「答案对照靠停读点」 |
| 31 | 按用户指令恢复冷海军蓝主题（其余不变） | 已完成 | 模板 `:root`/`.skeleton`/`.flow-step`/`.sk-card` 等 24 处色值回退；`verify.py:check_colors` 改按主题方向扫描 | 只回退皮肤，结构/内容零改动；打印块补 `.flow-step .nm,.sk-card .big,.skeleton h3{color:#000}`（原版遗漏，深底白字在白纸上会消失）；chexnet 交付件同步回蓝 |
| 32 | 主题一致性收尾：SKILL 交付形态、打印漏项、门禁正面断言 | 已完成 | `SKILL.md:48-49`、模板 print 块、`verify.py:220-232`、`references/restyle.md` | ① SKILL 交付形态改蓝主题并写入「用户偏好蓝、暖色否掉」；② print 补 `.flow-step .no`/`.sk-card h4`/`.skeleton{color:#222}`（原灰值对比度 3.57/2.26，不达 4.5）；③ 门禁由 `cold_theme` 开关改为「锚点正面断言 + 无条件扫暖色」，B/C 笔误不再静默放行（实测 A=1/B=2/C=2/D=3/E=0） |
| 33 | 补做 #31/#32 未落地的文档半边 | 已完成 | `SKILL.md:48-49`、`references/restyle.md:16-24` | #32 汇报「SKILL:48 已改」但替换目标句与文件实文不匹配、静默 no-op（SKILL.md 未进 `65a517e`）；本条补做：L48 改冷蓝+偏好行，restyle 的「冷→暖换色手册」（旧脚本 `b>r+18`、双向扫描、暖色卡片底）整段改为现状（冷蓝专用门禁、正面断言、无条件扫暖色） |
| 34 | 按用户要求：论证总览底色改为与正文一致 | 已完成 | 模板 `:102-115`（`.skeleton`/`.flow-step`/`.sk-card` 及 8 处文字色）、`SKILL.md:48`、`references/restyle.md` | 深底块改为 `--paper` 浅底 + 深字，卡片换 `rgba(15,33,55,.05)`；导航与顶部 chrome 仍是冷蓝，语义五色不动；交付件重生成 |
| 35 | `.flow-step .ds` 对比度修复 + pitfalls 清残留 | 已完成 | 模板 `:109`、`references/pitfalls.md:39,42-48` | `.ds` 由 `var(--muted)`（on #eeece7 = 4.20）改 `#33404e`（8.96）；**不动 `--muted` 全局**（`.sk-sub` 压米纸 4.64 仍达标，动全局会拖它下水）；pitfalls 增加「改底色后重算对比度」一节，点名 `.sk-sub` 4.64 为最脆项、打印白字无门禁 |
| 36 | **已完成**（本轮由 #47 收口）：`check_theme_contrast` 覆盖 8 处总览文字 × 4 套底色 | 已完成 | `verify.py:check_theme_contrast` | 共 25 对文字×底色 × 4 档 = 100 项，`--card` 按本档 paper 做 alpha 合成（light `#eeece7`/sepia `#e3dccb`/dark `#202428`/print `#fff`），四档各 25 对全部 ≥4.5；任一侧取不到色值必须 warn 出声，不再靠 `in tokens` 静默跳过 |
| 37 | 支持原文插图（FIGS 契约 + 内联 + 门禁） | 已完成 | 模板 `.fig` 组件与 `figHtml`、`build-from-data.js:loadFigs`、`verify.py:check_figs`、`SKILL.md` 交付形态/契约/验收、`pitfalls.md` 取图节 | `FIGS{file,alt,cap,note}` + `blocks[].fig`；build 读文件转 base64 注入 `FIGS_IN`（避免与数据里的 `const FIGS` 重名），html 自包含；门禁查 figure/img 同数、纯 data URI、alt 非空、>6MB warn；首件 3 图 394KB → html 468KB、PDF 24 页 |
| 38 | 图注按来源分段 + fig3 补 log-rank | 已完成 | `tam2021_data.js` fig1/2/3 note、`references/annotation-rubric.md` §三 | 三条图注改成 `〔原文图注〕/〔按读图〕/〔批注〕` 三段：fig3 (B) 补 `log-rank`（与正文「联合 vs 临床」的 P=.04 区分），月份判断标〔按读图〕；fig2 的形态描写经核**在原文图注里有**（punctate foci / confluent / right anterior pons arrow），故归〔原文图注〕、不标读图——@reviewer 认为「原图注只写了 heterogeneous」是误读，已按原文纠正 |
| 39 | 三档配色（纸色/护眼/暗色）+ 字重基线 500 | 已完成 | 模板 `:root` 与两档主题块、`.themes` 按钮与切换脚本、`.zh-text` 等字重、`verify.py:check_themes` | 全部颜色改成语义变量（26 处硬编码 → var），新组件不许写死色；打印块强制浅色；`check_themes` 逐档算 `--ink`/`--muted` 对 `--paper` 对比度（WARN）；CJK 正文 400→500，最小字号 10.5→11px |
| 40 | 修 `const top` 撞 window.top 导致增强脚本全瘫 | 已完成 | 模板底部脚本 `btnTop`、`verify.py:check_globals` | 顶层 `const top` 让整个 script SyntaxError，进度条/回顶/配色切换一起静默失效（`node --check` 查不出）；改名并加静态门禁，保留名列表含 top/self/window/document/name/length/parent/frames/status |
| 41 | 小字标签字重补齐 + 门禁三处勘误 | 已完成 | 模板 9 处 `font-weight:500`、`verify.py:check_globals` 跨行、`changelog.md` #36 改写、`pitfalls.md` 常量标注、`annotation-rubric.md` §三、`SKILL.md` 与 `restyle.md` 字体降级说明 | 章节条/图例/`.sk-sub`/`.sk-card h4`/`.flow-step .ds`/`.preq-sub`/`.brand .sub`/`.pm-r`/`.authors` 全部 500（原先默认 400，暗色档 light-on-dark 更明显）；`check_globals` 改为拆顶层声明内的标识符，逗号链式跨行也能抓（4 用例验证）；#36 从「新建断言」改为「扩展 check_themes 到 8×4=32 对、各档 `--card` 自行合成、禁用纸色档常量」；pitfalls 常量标 light 专属并加「单值常量不跨维度复用」。字体外链导致的离线降级**不进门禁**（模板级恒真，会淹掉随件变化的 warn 并破坏 `--sample` 基线），只写进文档 |
| 42 | 插图可由读者调大小 + 重裁白边与图例 | 已完成 | 模板 `.fig-tools`/`--figw`/底部宽度脚本、`verify.py:check_figs`、三张图重裁 | 每张图右上角四档（两栏 53% / 大 75% / 满宽 / 原图），按图记忆存 `par-figw`；`html.js` 才显示工具条（无 JS 不出死按钮）；打印隐藏工具条、保留所选宽度；门禁查「≥3 档按钮 + data-fig + 不写死 width」；插图按内容 bbox 再裁一道白边，fig3 补回被裁掉的 `≤ median / > median` 图例 |
| 43 | 图宽本机偏好的边界写清（三处）+ 裁图五项清单 | 已完成 | `SKILL.md` 交付形态与验收清单、`references/export.md` 收件人口径、`references/pitfalls.md` | 插图宽度存 `localStorage`，headless 导出与转发读不到 → 交付说明统一为「只在你本机生效，导出 PDF/长图/转发一律原图档」；三处各司其职（形态节=规则、验收清单=交付消息必带、export.md=给收件人的原话）；pitfalls 增加「看着清晰≠信息完整」五项清单（轴标签/图例对应/图内 P 值/CI 阴影/ROI 轮廓）、「运行时偏好不进交付物」、「引用行号先核」 |
| 44 | 插图大小控制改为 `− 百分比 +` | 已完成 | 模板 `.fig-tools`/`.fig-pct`/缩放脚本、`verify.py:check_figs`、SKILL 交付形态与验收项、`pitfalls.md` | 四档文字按钮换成加减步进：30%–100%、步长 10、点百分比复位、到端点自动禁用；宽度 = `min(原图宽, 栏宽) × 百分比`（旧式 `min(原图 × 百分比, 栏宽)` 在手机上按到 30% 只差 6px，等于没反应）；resize 时重算 |
| 45 | 「100%」术语勘误 + print 工具条漏印修复 | 已完成 | 模板 `title`/print `.fig-tools{display:none!important}`/去 80px 地板、`verify.py` 文案、`SKILL.md` L48/L52/L190、`export.md`、`pitfalls.md` L48/49、`interaction.md` | 「原图档/原图大小」7 处统一为「100% 默认宽度（= `min(原图宽, 栏宽)`，适应栏宽的最大显示尺寸）」——桌面恰等于原图、窄屏不是，旧词在手机上指代错误；交付话术按触发方拆：你自己 Ctrl+P 会带上调过的比例，随件附的 PDF/长图/转发一律 100%；print 规则特异性 (0,1,0) 被 `html.js .fig-tools{display:flex}` (0,2,1) 压过，工具条 `− 100% +` 真的印进了 26 页 PDF（文本层 ×3），加 `!important` 后归 0；pitfalls 清掉「自答内容」残留（该机制已删） |
| 46 | 暗色档可读性修复 + 四套底色对比度门禁 | 已完成 | 模板 `--em-ink/--alt-ink` 令牌、`.chip.fn-*` 语义色、暗色 `--y..--p` 重定、`--label/--label2/--muted` 校准、暗色插图 `brightness(.86)`；`verify.py:check_theme_contrast` | 实测修复前暗色档 6 处不可读（chip 1.19、`.note-val.alt` 1.95、`.em` 2.17）；chip 内联背景改 class 后 0 处；顺带发现纸色/护眼 119 处小字标签 3.32–3.66 不合格（`.note-key` 91 处），一并校到 ≥4.54；新增 `check_theme_contrast`：四套底色各按自身字面 hex 算 14 对，<4.5 报 WARN（负例实测报 3.66/3.32） |
| 47 | #36 收口 + 图例色块换变量 + 打印撤销滤镜 | 已完成 | 模板图例 `mk-*` class、print `.fig img{filter:none!important}`、`verify.py` 内联 background FAIL / `check_theme_contrast` 重写 / `check_print_overrides`、`--muted` 再校 | 图例五块内联浅色改 `var(--y)…`（暗色档实测图例 `rgb(107,90,28)` 与正文 `.mk-y` 同色）；内联 background 的 FAIL 从只拦 chip 扩到全部 5 处；`muted on card` 实测 4.39/4.29 → 调 `--muted` 到 light `#666a73`、sepia `#5b5e52`，四档 × 25 对全绿；print 撤销 `filter` 用 `!important`（(0,1,1) 打不过 (0,2,2)），CDP「print media + dark」实测 none、删规则负例读回 `brightness(0.86)` |
| 48 | `check_print_overrides` 判据改正 | 已完成 | `verify.py:check_print_overrides` | 原版只查 `filter`（漏 `display` 形态，即 fig-tools 那次）、且是「print 块存在任意 `prop:none!important`」的存在性判定（邻居规则会假通过）。改为：属性 `display/filter`、剥状态前缀取末端目标（`.fig img`/`.fig-tools`）、**逐条对应**必须有覆盖该目标的 `prop:none!important`。六态实测：合规 pass；删 `!important`、删整条、filter 去 `!important`、两条都删、只有邻居规则在位 → 分别 1/1/1/2/1 fail（假通过陷阱未复现） |

## v1.5.0（2026-11-19）mini 单页模式

| # | 改动项 | 状态 | 落地位置 | 备注 |
| --- | --- | --- | --- | --- |
| 49 | 新增 mini 单页模板（独立 CSS，三种布局：cards / table / timeline） | 已完成 | `templates/mini-page.html`；`scripts/build-mini.js`、`prerender-mini.js`、`verify-mini.py`；`SKILL.md`「mini 模式」节 | 数据契约只有 `META` + `DATA`，正文一律 Markdown-lite，模型不碰 CSS；保留冷蓝主题、三档配色、A4 打印块、静态预渲染与门禁 |
| 50 | mini 门禁 + 两个样张进回归 | 已完成 | `templates/example-mini.js`、`example-mini-plain.js`、`scripts/regress.sh:run_mini` | 负例实测：内联 background / 断 TOC 锚点 / `--muted` 降到 1.04 三处分别报 2 FAIL + 1 WARN |
| 51 | 打印块修正：响应式断点加 `screen and`、h2 加 `break-inside:avoid`、字号 pt 化 | 已完成 | `templates/mini-page.html` print 块 | 修前 A4 稿把三栏卡片塌成一栏（3 页变 5 页）、页尾留孤立编号「03」；修后 3 页、控件文本层 0 次 |
| 52 | `regress.sh` 路径修正（git-bash 下 `pwd` → `pwd -W`） | 已完成 | `scripts/regress.sh:6` | 原写法在 git-bash 里四张样张全部「build 失败」（node 不认 `/c/...`）；这是既有缺陷，不只是 mini |
| 53 | `verify-mini.py --pdf` 分支 | 已完成 | `scripts/verify-mini.py` PDF 分支 | 查 A4 纸型 / 中文可抽取 / file:// 页眉 / 五类控件漏印 |
| 54 | mini 段补「思维导图类输入」+ 硬约束由三条扩到七条 | 已完成 | `SKILL.md`「When to Use」表、「mini 模式」节（硬约束 1–7、思维导图输入、表格与窄屏） | 新输入类：XMind 导出单页超长 PDF（`page_count==1`、高宽比≥3、`get_images()`=0 但 `get_drawings()` 几百条）走 mini；文本层是主题树的 DFS 序但不带层级，层级只能靠 dpi100 竖切 8 片读图定；新增约束：`cards.cols` 只能 2/3/4、渲染器无嵌套列表（四层靠 卡 `h` + 卡内 `**标签**：` 表达）、表格不留“同上”空首列、节标题控到 6 字（11 节在 1440 下末 1–2 条横滑属预期）、桌面整页截图一次拍完再 PIL 切片 |

## v1.5.x（2026-11-25）

| # | 改动项 | 状态 | 落地位置 | 备注 |
| --- | --- | --- | --- | --- |
| 1 | `<title>` 从模板硬编码改为 build 期注入 | 已完成 | `scripts/build-mini.js`（META.title）、`scripts/build-from-data.js`（`__PAPER_TITLE_CN__`） | 症状：标签页显示「MINI · 单页讲义」，与正文标题无关；模板占位体系不覆盖 `<head>` |
| 2 | 门禁新增 title 断言 | 已完成 | `scripts/verify-mini.py`、`scripts/verify.py`（`check_title`） | 「等于模板默认值」或空 → FAIL；用旧件反测过，报 1 fail |
| 3 | 既有交付件补 title | 已完成 | `habitat-GB-SBM-annotated.html`、`habitat-GB-SBM-7stations.html` | 原地改 `<title>`，正文不动 |
