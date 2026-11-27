---
name: paper-polish
description: 学术语言润色：逐句修改并留下可复核的改动台账，同时用确定性校验守住"没改坏"——数值、单位、引用编号、图表指向、限定强度、否定范围、术语一致性。输入原文（纯文本/Markdown/LaTeX 片段）与可选术语表、目标语域，输出润色后全文、逐句修改清单（原文/改文/类型/理由）、diff 与校验报告。当用户要求"润色这段论文/改语法但别改意思/统一下术语/检查限定词有没有被改强"时使用。
version: 1.0.0
license: MIT
---

# paper-polish

润色的风险不是改得不够漂亮，而是**改着改着把结论改强了**。这个 Skill 把"改"和"守住"分成两条独立通道：脚本负责可机械判定的修改与全部守恒校验，语义级改写由 Agent 逐条写进台账并给理由。

## 何时用

- "帮我润色这段摘要/方法/审稿回复，别改意思"
- "统一下术语，缩写首次出现要规范"
- "检查我的修改有没有把 may 改成 is、把相等等同因果"
- "这段中译英有直译腔，改成学术英语"

**不该触发**：纯内容问答、需要补实验数据、需要重构论证结构（那是重写，不是润色）。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 原文 | `.txt` / `.md` / LaTeX 片段；保留原有标记不被破坏 |
| 术语表（可选） | `[{"term","canonical","variants":[...]}]` |
| 目标语域（可选） | 期刊论文 / 学位论文 / 基金申请 / 审稿回复 |

| 输出 | 内容 |
|---|---|
| `findings.json` | 每条问题：句号、规则号、命中片段、严重度、理由 |
| `suggested_edits.json` | **可机械修复**的子集（只含上下文无关的规则） |
| `polished.txt` | 润色后全文（逐句替换，未改句子原样保留） |
| `edits.csv` | 改动台账：句号 / 类型 / 规则 / 原文 / 改文 / 理由 / 是否应用 |
| `diff.patch` | 统一 diff，一眼看出真正动了什么 |
| `verify_report.json` | 九项守恒校验 |

## 流程

```bash
# 1. 体检：找出问题，并给出安全的自修建议
python scripts/lint_text.py --input draft.txt --out findings.json \
    --edits suggested_edits.json [--glossary glossary.json]

# 2. 改写：把"安全自修"和"Agent 语义改写"合并成一份计划再应用
#    （Agent 逐条补 {"sentence","type","rule","before","after","reason"}）
python scripts/apply_edits.py --input draft.txt --edits edits.json --out polished.txt

# 3. 守门：确认没改坏
python scripts/verify_polish.py --draft draft.txt --polished polished.txt \
    --ledger edits.csv [--glossary glossary.json] --out verify_report.json
```

**最小编辑原则**：`before` 必须能在该句原文中匹配到，否则该条被拒并在台账里标 `applied=no`；不做整段重写。

## 两道通道

| 通道 | 谁做 | 范围 |
|---|---|---|
| 机械修复 | `lint_text.py` 自动生成 | 上下文无关、替换必然成立的规则：`in order to→to`、`due to the fact that→because`、`utilize→use`（按人称变形）、标点空格、删除空转句首 |
| 语义改写 | Agent | 中式套语、宣传化表述、绝对化断言、指代不明、长句切分、中译英重排——**每条必须给 reason** |

规则表在 `references/style-guide.md`（R01–R25 + G01 术语），改规则要同步改脚本与校验。

## 守恒校验（verify_polish.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| V1 数值 | 所有数字的多重集合完全一致 | **hard** |
| V2 引用 | `[12]`、`(Author, 2020)`、`\cite{}`、`\ref{}` 完全一致 | **hard** |
| V3 单位 | `%`、`°C`、`mmol/L` 等随数字一起保留 | soft |
| V4 图表指向 | `Fig. 3`、`Table 2`、`Eq. (1)` 的 (类型, 编号) 多重集合一致 | **hard** |
| V5 限定强度 | 每句 booster 不得增加、hedge 不得减少 | **hard** |
| V6 否定范围 | 每句否定词数量不变 | **hard** |
| V7 台账 | 任何被改的句子都必须有带理由的修改记录 | soft |
| V8 结构 | 句数不变、单句不得膨胀到 2 倍 | soft |
| V9 术语 | 术语表里出现的词必须统一为 canonical，变体不得残留 | soft |

V5 是这道题的核心：`proves / always / demonstrates` 属于 booster，`may / might / suggest / indicate` 属于 hedge。把 `may` 改成 `is`、或把 `suggests` 改成 `proves`，直接 hard fail。

## 异常与处置

| 情况 | 行为 |
|---|---|
| 纯净原文（无问题） | `findings: 0`，不做任何改动——不为了显示工作量而改写 |
| `before` 匹配不到 | 该条被拒，写进台账 `applied=no`，`--strict` 时退出码 1 |
| 术语表与本文无关 | 该术语在本稿中未出现时跳过，不算违规 |
| 公式/LaTeX 混排 | 引用与 `\ref{}` 纳入 V2 守恒；公式体本身不参与改写 |
| 长文分段 | 逐段跑同一流程，台账按段合并；重复运行结果稳定（确定性规则，不含随机性） |
| 需要改结论强度 | **不自动改**：这类修改必须由人确认，台账里标 `type: meaning` 并写明依据 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/lint_text.py --input draft.txt --out findings.json --edits suggested_edits.json
{"sentences": 6, "findings": 17, "auto_fixable": 10, "by_severity": {"error": 9, "warn": 11, "info": 6}}

$ python scripts/apply_edits.py --input draft.txt --edits edits.json --out polished.txt
{"sentences": 6, "edits_accepted": 5, "edits_rejected": 0,
 "by_type": {"chinglish": 1, "register": 1, "hedging": 1, "terminology": 1, "citation": 1}}

$ python scripts/verify_polish.py --draft draft.txt --polished polished.txt --ledger edits.csv --glossary glossary.json
{"V1_numbers":"pass","V2_citations":"pass","V3_units":"pass","V4_float_refs":"pass",
 "V5_hedging":"pass","V6_negation":"pass","V7_ledger":"pass","V8_structure":"pass","V9_glossary":"pass"}
```

示意输出（示例）：`This proves that bidirectional pre-training is always better` →
`This indicates that bidirectional pre-training improves performance`，台账记录 `type: hedging`、
理由"always better 是绝对化断言，数据只支持相对提升"，且 `Table 2 / Fig. 3` 指向不变。

## 文件

```
SKILL.md                    本文件
scripts/lint_text.py        分句 + 规则体检 + 安全自修建议
scripts/apply_edits.py      应用修改计划、生成台账与 diff
scripts/verify_polish.py    九项守恒校验
references/style-guide.md   规则表（R01–R25、G01）与语域/时态/限定强度指引
examples/fixture_draft.txt  测试夹具（故意含典型问题）
examples/example_edits.json Agent 级改写示例（带理由）
examples/glossary.json      术语表样例
```

## 限制

- 规则是模式匹配，抓不到语义层的中式表达（如逻辑重心错位），这部分靠 Agent；
- 长句切分默认不做（会改变句数），需要时由 Agent 在台账里显式记录 `split`；
- 中文润色只覆盖少量套语与标点，中文语域判断仍需人工。
