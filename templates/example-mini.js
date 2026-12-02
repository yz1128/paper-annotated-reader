// mini 回归样张 1：三种布局（cards / table / timeline）+ callout / code / figure
// 跑法：node scripts/build-mini.js templates/example-mini.js out.html

const META = {
  title: '把渲染从推理里拆出来',
  sub: '模型只写内容草稿，排版交给确定性程序——输出 token 降 73%，成品反而更大。',
  kicker: 'ANSWER-ME-WITH-HTML',
  hero_kicker: '实测 · 单页交付',
  meta: '同一道题各跑三组取中位数 · 2026-10',
  source: '样例数据，用于回归测试；数字取自公开实测记录。',
  stamp: 'paper-annotated-reader · mini 模式'
};

const DATA = [
{id:'s-what', title:'这套分工省在哪里', blocks:[
  {type:'p', md:'手写网页时，模型既要想内容，又要逐行写样式。**排版是确定性工作**，交给程序做以后，模型只需要产出内容。省下的不是"思考"，是反复生成重复 CSS 字符的那部分输出。'},
  {type:'cards', cols:3, items:[
    {h:'手写整页', tag:'基线', md:'模型直接输出完整 HTML，含约 20KB 样式表。'},
    {h:'MD + 渲染器', tag:'推荐', md:'模型只写 Markdown，渲染器套模板。输出降 **73%**。'},
    {h:'静态预渲染', tag:'本 skill', md:'渲染后再剥离脚本，JS 被禁也能看，导出 PDF 不走样。'}
  ]},
  {type:'p', md:'三者的分界不在"省不省 token"，而在**谁承担排版正确性**。把这件事从概率模型移到确定性程序，错误面从"整页样式"缩到"模板本身"。'}
]},

{id:'s-numbers', title:'实测数字', blocks:[
  {type:'p', md:'同一道题各跑三组取中位数。注意成品体积反而变大——省的是模型输出，不是文件大小。'},
  {type:'table', caption:'表 1 · 输出成本对照（三组中位数）', align:['','num','num','num'], head:['指标','手写 HTML','MD + 渲染','变化'], rows:[
    ['输出 token','8584','2302','**-73%**'],
    ['成品体积','—','24.6 KB','草稿仅 3.6 KB'],
    ['工具调用次数','3','6.3','+3.3 次']
  ]},
  {type:'callout', tone:'good', h:'关键读法', md:'省下来的部分正好等于样式表的体积。所以收益取决于**模板复用率**：一次性页面收益有限，同类页面出得越多越划算。'}
]},

{id:'s-pipe', title:'流水线怎么走', blocks:[
  {type:'timeline', items:[
    {when:'Step 1', h:'写数据文件', md:'只写 `META` 与 `DATA`，正文全部是 Markdown-lite。'},
    {when:'Step 2', h:'build 校验', md:'字段、列数、id、图注一次查完，失败不生成半成品。'},
    {when:'Step 3', h:'prerender 固化', md:'在 DOM 桩里跑模板渲染脚本，把 JS 结果写成静态节点后剥离脚本。'},
    {when:'Step 4', h:'verify 门禁', md:'结构 FAIL / 阈值 WARN / 人眼三层，**0 fail 才交付**。'}
  ]},
  {type:'p', md:'两步写作、两步校验，中间任何一步失败都不产出文件——这样"预览有、交付没有"的分叉在流程上被消掉了。'},
  {type:'code', code:'node scripts/build-mini.js data.js out.html\nnode scripts/prerender-mini.js out.html\npython scripts/verify-mini.py out.html data.js'}
]},

{id:'s-caveat', title:'代价与边界', blocks:[
  {type:'p', md:'省输出不等于零成本。三处开销需要认：'},
  {type:'p', md:'- 说明文件常驻上下文，吃输入 token\n- 每次多 3 次工具调用\n- 模板定死，独一份的视觉设计仍要手写'},
  {type:'callout', tone:'warn', h:'不适合的场景', md:'聊天里回一段话、只需两三个短段落的回答。套模板等于为省 200 个 token 多花三次调用。'},
  {type:'figure', key:'demo'},
  {type:'p', md:'判据很简单：**这次交付会不会被再次打开、打印或转发**。会，就值得生成单页；不会，直接回文字。'}
]}
];

const FIGS = {
  demo: {
    file: 'figs/demo.png',
    alt: '冷蓝渐变的斜纹示意图，用于回归测试插图内联与打印',
    cap: '图 1 · 回归用插图',
    note: '门禁查 alt/cap 非空、data URI 内联、打印时不被 filter 压暗'
  }
};
