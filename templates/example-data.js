// 回归样例：3 节 7 段，覆盖双语模式、段落级停读点、节末兜底停读点、alt、calc、读前问锚点。
// 用法：node scripts/build-from-data.js templates/example-data.js "/tmp/out.html"
//      node scripts/prerender.js "/tmp/out.html"
//      python scripts/verify.py "/tmp/out.html" templates/example-data.js
const MODE = 'bilingual';

const DATA = [
{id:'s-abs', title:'摘要', en:'Abstract', blocks:[
{id:'abs-1',
 en:`We <mark class="y">evaluate whether a chest radiograph model generalizes across hospitals</mark>, reporting <mark class="b">AUROC 0.931 internally and 0.815 externally</mark> on <mark class="b">three hospital systems</mark>.`,
 zh:`我们评估胸片模型能否跨院泛化：院内 AUROC 0.931，院外降至 0.815，跨三个医院系统。`,
 fn:'结论先行', role:'把两个互不相等的数字并置，先立起要解释的落差，后文再拆来源。',
 note:'摘要只给 AUROC 差值 0.116，没有给任何一端的置信区间，也没有给两组的样本量；读者无法判断落差是否超出抽样波动。',
 alt:'落差至少两种解释：模型依赖院区指纹（设备、体位、后处理），或三院标签口径不同。摘要把两者都留给正文，却在标题里写成泛化失败。',
 calc:'0.931 - 0.815 = 0.116'},
{id:'abs-2',
 en:`A <mark class="y">trivial baseline</mark> that ignores the image and ranks by <mark class="b">hospital-level disease prevalence</mark> reaches <mark class="b">AUROC 0.861</mark> on the external set.`,
 zh:`一个不看影像、只按医院患病率排序的平凡基线，在外部测试集上达到 AUROC 0.861。`,
 fn:'自设天花板', role:'给出零信息基线，使 0.815 这个成绩有了可比较的下限，反驳「掉到 0.815 仍接近院内」的读法。',
 note:'0.861 与 0.815 不是同一测试集，不能直接相减；但 0.861 出现在外部集上，说明外部成绩低于零信息基线所在的量级，这一点比差值本身更硬。',
 alt:'也可以读成外部集患病率极端（接近 0 或 1）导致 AUC 失真；若如此，0.815 与 0.861 应当同时被重新解读，而不是只重解读其中一个。'},
{id:'abs-3',
 en:`We <mark class="g">acknowledge that label definitions differ across sites</mark>, that <mark class="b">external sample size was limited</mark>, and we report no <mark class="r">per-site positive counts</mark>.`,
 zh:`我们承认各站点的标签定义不同，且外部样本量有限。`,
 fn:'让步与限定', role:'把两条最致命的解释提前收进摘要，削弱后文被攻击的空间，但没有量化。',
 note:'"limited" 未给数；外部集阳性例数决定 0.815 的置信区间宽度，这一段是全篇最需要数字却最缺数字的地方。',
 alt:'这段也可以读成作者在诚实标注边界；区别在于后文有没有补数——结果节补了 420，仍没补每站阳性数，所以限定停在「承认」这一层，没有变成「校正」。'}
]},

{id:'s-method', title:'方法', en:'Methods', blocks:[
{id:'method-1',
 en:`Two <mark class="p">DenseNet-121 backbones</mark> were trained on <mark class="b">42,000 frontal images</mark> with <mark class="p">weighted binary cross-entropy</mark>.`,
 zh:`两个 DenseNet-121 主干在 42,000 张正位胸片上训练，损失函数为加权二元交叉熵。`,
 fn:'形式化任务', role:'把「泛化」落实为可测量的训练配置，为后文的对照实验提供固定项。',
 note:'加权交叉熵的权重没写；在阳性率约 1% 的任务里，权重直接决定阈值位置，而后面所有 AUROC 之外的数字都依赖阈值。',
 alt:'若权重按院区患病率分别设定，则「同一模型」的说法需要收窄成「同一架构、不同损失配置」，跨院比较的公平性随之改变。'},
{id:'method-2',
 en:`Site C provided <mark class="b">420 held-out studies</mark> using a <mark class="p">fixed split</mark>; sites A and B used a <mark class="p">70/10/20 random split</mark>.`,
 zh:`C 站点提供 420 例固定划分的留出样本；A、B 站点使用 70/10/20 随机划分。`,
 fn:'制造口径差', role:'在一句话里同时交代两种划分方式，是后面指标不可直接相减的根源。',
 note:'420 例若阳性率约 9%，阳性仅约 38 例；按此计算 AUROC 的 95% CI 半宽大致在 0.05 量级，0.116 的落差有一半落在噪声内。',
 alt:'固定划分与随机划分的差别不止样本量：固定划分常来自时间或院区切分，随机划分可能泄漏同一患者的相邻检查，使内部成绩偏高。',
 calc:'0.931 - 0.815 = 0.116；420 x 0.09 = 37.8 例阳性；38 例阳性 → AUROC 95% CI 半宽 ≈ 0.05',
 stop:{q:'420 例、阳性约 38 例时，0.815 的 95% 置信区间半宽大约是多少？0.116 的落差还在区间之外吗？',
       a:'半宽约 0.05 量级；0.116 的落差仍超出两侧区间，但已经不足以支撑「泛化失败」这种强度的结论。写进综述时应写成「外部性能下降，幅度约为噪声的两倍」。'}}
]},

{id:'s-result', title:'结果', en:'Results', blocks:[
{id:'result-1',
 en:`External AUROC reached <mark class="b">0.815 [0.760, 0.868]</mark>, while the <mark class="r">prevalence-only baseline</mark> reached <mark class="b">0.861</mark>.`,
 zh:`外部 AUROC 为 0.815（95% CI 0.760–0.868），仅用患病率的基线为 0.861。`,
 fn:'证据落地', role:'这是全篇最有信息量的一句：外部成绩的区间下限 0.760 明显低于基线点估计，而区间上限 0.868 又跨过它。',
 note:'两组的 CI 都给了，但基线只有一个点估计、没有区间；拿一个带区间的数和一个不带区间的数比较高低，结论方向正确而强度不可量化。',
 alt:'若给基线也补上 CI（阳性 38 例时半宽同样约 0.05），两条区间大概率重叠，那么「低于零信息基线」这句话就需要改成「与零信息基线无法区分」。'},
{id:'result-2',
 en:`Performance <mark class="g">dropped moderately</mark> across sites, which we attribute to <mark class="y">differences in acquisition protocol</mark>; we <mark class="r">cannot disentangle</mark> protocol from label shift.`,
 zh:`跨站点性能中度下降，我们将其归因于采集协议的差异。`,
 fn:'因果归属', role:'把已观测的落差分配给一个未做实验区分的解释，是全篇论证最薄的一环。',
 note:'采集协议没有单独测量，也没有做任何操纵；同一句话还并置了标签口径差异（摘要已承认），两条原因在数据上无法分离。',
 alt:'至少三种解释并存：采集协议、标签口径、患病率分布。作者只排除了模型架构（同一主干），却把结论写成单一原因。',
 stop:{q:'要证明「落差来自采集协议」，最少还需要哪一组实验？现有数据排除了哪一种解释？',
       a:'需在同一院区、同一标签口径下，对同一批图像做协议扰动（重建、压缩、体位）并重测；现有数据只排除了架构差异，标签与患病率两条都还开着。'}}
]}
];

