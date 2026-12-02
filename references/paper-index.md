# 交付台账（paper-index）

每交付一件往表尾追加一行。这张表有两个用途，别按单一用途建：

1. **读者选篇**：`features` 四列说明这份件带没带齐机制（老件可能一样都没有）
2. **阈值校准**：`trigger_*` 三列给 `verify.py` 里的 `MARK_TARGET` / `ALT_MIN` / `BLOCK_BUDGET` 提供实测分布

| 日期 | 标题 | MODE | 类型 | 范围 | 底本 | 读前问 | 段落停读点 | 单语 | 节 | 段 | 停读点 | trigger_blocks | trigger_sections | alt_on_trigger | notes | 交付路径 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-11 | CheXNet（胸片肺炎检测） | bilingual | 会议论文 | 全文 | arXiv PDF | ✗ | ✗ | ✗ | 9 | 23 | 0 | N/A | N/A | N/A | **v1.2.4 前的老件**：alt=0、停读点=0、读前问与闭环表未落地。2026-11-11 按 restyle 修完 13 处冷色与总览底色（verify 0 fail）。只当**观感回归样张**，不参与阈值校准 | `C:/Users/Yanz/Desktop/chexnet-annotated.html` |
| 2026-11-11 | Tam 2021 · MRI 影像组学预测儿童 DIPG 预后（国际多中心） | bilingual | 期刊 | 全文 | 出版方 PDF（本地） | ✓ | ✓ | ✗ | 5 | 23 | 4 | 9 | 4 | 9 | 训练集 0.68 → 测试集 0.55 落差未讨论；0.59 的 CI 下限 0.51 却写 validated；表 1 生存范围与正文矛盾；23 段中 9 段命中触发集（显著性/指标漂移/选择性呈现/公平性） | `C:/Users/Yanz/Desktop/tam-2021-dipg-radiomics-annotated.html` |
| 2026-11-18 | Luo 2026 · 聚类 habitat 扩散 MRI 影像组学鉴别 GB vs SBM | bilingual | 期刊 | 全文（6 节 23 段） | Europe PMC 全文本 XML（`PMC13121666`） | ✓ | ✓ | ✗ | 6 | 23 | 3 | 9 | 5 | 9 | 方法段「aggregated across the entire cohort」与图 2 的 Training set 标注矛盾（method-3）；Habitat vs Radiomics 的核心比较缺 DeLong（result-5）；H2 占 67.32% 体素却称最优单区（result-2）；外部集全来自 B 中心、协议差 6 b-value vs 128-sample DSI（method-2） | `C:/Users/Yanz/Desktop/habitat-GB-SBM-annotated.html` |
| 2026-11-25 | Luo 2026 · GB vs SBM habitat 影像组学「七站走读」 | mini | 期刊（走读单页） | 7 站 + 一页纸 + 组会口径 | 同篇双语批注件（`habitat-GB-SBM-annotated.html`） | N/A | N/A | N/A | 9 | — | N/A | N/A | N/A | N/A | mini 模式，不走批注契约：7 图全内联（原文 Fig.1–6 + 自制示意 1 张）；数字全部回指原文 Table 1/2 与 Fig.4 图例（0.851 vs 0.814、0.912−0.851=0.061、「habitat vs radiomics 未进 DeLong 显著名单」）；verify-mini 0 fail / 0 warn | `C:/Users/Yanz/Desktop/habitat-GB-SBM-7stations.html` |

| 2026-11-25 | 自然辩证法（课程导图）· 复习提纲 | mini | 课程材料（XMind 导图） | 全图 4 条主线 → 11 节 40 块 | 桌面 PDF《自然辩证法.pdf》（单页 1607×6716 pt，文本层无图） | N/A | N/A | N/A | 11 | — | N/A | N/A | N/A | N/A | mini 模式重排导图：表格 3 张、卡片 43、callout 7；原图 (五)→(七) 断号在件内注明；`非科学≠伪科学`「引文方向」两处易错点单列 callout；verify-mini 0 fail / 0 warn，390px 无横向溢出，暗色档实截 | `C:/Users/Yanz/Desktop/自然辩证法-提纲.html` |

| 2026-11-25 | 自然辩证法 · 复习提纲（导图 + 打印提要合订） | mini | 课程材料（导图 + 7 页提要） | 全课 12 节 51 块 | 双底本：桌面《自然辩证法.pdf》导图 + 《资料打印.pdf》（无文字层，7 页逐页高分辨率视读转录） | N/A | N/A | N/A | 12 | — | N/A | N/A | N/A | N/A | 第二份底本无文本层，靠 dpi260 分块视读转写；提要「十大科学成就」实列 8 项、导图（五）后断（六），均在件内注明；表 1 由 3 列改 2 列以适配 390px；verify-mini 0 fail / 0 warn | `C:/Users/Yanz/Desktop/自然辩证法-提纲.html` |

| 2026-11-25 | 习思想 · 简答 13 题（详细 + 记忆要点） | mini | 课程材料（问答背诵卡） | 13 题 4 节 42 块 | 用户提供的浓缩版 + 详细版文本 | N/A | N/A | N/A | 4 | — | N/A | N/A | N/A | N/A | 按用户要求「详细在上、要点在下」排版：每题 = 题目行 + 详细段（加粗关键词）+ 记忆要点 callout；关键词速览表 13 行做临场扫读；verify-mini 0 fail / 0 warn；390px 零溢出、暗色档实截 | `C:/Users/Yanz/Desktop/习思想-简答13题.html` |

字段口径：

- **底本（source_of_record）**：`_data.js` 的 `en`/`src` 实际灌自哪个源（PDF / ar5iv / 出版方 HTML）。复跑「数字回指」WARN 时靠这列解释某篇为什么刷警告——默认取 PDF，因为 ar5iv 会吞行内数字
- **features**：✗ 表示该机制在件里根本不存在（版本没带），不是"没达标"。读后闭环表与回跳链接已按用户要求移除，不再作为 feature
- **trigger_blocks**：按 rubric 五类语义（指标漂移/边缘显著/金标准/公平性/选择性呈现）人工判定"本该写 `alt` 的结果段**数**"
- **trigger_sections**：这些段分布在几个节里；只有 1 个节时，「跨 2 节」记 **N/A**
- **alt_on_trigger**：命中触发段的段里**真正写了 `alt`** 的数量——分子用这个，不要拿全文 `alt` 总数当分子
- **notes**：只对争议/异常样本记 block id 与一句判定理由。逐块判定表不进台账，`_data.js` 里 id 就在，复查时现场重跑

校准纪律：

- 两个真实交付只给候选值，不能自动替换阈值；单语/双语、实证/综述差异没覆盖之前，`verify.py` 顶部四组常量（`MARK_TARGET` / `MARK_HARD` / `ALT_MIN` / `BLOCK_BUDGET`）保持不动
- 无触发段、单触发节一律记 **N/A**，不记 0%，否则会污染后续分布
