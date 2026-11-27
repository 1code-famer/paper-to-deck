# Attention Is All You Need — 方法与实验（草稿）

## 1 方法

- At each step the model is auto-regressive [10], consuming the previously generated symbols as additional input when generating the next.
- We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1].
- To facilitate these residual connections, all sub-layers in the model, as well as the embedding layers, produce outputs of dimension dmodel = 512.
- Similar to the encoder, we employ residual connections around each of the sub-layers, followed by layer normalization.
- We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values.
- In practice, we compute the attention function on a set of queries simultaneously, packed together into a matrix Q.
- We compute the matrix of outputs as:
- Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions.
- In this work we employ h = 8 parallel attention layers, or heads.
- For each of these we use dk = dv = dmodel/h = 64.

## 2 实验设置

### 2.1 数据与指标

- 数据集：**WMT 2014**（p.7 `p07-b007`）

- 指标：**perplexity**（原文未给出数值）（p.8 `p08-b013`）
- 指标：**accuracy**（原文未给出数值）（p.8 `p08-b013`）
- 指标：**BLEU**（原文未给出数值）（p.8 `p08-b013`）
- 指标：**BLEU** = 106（p.9 `p09-b015`）
- 指标：**BLEU** = 28.4（p.8 `p08-b016`）
- 指标：**BLEU** = 41.0（p.8 `p08-b017`）

### 2.2 超参数

- layers：原文未给出可解析数值（p.3 `p03-b002`）
- layers：6（p.3 `p03-b004`）
- layers：1（p.3 `p03-b004`）
- layers：8（p.5 `p05-b012`）
- attention heads：8（p.5 `p05-b012`）
- parameters：原文未给出可解析数值（p.5 `p05-b021`）
- layers：30（p.5 `p05-b023`）
- GPUs：8（p.7 `p07-b009`）
- parameters：0.4（p.7 `p07-b009`）
- training steps：12（p.7 `p07-b009`）
- training steps：3.5（p.7 `p07-b009`）
- optimizer：20（p.7 `p07-b011`）
- learning rate：原文未给出可解析数值（p.7 `p07-b011`）
- training steps：1.5（p.7 `p07-b013`）
- warmup：1.5（p.7 `p07-b013`）
- training steps：原文未给出可解析数值（p.7 `p07-b014`）
- warmup：原文未给出可解析数值（p.7 `p07-b014`）
- dropout：33（p.8 `p08-b012`）
- dropout：原文未给出可解析数值（p.8 `p08-b012`）
- attention heads：3（p.9 `p09-b009`）
- attention heads：原文未给出可解析数值（p.9 `p09-b009`）
- learning rate：22（p.9 `p09-b014`）
- dropout：5.4（p.9 `p09-b014`）
- parameters：22（p.9 `p09-b014`）
- beam size：22（p.9 `p09-b014`）
- training steps：106（p.9 `p09-b015`）
- beam size：21（p.10 `p10-b002`）
- GPUs：3.5（p.8 `p08-b016`）
- dropout：0.1（p.8 `p08-b017`）
- beam size：4（p.8 `p08-b018`）

## 3 结果

| 数据集 | 指标 | 数值 | 出处 |
|---|---|---|---|
| — | BLEU | 106 | p.9 `p09-b015` |
| WMT 2014 | BLEU | 28.4 | p.8 `p08-b016` |
| WMT 2014 | BLEU | 41.0 | p.8 `p08-b017` |

## 4 可复现性检查

- learning rate：已有 — 学习率缺失则无法复现训练
- batch size：**缺失** — 批大小影响显存与收敛
- epochs：**缺失** — 训练轮数缺失则无法界定预算
- optimizer：已有 — 优化器缺失则无法复现更新规则
- warmup：已有 — warmup 策略影响早期稳定性
- random seed：**缺失** — 随机种子缺失则结果不可逐位复现
- code/data availability：**缺失** — 代码与数据可得性影响可复现性

