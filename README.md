# paper-annotated-reader

把论文 / 课程材料做成**单文件 HTML 批注页**或**走读单页（mini）**的 agent skill。

不是摘要生成器。它把论文的论证链摊开：每段原文配中文译文，右侧逐段给出「段落功能 / 逻辑角色 / 技巧与漏洞 / 替代解释」，每节末尾放一个停读点，摘要之前放 4–5 个带着读的问题。

## 两种产出

| 模式 | 用途 | 入口 |
|---|---|---|
| 批注件 annotated | 全文逐段批注：触发集命中、读前问、闭环表、图注 | `templates/annotated-reader.html` + `scripts/build-from-data.js` |
| mini 走读单页 | 论文/导图/背诵卡压成单页，组会口径与手机阅读 | `templates/mini-page.html` + `scripts/build-mini.js` |

## 组成

- `SKILL.md` — 完整工作流、契约、验收标准
- `references/` — 批注 rubric、导出、主题改造、避坑清单、历史件索引
- `scripts/` — 构建、prerender、对比度审计、PDF/图切分、门禁校验
- `templates/` — 可直接改数据的 HTML 模板与示例数据

## 门禁

```bash
python scripts/verify.py <输出.html>        # 批注件
python scripts/verify-mini.py <输出.html>   # mini
node scripts/contrast-audit.js <输出.html>  # 文字/底色对比度
```

门禁全绿只证明没崩，不证明能拦；改完门禁必须跑负例。

## 许可

MIT
