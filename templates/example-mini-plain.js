// mini 回归样张 2：纯文字长文（无图、无表格），验证默认块类型与行内标记
// 跑法：node scripts/build-mini.js templates/example-mini-plain.js out2.html

const META = {
  title: '一个概念的三种讲法',
  sub: '同一件事，写成定义、写成对比、写成步骤，读者记住的比例不一样。',
  kicker: 'NOTE',
  meta: '回归样张 · 无插图版'
};

const DATA = [
{id:'s-def', title:'先给定义', blocks:[
  {md:'把渲染从推理里拆开，本质是把**确定性工作**从概率模型手里拿走。样式表不需要"想"，它只需要被正确套用。'},
  {type:'p', md:'这件事的判断标准只有一条：出错时，错误会不会**收敛到模板**。会收敛，拆分就成立；错误分散在每一次输出里，拆分只是换了个地方出错。'},
  {type:'callout', tone:'info', h:'一句话', md:'越"机械"的部分越该交给程序，越"需要判断"的部分越该留给模型。'}
]},

{id:'s-cmp', title:'再给对比', blocks:[
  {type:'cards', cols:2, items:[
    {h:'交给模型', md:'内容取舍、论证结构、措辞、该不该加一句限定。'},
    {h:'交给程序', md:'配色、栅格、字重、打印分页、对比度校验、链接完整性。'}
  ]},
  {type:'p', md:'这条线画错的两种典型：'},
  {type:'p', md:'1. 让模型写 CSS —— 每页样式略不同，暗色档漏底。\n2. 让程序写论证 —— 产出正确但空洞的模板文。'},
  {type:'p', md:'行内标记可以保留，但只用语义化的五色：\n- <mark class="y">论点</mark>：作者要你记住的那句\n- <mark class="b">证据</mark>：可核查的数字或实验\n- <mark class="r">概念</mark>：术语首次出现\n- <mark class="g">让步</mark>：先承认的对方合理性\n- <mark class="p">方法</mark>：怎么做的'},
  {type:'p', md:'颜色一旦只承担语义，暗色档就只是换一套变量，不会出现"某块没跟上"的问题。'}
]}
];
