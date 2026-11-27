---
name: paper-notes
description: 把一篇论文 PDF 读成可复用、可核验的结构化笔记：按论文自身章节切分，填一张固定字段的论文卡片（研究问题/数据/方法条件/主要发现/局限），抽出带页码与块锚点的知识点，并输出机器可读的 notes.json、可读的 notes.md 和多篇可并排比较的 card.csv。当用户要求"读这篇论文并做笔记/整理成论文卡片/提炼知识点/给结论标出处"时使用。
version: 1.0.0
license: MIT
---

# paper-notes

一段压缩摘要解决不了"下次还要用"的问题。这个 Skill 输出的是**能对得上章节、留得住条件、找得回原文、用得上**的笔记。

## 何时用

- "读一下这篇论文，做一份结构化笔记"
- "把研究问题、数据、方法条件、主要发现、局限整理成卡片"
- "这几个结论分别出自哪一页"
- "同一方向的三篇论文，字段并排比较"

**不适用**：代替精读；生成论文没有的结论；对扫描件做 OCR（见"异常"）。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | 文本型 PDF。给定 `--pdf` 即可，无需预先转文本 |
| 输出目录 | 三个文件写在同一目录，便于随论文归档 |

| 输出 | 内容 |
|---|---|
| `paper_model.json` | 中间结构：块锚点、章节层级、图表题注、数值（可复用、可复核） |
| `notes.json` | 机器可读笔记：`card` / `sections` / `knowledge` / `uncertainty` / `stats` / `status` |
| `notes.md` | 人读笔记：论文卡片表 + 逐章节要点 + 知识点表，每条都带 `p.NN [pNN-bNNN]` |
| `card.csv` | 一行一篇论文的固定列卡片，多篇可直接并排比较 |
| `verify_report.json` | 七项自检结果 |

**锚点格式** `pNN-bNNN`：第 NN 页、按分栏阅读顺序编号的第 NNN 个文本块。同一个锚点在 `paper_model.json`、`notes.json`、`notes.md` 里一致，可据此回到原文。

## 流程（两步）

```bash
# 1. PDF → 结构模型（字符级间隙重建空格、分栏阅读顺序、章节、图表、数值）
python scripts/paper_model.py --pdf paper.pdf --out paper_model.json

# 2. 结构模型 → 笔记三件套
python scripts/notes_build.py --model paper_model.json --out notes.json

# 3. 自检（可独立复核，不依赖人工）
python scripts/verify_notes.py --notes notes.json --model paper_model.json \
    --out verify_report.json
```

## 字段字典

`notes.json.card` 的五个字段，来源章节与判定方式固定写在 `references/field-dictionary.md`：

| 字段 | 取自已识别章节 | 判定 |
|---|---|---|
| 研究问题 | abstract → intro | 命中 `we propose / we introduce / challenge / however` 等 |
| 方法条件 | method → 其它编号章节 | 命中 `batch size / learning rate / trained / we set` 等 |
| 主要发现 | result → conclusion | 命中 `outperform / improve / achieve / results show` 等 |
| 研究数据 | method → 其它 → result | 命中 `dataset / benchmark / samples / trained on` 等 |
| 局限与前提 | discussion → conclusion | 命中 `limitation / future work / however / remains` 等 |

**没有命中就写 `未报告` 并给出原因**，不拿"章节首句"凑数；同一句不会被两个字段重复使用。

## 知识点抽取

三类条目，全部带锚点：

1. `metric` —— 带单位的数值（数值 + 单位 + 上下文），去重后入表；
2. `figure` / `table` —— 图表编号与题注；
3. `term` —— 全大写开头的命名方法/组件，出现 ≥2 次才收录，按出现频次排序。

术语与缩写不做同义词归并（会引入判断），只保证同一 `(term, page)` 不重复。

## 自查（verify_notes.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| C1 覆盖 | 每个正文章节都出现在笔记里（有点，或明确写"无可用正文"） | soft |
| C2 锚点 | 锚点存在、页码在范围内、锚点与页码一致 | **hard** |
| C3 数值 | 笔记里的数字都能在原文逐字找到 | **hard** |
| C4 卡片 | 五字段齐备，且要么有锚点，要么是 `未报告` | soft |
| C5 去重 | 知识点 id 与 `(term, page)` 不重复 | soft |
| C6 一致性 | `stats` 与实际条目数一致、md/csv 非空 | soft |
| C7 可引用 | 被引用的句子不是图注/页脚/脚注/空格丢失块 | **hard** |

## 异常与处置

| 情况 | 行为 |
|---|---|
| PDF 字间空格丢失（`Here,theencoder…`） | 先用字符级 bbox 间隙重建空格；仍失败的块标 `role=collapsed`，只作锚点、**不引用** |
| 章节只有标题没有正文 | 该章节写 `status: empty` 并说明，不臆造要点 |
| 论文没有限制章节 | 卡片该字段 `未报告`，注明"没有命中关键词" |
| 加密 PDF / 无文本层扫描件 | 三个后端依次尝试后报错退出，提示需先 OCR，不产出空笔记 |
| 非中文/非英文论文 | 结构抽取照常（按字号与版式），字段关键词表需按语言扩充（见 field-dictionary 的扩展说明） |
| 超长论文 | `notes_build` 只取每章前 3 句代表句，`knowledge` 截断到 80 条，`stats` 如实记录 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
{"backend": "pymupdf", "pages": 16, "sections": 21, "figures": 6, "tables": 9, "numbers": 563}

$ python scripts/notes_build.py --model paper_model.json --out notes.json
{"sections_total": 19, "sections_with_notes": 19, "knowledge_items": 87, "status": "partial"}

$ python scripts/verify_notes.py --notes notes.json --model paper_model.json
{"C1_coverage":"pass","C2_anchors":"pass","C3_numbers":"pass","C4_card":"pass",
 "C5_dedupe":"pass","C6_coherence":"pass","C7_quotable":"pass"}
```

示意输出（示例，仅说明接口）：卡片「主要发现」= *Both BERTBASE and BERTLARGE outperform all systems on all tasks by a substantial margin* — `p.9 [p09-b021]`。

## 文件

```
SKILL.md                      本文件
scripts/paper_model.py        PDF → 结构模型（字符间隙重建空格、分栏顺序、章节、图表、数值）
scripts/notes_build.py        结构模型 → notes.json / notes.md / card.csv
scripts/verify_notes.py       七项自检
references/field-dictionary.md 字段定义、关键词表、扩展与边界
examples/example_notes.json   最小笔记示例（示例数据）
```

## 限制

- 章节切分依据标题字号与编号，纯图片式目录、无编号的长篇综述需要人工核对章节边界；
- 字段抽取是关键词打分，不是语义理解：命中不足时宁可 `未报告`；
- 知识点不做同义词归并，跨论文比较依赖 `card.csv` 而不是术语对齐。
