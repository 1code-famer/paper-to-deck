# 字段字典（field dictionary）

`notes.json.card` 的每个字段都有：**取哪一章** + **怎么判定** + **没有时怎么写**。
这张表是"笔记能不能对得上论文"的判据，改关键词等于改抽取行为，请与 `scripts/notes_build.py`
里的 `FIELD_SOURCES` / `FIELD_KEYWORDS` 保持一致。

## 1. 字段定义

| 字段 | 含义 | 章节优先级 | 关键词（任一命中记 2 分） | 打分附加 |
|---|---|---|---|---|
| `研究问题` | 论文要解决什么、为什么现在需要解决 | abstract → intro | we propose, we introduce, we present, this paper, aim, challenge, problem, however, prior work, limitation of | 含数字 +0.5；长度 ≤300 字 +0~1 |
| `方法条件` | 方法成立所依赖的实验条件与配置 | method → 其它编号章节 | batch size, learning rate, epoch, optimizer, hyperparameter, dropout, warmup, trained, training steps, parameters, we use, we set, architecture | 同上 |
| `主要发现` | 作者主张的主要结果 | result → conclusion | outperform, improve, achieve, results show, we find, state-of-the-art, better than, increase, reduc, gain, results, performance, accuracy, f1, surpass, exceed | 同上 |
| `研究数据` | 用了什么数据/语料/样本 | method → 其它 → result | dataset, corpus, benchmark, samples, examples, pairs, images, data, glue, squad, trained on, collected | 同上 |
| `局限与前提` | 作者承认的边界与前提 | discussion → conclusion | limitation, future work, however, remains, fail, degrade, bias, assume, only, cannot, not clear | 同上 |

## 2. 判定规则

1. **候选**：该章节里 `role == prose` 的块（图注、页脚、脚注、图标签、空格丢失块都不算），
   句子长度 ≥ 45 字符。
2. **打分**：命中的关键词数 ×2，含数字 +0.5，长度奖励 0~1。
3. **阈值**：`研究数据 / 方法条件 / 主要发现 / 局限与前提` 的最高分必须 ≥ 2（至少命中一个词），
   否则该字段写 `未报告`，并记录原因。`研究问题` 不设阈值（摘要首句就是问题陈述）。
4. **去重**：同一句不得同时用于两个字段。
5. **落盘**：命中时写 `value`（最多两句）、`anchors`（页码 + 块锚点）、`quote`（首句原文）、
   `from_sections`（来自哪几个章节）、`status: reported`；未命中写 `status: not_reported` + `note`。

## 3. 为什么宁可"未报告"

评审标准里有一条：**无法判断的内容不能被写成事实**。
拿"章节首句"凑字段看起来完整，实际上会给出与字段无关的论断（例如把
"In this section, we present results on 11 NLP tasks" 当成"研究数据"）。
所以本 Skill 的取舍是：**宁可缺一个字段，也不给一句错的话**。缺字段会在
`notes.json.uncertainty` 里逐条列出，便于人工补。

## 4. 扩展方式

- **换语言**：在 `FIELD_KEYWORDS` 里加对应语言的关键词（如中文的
  `本文提出 / 我们采用 / 数据集 / 结果表明 / 局限`），章节关键词表在
  `paper_model.py` 的 `HEADING_KEYWORDS`。
- **换学科**：`研究数据` 的关键词按领域补（如 `PDB / DFT / 序列 / 样本量`）。
- **加字段**：在 `CARD_FIELDS`、`FIELD_SOURCES`、`FIELD_KEYWORDS` 三处同步增加，
  `verify_notes.py` 的 `CARD_FIELDS` 也要加，否则 C4 会漏检。

## 5. 块角色（role）定义

| role | 判定 | 能否被引用 |
|---|---|---|
| `prose` | 正文段落 | ✅ |
| `caption` | 以 `Figure/Fig./Table/图/表 + 编号` 开头 | ❌（编号仍可作知识点） |
| `label` | 长度 < 45 且空格 ≤ 7（图内标签、短标题） | ❌ |
| `footer` | 位于页面底部 6% 以内 | ❌ |
| `footnote` | 以脚注编号开头，或含 URL | ❌ |
| `noise` | arXiv 页眉、版权声明、会议模板字样 | ❌ |
| `collapsed` | 字间空格丢失且重建失败 | ❌（仅作锚点） |

`role` 由 `paper_model.py` 逐块判定并写入 `paper_model.json.blocks[].role`，
`verify_notes.py` 的 C7 会抽查被引用的块是否都是 `prose`。
