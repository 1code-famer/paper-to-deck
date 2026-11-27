---
name: paper-kg
description: 从一篇（或多篇）论文构建带证据的文献知识图谱：抽取方法/数据集/指标/任务/作者等实体，做别名归一（全称-缩写、大小写、复数），只建立有原文证据支持的关系（uses / evaluated_on / outperforms / reports_metric / causes / part_of），为每个节点和每条边绑定页码 + 块锚点 + 逐字引用，导出 JSON/Turtle/GraphML，并支持增量加入新论文时保留既有编号。当用户要求"把论文建成知识图谱/抽实体关系/做文献图谱并查询"时使用。
version: 1.0.0
license: MIT
---

# paper-kg

把论文变成**能查、能回原文**的图：节点是论文里真实出现的科研对象，边只在有逐字证据时才存在。

## 何时用

- "把这篇论文的实体和关系抽出来做成图谱"
- "这些方法分别在哪些数据集上评估过，证据在哪"
- "新加一篇论文时，怎么并入已有图谱而不打乱编号"
- "哪些关系其实证据不足，不能当结论"

**不适用**：跨领域本体建模；把共现当成关系；无文本层扫描件（需先 OCR）。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | `--pdf`；一篇文章一次构建，可多次追加 |
| 已有图谱（可选） | `--graph existing.json`：保留既有节点/边编号，只做新增、合并与冲突记录 |

| 输出 | 内容 |
|---|---|
| `paper_model.json` | 中间结构：块锚点 `pNN-bNNN`、块角色、章节、数值 |
| `graph.json` | 节点 + 边 + 合并日志 + 冲突 + 统计 + 状态 |
| `graph.ttl` | Turtle 序列化（实体 + 关系 + 证据串） |
| `graph.graphml` | GraphML，可直接拖进 Gephi/yEd |
| `queries.json` / `queries.md` | 四个真实查询的结果、证据与"无法确定"清单 |
| `verify_report.json` | 八项自检 |

## 实体与关系（受控）

**节点类型**：`method`（方法/模型/组件）、`dataset`、`metric`、`task`、`author`、`result`（本文结论节点）。

**边类型**：`uses`、`evaluated_on`、`outperforms`、`reports_metric`、`causes`、`part_of`。
每条边都有 `conditions`、`evidence{page, anchor, quote}`、`evidence_strength`（`direct` / `indirect` / `metadata`）。

## 流程（两步 + 查询 + 自检）

```bash
python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
python scripts/kg_extract.py  --model paper_model.json --graph graph.json [--graph existing.json]
python scripts/kg_query.py    --graph graph.json --out queries.json
python scripts/verify_kg.py   --graph graph.json --model paper_model.json \
    --queries queries.json --out verify_report.json
```

增量更新：把 `--graph` 指向已有 `graph.json`，节点编号从 `N0001` 继续，既有编号不变
（示例：Attention 图 27 节点 → 并入 BERT 后 89 节点，`N0001`–`N0005` 保持原值）。

## 抽取规则（可复核）

1. **显著实体才建节点**：论文中反复出现的缩写（`BERT`）或多词专名（`OpenAI GPT`），
   或出现 ≥3 次的首字母大写词；一次性大写词（多为引文里的姓氏、句首词）不建。
2. **别名归一**：`BERT (Bidirectional Encoder Representations from Transformers)` 这类
   全称-缩写对自动关联；大小写、复数、标点差异归一到同一 `norm` 键；每次合并写进 `merge_log`
   并标明 `basis`，错误合并可审计。
3. **关系必须有动词证据**：复用断言层的关系判定（句中最早出现的动词），没有动词的共现不建边。
4. **主语/宾语必须是显著实体**：匹配不到就跳过该分句，而不是用整句话当实体名。
5. **数值指标**：`achieves` + 数值 + 指标单位 → `reports_metric`，`value` 与 `unit` 结构化保存；
   同一 (方法, 指标) 出现相差 >2% 的取值时写入 `conflicts`，**保留两条并标注来源，不做平均**。
6. **作者**：只认 `Firstname Lastname` 形态，且必须能在正文中找到该姓名才建节点。

## 查询（至少四个）

| 查询 | 说明 |
|---|---|
| Q1 评估覆盖 | 某方法在哪些数据集/任务上评估过，逐条给证据 |
| Q2 指标取值 | 指标上报了哪些值、来源在哪、是否有冲突 |
| Q3 比较关系 | 该方法优于哪些对象 |
| Q4 证据强度 | 哪些边是间接证据、哪些节点悬空——**这些不能当结论** |

## 自查（verify_kg.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| K1 节点锚点 | 每个表面形式都带存在的锚点与一致页码 | soft |
| K2 表面形式 | 表面形式必须在该块文本中逐字出现 | **hard** |
| K3 拓扑 | 端点存在、无自环、类型与关系都在词表内 | soft |
| K4 边证据 | 边的引用是该块文本的逐字子串 | **hard** |
| K5 身份 | 编号唯一且连续；归一化键不重复 | **hard** |
| K6 导出 | TTL/GraphML 含全部节点与边 | soft |
| K7 查询 | ≥3 个查询、引用的边/节点存在、至少一个有答案 | soft |
| K8 合并 | 合并日志都指向存在的节点 | soft |

## 异常与处置

| 情况 | 行为 |
|---|---|
| 论文字间空格丢失 | 字符 bbox 间隙重建；仍失败的块不作实体/关系来源 |
| 名称相同但指代不同 | 归一键包含规范化表面形式，类型不同不合并；合并记录保留依据 |
| 关系证据冲突 | 写入 `conflicts`，两条都留，标注"不做平均" |
| 抽不到关系（如讲义/习题） | `status: no_edges`，只保留可追溯节点，不硬造边 |
| 姓名/机构混在一起 | 只认 `Firstname Lastname`，机构名不建作者节点 |
| 加密 / 无文本层 PDF | 后端依次尝试后报错退出，不产出空图 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/kg_extract.py --model paper_model.json --graph graph.json
{"nodes": 65, "edges": 21, "merges": 54, "conflicts": 0, "status": "ok"}

$ python scripts/kg_query.py --graph graph.json --out queries.json
{"Q1": {"count": 9, "status": "ok"}, "Q2": {"count": 1, "status": "ok"},
 "Q3": {"count": 3, "status": "ok"}, "Q4": {"count": 22, "status": "ok"}}

$ python scripts/verify_kg.py --graph graph.json --model paper_model.json --queries queries.json
{"K1":"pass","K2":"pass","K3":"pass","K4":"pass","K5":"pass","K6":"pass","K7":"pass","K8":"pass"}
```

## 文件

```
SKILL.md                 本文件
scripts/paper_model.py   PDF → 结构模型（分栏顺序、块角色、锚点、数值）
scripts/assertion_split.py 共用的分句/关系判定层
scripts/kg_extract.py    实体 + 关系 + 合并 + 导出
scripts/kg_query.py      四个真实查询
scripts/verify_kg.py     八项自检
references/kg-schema.md  实体类型、关系类型、归一键、拒绝规则
examples/sample_graph.json 小图谱样例（示例）
```

## 限制

- 实体识别基于"显著专名"，不做共指消解与嵌套实体（`BERT` 与 `BERTLARGE` 不会自动合并，除非文中给出全称）；
- 关系是关键词映射，不解析句法，复杂从句可能落成 `reports` 或漏抽；
- 只处理单篇内证据，跨论文同一实体的对齐依赖 `norm` 键，同名不同义需人工在 `conflicts` 里裁决。
