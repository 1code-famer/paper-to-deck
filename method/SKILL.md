---
name: paper-method
description: 方法与实验章节写作：从论文中抽取方法流程、超参数、数据集、指标与结果数值（每条都带页码 + 块锚点），组装成"方法 / 实验设置 / 结果 / 可复现性检查"四部分草稿，并逐条校验"数值是否逐字来自原文、超参数是否可读、结果三元组是否成立、缺什么可复现性信息"。当用户要求"写/改方法与实验章节""把这套方法整理成可复现的步骤与设置""核对实验表格里的数值"时使用。
version: 1.0.0
license: MIT
---

# paper-method

方法与实验章节最容易被写坏的地方是：**步骤漏了关键条件、超参数抄错、结果数值漂移、可复现性信息缺失却不说明**。这个 Skill 把每一项都钉到原文，并把"论文没写"的部分显式列出来。

## 何时用

- "把这套方法写成可复现的方法章节"
- "整理实验设置：数据、指标、超参数"
- "核对结果数值和论文是否一致"
- "这篇论文缺哪些可复现性信息"

**不适用**：替作者补未报告的实验；从图表图片里读数值（只处理正文文字）。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | 需含方法/实验章节正文 |
| `rewrites.json`（可选） | 改写稿：`{anchor, text}`，锚点必须在原文存在 |

| 输出 | 内容 |
|---|---|
| `method_facts.json` | 步骤、超参数（名/值/原文/锚点）、数据集、指标、结果三元组、可复现性清单 |
| `sections.md` | 四部分草稿：`## 1 方法` / `## 2 实验设置` / `## 3 结果` / `## 4 可复现性检查` |
| `claims_map.json` | 逐条溯源（extractive / rewrite） |
| `verify_report.json` | 八项校验 |

## 抽取规则（都要能回原文）

| 类别 | 判据 | 备注 |
|---|---|---|
| 步骤 | 含 `we use/train/apply…`、`our approach`、`采用/训练/设置` 的句子 | 长句 >320 字符不当作步骤 |
| 超参数 | 名称表（batch size、learning rate、epochs、dropout、warmup、optimizer、layers、heads、hidden size、beam size、GPUs）+ 邻近数值 | **数值必须出现在该句里**，否则记为"原文未给出可解析数值" |
| 数据集 | 词表匹配（WMT/GLUE/SQuAD/MNLI/ImageNet/CoNLL…） | 只认论文里**真的写了**的名字 |
| 指标 | 词表匹配（BLEU/F1/accuracy/AUC/EM/perplexity/ROUGE…） | 无值时不编造 |
| 结果三元组 | (数据集, 指标, 数值) 同句共现 | 三者都要在引文中逐字出现 |
| 可复现性 | 学习率/批大小/轮数/优化器/warmup/随机种子/代码可得性 | 缺哪项就标`缺失`，不补 |

## 写作模式（默认交付形态）

```bash
python scripts/method_extract.py  --model paper_model.json --out method_facts.json
# 作者按 method_facts 的锚点写方法段，存成 rewrites.json：{"style":"prose","rewrites":[{anchor,text}]}
python scripts/section_assemble.py --facts method_facts.json --rewrites rewrites.json \
    --out sections.md --map claims_map.json
python scripts/verify_method.py    --draft sections.md --map claims_map.json \
    --facts method_facts.json --model paper_model.json
```

成稿模式下正文只放改写句，抽到的原文句进 `evidence_appendix.md`。
**R9 检查**：方法段至少要有一段 ≥30 词的成段文字或 ≥2 句改写，否则判"仍是句子清单"。

## 校验（verify_method.py）

| 检查 | 内容 | 严重度 |
|---|---|---|
| R1 结构 | 四部分齐备，缺材料处写明"材料不足" | soft |
| R2 溯源 | 锚点存在；extractive 句必须是原块逐字子串 | **hard** |
| R3 超参数 | 每个超参数数值都在它自己的引文里 | soft |
| R4 结果 | 每个结果三元组的值与数据集都在引文里 | **hard** |
| R5 覆盖 | 数据集与指标都非空 | soft |
| R6 数字 | 草稿里的数字都能在原文找到 | soft |
| R7 缺口 | 可复现性清单必须给出"缺失"项（或明确说明全都有） | soft |
| R8 计数 | 带溯源条目数与 `claims_map` 一致 | soft |

## 异常与处置

| 情况 | 行为 |
|---|---|
| 论文没有实验章节（如讲义/习题） | 数据与指标为空，草稿写明"材料不足"，R5/R6 如实失败 |
| 超参数只给范围（`lr ∈ [1e-5, 5e-4]`） | 原样保留为字符串，不取中点 |
| 结果只在表格图片里 | 不读数；在可复现性清单里提示"结果需人工从表格补录" |
| 同一超参数多个值（ablation） | 每条独立记录，带各自锚点，不合并 |
| 改写句找不到锚点 | 拒绝该条，锚点必须存在 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/method_extract.py --model paper_model.json --out method_facts.json
{"steps": 45, "hyperparameters": 30, "datasets": 6, "metrics": 8, "results": 3, "gaps": 4}

$ python scripts/verify_method.py --draft sections.md --map claims_map.json \
    --facts method_facts.json --model paper_model.json
{"R1_structure":"pass","R2_provenance":"pass","R3_hyperparams":"pass","R4_results":"pass",
 "R5_coverage":"pass","R6_numbers":"pass","R7_gaps":"pass","R8_counts":"pass"}
```

示意输出（示例）：`学习率：0.0001（p.6 p06-b008）`；`可复现性检查：随机种子 —— **缺失** —— 结果不可逐位复现`。

## 文件

```
SKILL.md                     本文件
scripts/paper_model.py       PDF → 结构模型（块角色 + 锚点）
scripts/method_extract.py    步骤/超参数/数据集/指标/结果/缺口抽取
scripts/section_assemble.py  四部分草稿 + 逐条溯源
scripts/verify_method.py     八项校验
references/repro-checklist.md 可复现性清单的判据与常见缺失
examples/method_facts_sample.json 抽取结果样例
```

## 限制

- 只读正文文字：表格图片里的数值不会被"猜"出来，宁可在清单里标缺失；
- 超参数名称是词表匹配，领域特有参数（如分子动力学的时间步长）需在 `HP_NAMES` 里扩展；
- 不判断方法本身是否合理，只保证"写下来的东西都能回到原文"。