const PREQ = [
{q:'先猜：0.815 与零信息基线 0.861 差 0.046，这个差在 38 例阳性的样本里算显著吗？', anchor:'result-1'},
{q:'外部测试集 420 例，作者报告了样本量，却没报告什么？', anchor:'method-2'},
{q:'作者把跨院下降归因于采集协议，还有哪两种解释没被排除？', anchor:'result-2'}
];

const META = {
'__PAPER_TITLE_CN__':'示例：胸片模型跨院泛化',
'__COURSE__':'example · 3 节 7 段回归样例',
'__SOURCE_LINE__':'Journal · Year · doi:10.xxxx/example',
'__PAPER_TITLE_EN__':'Example Paper: Cross-Site Generalization of a Chest Radiograph Model',
'__AUTHORS__':'Author A, Author B, Author C',
'__DS1__':'内部高分被当作可部署证据。',
'__DS2__':'跨院后性能系统性下降。',
'__DS3__':'两组对照、零信息基线、420 例固定划分外部集。',
'__DS4__':'承认标签口径与样本量限制，未做协议分离实验。',
'__DS5__':'内部分数不构成泛化证据。',
'__ONE_LINER__':'不看影像的基线就有 0.861，而跨院模型只有 0.815。',
'__STRONG__':'用零信息基线把内部高分与真实识别能力分开。',
'__WEAK__':'标签口径与采集协议同时变化，无法分离。'
};
