---
name: paper-intro
description: 引言与相关工作写作：从一篇论文中抽出四段式骨架（研究背景 / 相关工作 / 研究空白 / 贡献），为每句保留页码 + 块锚点与引用解析结果，按声明的改写稿组装成可复核草稿，并逐条校验"背景是否空转、相关工作是否分组比较、空白是否由已引文献推出、贡献是否对得上、引用是否可解析"。当用户要求"写/改引言与相关工作""把这篇论文的 introduction 重写成可投稿版本""核对贡献和引用"时使用。
version: 1.0.0
license: MIT
---

# paper-intro

引言的失败通常不是句子不好，而是**四件事没做到**：背景空转、相关工作按时间罗列、空白没有出处、贡献夸大。这个 Skill 把四段做成骨架，把每句话钉到原文，并把"这句话凭什么写"变成可检查的记录。

## 何时用

- "帮我把这篇论文的引言与相关工作重写/整理成可投稿版本"
- "相关工作要按技术路线分组比较，不要逐篇罗列"
- "核对一下我写的贡献是不是每条都能在正文找到证据"

**不适用**：凭空写一篇没有原文支撑的综述；替作者补实验结论。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | 需含引言、相关工作与文献表 |
| `rewrites.json`（可选） | 作者/Agent 的改写：`{slot, anchor, text, source_anchor?, citations?, author_judgement?}` |

| 输出 | 内容 |
|---|---|
| `outline.json` | 四槽骨架：每条的原文、页码、块锚点、引用解析结果、相关工作分组与引用覆盖率 |
| `draft.md` | 四段式草稿（`## 1 研究背景` … `## 4 本文贡献`），相关工作按组拆分 |
| `claims_map.json` | 逐句溯源：`provenance`（extractive / rewrite / connective）、锚点、引用、是否为作者判断 |
| `verify_report.json` | 八项校验 |

## 三种句子来源（provenance）

| 类型 | 含义 | 要求 |
|---|---|---|
| `extractive` | 直接用论文原句 | 必须是所在块的**逐字子串**（S2 硬检查） |
| `rewrite` | 作者改写过 | 必须声明 `source_anchor`，指向被改写的原句所在块 |
| `connective` | 纯过渡句 | 必须带引用，或显式标 `author_judgement: true` |

没有第四种。任何一句话要么有原文，要么被明确标成作者判断——**这是"立得住"和"说得实"的最小保证**。

## 流程

```bash
python scripts/paper_model.py   --pdf paper.pdf --out paper_model.json
python scripts/cite_manage.py   --model paper_model.json --out refs.json
python scripts/outline_build.py --model paper_model.json --refs refs.json --out outline.json
python scripts/draft_assemble.py --outline outline.json [--rewrites rewrites.json] \
    --out draft.md --map claims_map.json
python scripts/verify_draft.py  --draft draft.md --map claims_map.json \
    --model paper_model.json --refs refs.json --out verify_report.json
```

## 写作模式（默认交付形态）

抽取只是脚手架，**交付物是改写后的成段文字**。流程多一步：

```bash
python scripts/outline_build.py  --model paper_model.json --refs refs.json --out outline.json
python scripts/rewrite_stub.py   --outline outline.json --out rewrites.json   # 只填 text
# ↑ 作者/Agent 逐条填写 text：source_anchor 与 citations 已预填，写完的每一句都自带出处
python scripts/draft_assemble.py --outline outline.json --rewrites rewrites.json \
    --out draft.md --map claims_map.json
python scripts/verify_draft.py   --draft draft.md --map claims_map.json \
    --model paper_model.json --refs refs.json
```

`rewrites.json` 里 `"style": "prose"` 时，正文只放**改写句**（成段排列），抽取到的原句转到
`evidence_appendix.md`（带页码与锚点）——正文是作者写的话，原文句留作证据，而不是混在正文里当骨架。

**S9 检查**：至少 3 句改写、每句 ≥8 词、四个槽位都要有改写句——只交抽取式骨架会被判不合格。

## 校验（verify_draft.py）

| 检查 | 内容 | 严重度 |
|---|---|---|
| S1 结构 | 四段齐备；缺材料时草稿里必须写明"材料不足" | soft |
| S2 溯源 | 锚点存在、页码合法；extractive 句必须逐字命中；connective 必须有引用或标作者判断 | **hard** |
| S3 引用 | 每个引用标签都能解析（编号或列表位置）；**存在但解析不到**才是硬错误 | **hard** |
| S4 数字 | 草稿里的数字都能在原文找到 | soft |
| S5 空白逻辑 | 研究空白槽引用 ≥2 篇不同工作 | soft |
| S6 贡献 | 每条贡献都有锚点 | soft |
| S7 空转 | 背景不能整段是"近年来受到广泛关注"式套话 | soft |
| S8 计数 | `claims_map` 与草稿条目数一致 | soft |

**引用解析约定**：`[n]` 先按文献表编号解析；文献表不带编号时按**列表位置**解析（记录为 `#n`），与 `paper-cite` 同一约定，可复核。

## 写作规则（references/writing-guide.md）

- **背景**：从领域约束/具体失败切入，不写"近年来受到广泛关注"；
- **相关工作**：按 `问题设定 / 方法路线 / 数据与评价` 三维分组，组内比较取舍，不按年份罗列；
- **空白**：必须由已引工作的共同限制或冲突结论推出（gap 句必须带引用）；
- **贡献**：一条贡献对应一处方法/实验/图表证据，不写"首次""显著优于"等无证据的绝对表述。

## 异常与处置

| 情况 | 行为 |
|---|---|
| 原文没有相关工作章节 | 相关工作槽空，草稿写明材料不足，不编造 |
| 引用解析不到条目 | 记 `unresolved`，不替换成"类似工作"等模糊说法 |
| 一句话跨多个块 | 锚点取起始块，台账里注明 |
| 改写句找不到原文 | 拒绝该条，`source_anchor` 必须存在 |
| 全文无文献表 | 引用覆盖率返回 `null`，不假装有覆盖 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/outline_build.py --model paper_model.json --refs refs.json --out outline.json
{"counts": {"background": 6, "related": 4, "gap": 3, "contributions": 2},
 "groups": {"method_route": 2, "problem_setting": 1, "other": 1},
 "coverage": 0.114, "status": "ok"}

$ python scripts/verify_draft.py --draft draft.md --map claims_map.json --model paper_model.json --refs refs.json
{"S1_structure":"pass","S2_provenance":"pass","S3_citations":"pass","S4_numbers":"pass",
 "S5_gap_logic":"pass","S6_contributions":"pass","S7_not_boilerplate":"pass","S8_counts":"pass"}
```

## 文件

```
SKILL.md                    本文件
scripts/paper_model.py      PDF → 结构模型（块角色 + 锚点）
scripts/cite_manage.py      文献表与引用点解析（复用）
scripts/outline_build.py    四槽骨架 + 引用解析 + 相关工作分组
scripts/draft_assemble.py   骨架/改写 → 草稿 + 逐句溯源
scripts/verify_draft.py     八项校验
references/writing-guide.md 四段写法、分组维度、空白的推导规则
examples/outline_sample.json 骨架样例
examples/rewrites_sample.json 改写样例（带 source_anchor）
```

## 限制

- 骨架是**抽取式**的：它保证"有据可查"，但不保证文采；真正成稿需要作者在 `rewrites.json` 里逐句改写；
- 相关工作分组用的是关键词维度，交叉学科论文需人工调整分组；
- 不判断"论断与所引文献主题是否匹配"这类语义一致性，只保证引用标签可解析、句子可回溯。
