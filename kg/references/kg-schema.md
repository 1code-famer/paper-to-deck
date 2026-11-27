# 图谱 schema 与抽取规则

改这里的定义等于改图谱语义；改完请同步 `scripts/kg_extract.py` 的 `ENTITY_TYPES` / `EDGE_TYPES`
与 `scripts/verify_kg.py` 的 `TYPES` / `RELATIONS`，否则 K3 会把新类型判为越界。

## 1. 节点类型

| type | 含义 | 来源 | 例子 |
|---|---|---|---|
| `method` | 方法、模型、组件、算法 | 论文中反复出现的缩写或多词专名 | `BERT`、`Transformer`、`WordPiece` |
| `dataset` | 数据集、语料、基准 | 数据集词表匹配（GLUE/SQuAD/MNLI/WMT/ImageNet…） | `GLUE`、`SQuAD` |
| `metric` | 指标及其取值 | `achieves` + 数值 + 指标单位 | `accuracy on GLUE`（值 `80.5 %`） |
| `task` | 任务 | `on the X task` 句式 | `machine translation` |
| `author` | 研究者 | 作者行 + 正文逐字出现 | `Ashish Vaswani` |
| `result` | 本文结论节点（论文本身的锚点） | 标题块 | 论文标题 |

**每个节点必须带**：`id`、`label`、`type`、`surface_forms[]`（至少一条，含 `form`/`page`/`anchor`）、
`merge_basis`（这个节点是怎么来的）。合成节点（如指标）额外带 `synthesized: true` 与 `slot`。

## 2. 关系类型

| relation | 方向 | 含义 | 证据强度 |
|---|---|---|---|
| `uses` | method → method | 使用方法/组件 | direct |
| `evaluated_on` | method → dataset/task | 在该数据/任务上评估 | direct（数据集词表命中）/ indirect（仅任务句式） |
| `outperforms` | method → method/result | 优于某对象 | direct |
| `reports_metric` | method → metric | 报告了某指标取值 | direct（附 `value{number,unit}`） |
| `causes` | method → result | 因果关系 | indirect（推断） |
| `part_of` | author → result | 作者属于该论文 | metadata |

**方向约定**：`source` 是主语，`target` 是宾语，与原文"谁对谁做什么"一致；
`conditions` 记录限定条件（`on WMT 2014`、`with 8 GPUs`）。

## 3. 归一键（norm）

```
小写 → 去多余空白 → 去掉非字母数字空格连字符点 → 长度>4 且以 s 结尾（非 ss）时去复数
```

同一 `norm` 键 → 同一节点；不同 `type` 不自动合并（避免 `BERT`(method) 与 `BERT`(metric) 相撞）。
缩写与全称通过 `全称 (缩写)` 句式建立关联：`Bidirectional Encoder Representations from Transformers (BERT)`。

## 4. 抽取门槛（不满足就不建）

| 规则 | 理由 |
|---|---|
| 实体必须是"显著专名"：全大写缩写、≥2 词专名，或出现 ≥3 次的首字母大写词 | 一次性大写词多为引文姓氏或句首词，建了就是噪声 |
| 主语/宾语必须匹配到显著实体，否则跳过该分句 | 用整句话当实体名是图谱最常见的垃圾来源 |
| 关系必须由动词触发（复用断言层的关系判定） | 共现不是关系 |
| 边的 `quote` 必须是所引块的逐字子串 | C 类核验的前提 |
| 数值指标必须带单位（`%`、`BLEU`、`F1`…） | 避免把年份、编号当指标值 |
| 作者必须是 `Firstname Lastname` 且正文中出现 | 机构名、邮箱、脚注符号不是研究者 |

## 5. 冲突处理

同一 `(method, metric)` 出现两个相差 >2% 的取值时：

1. 两条 `reports_metric` 边都保留，各自带自己的证据；
2. 写入 `graph.conflicts[]`，`type: metric_value_disagreement`，附两个值和两个边 id；
3. `resolution` 固定为"保留两条并标注来源，不做平均"——平均会造出一个原文没有的数字。

## 6. 增量更新

- `--graph existing.json`：加载既有图，`seq_node`/`seq_edge` 从最大值继续；
- 既有 `id` 永不复用或重排；
- 重复实体走 `merge_log`（`basis` 写明依据），不新建节点；
- 新论文的结论节点与既有 `result` 节点并存，跨论文比较通过 `dataset`/`metric` 节点汇合。

## 7. 拒绝/跳过统计

`graph.stats` 记录 `clauses_seen` 与 `skipped`；`skipped` 包含：从属从句碎片、主语非显著实体、
宾语不可信、超长分句。跳过比硬凑更符合"图要能回原文"的要求。
