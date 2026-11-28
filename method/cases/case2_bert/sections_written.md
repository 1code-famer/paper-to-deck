# BERT: Pre-training of Deep Bidirectional Transformers for — 方法与实验（草稿）

## 1 方法


We pre-train BERT with two unsupervised objectives: a masked language model that predicts randomly masked tokens, and a next-sentence prediction task that learns relationships between sentence pairs. The model is a multi-layer bidirectional Transformer encoder, and fine-tuning adds a single output layer on top of the pre-trained parameters. We fine-tune on the GLUE benchmark, SQuAD v1.1 and v2.0, and SWAG, reporting accuracy, F1 and exact-match scores for each task.

## 2 实验设置

### 2.1 数据与指标

- 数据集：**GLUE**（p.5 `p05-b016`）
- 数据集：**MNLI**（p.6 `p06-b001`）
- 数据集：**QQP**（p.6 `p06-b001`）
- 数据集：**QNLI**（p.6 `p06-b001`）
- 数据集：**SST-2**（p.6 `p06-b001`）
- 数据集：**CoLA**（p.6 `p06-b001`）
- 数据集：**RTE**（p.6 `p06-b001`）
- 数据集：**SQuAD v1.1**（p.6 `p06-b006`）
- 数据集：**TriviaQA**（p.7 `p07-b004`）
- 数据集：**SQuAD 2.0**（p.7 `p07-b013`）
- 数据集：**SQuAD 1.1**（p.7 `p07-b013`）
- 数据集：**SWAG**（p.7 `p07-b024`）
- 数据集：**SQuAD**（p.8 `p08-b009`）
- 数据集：**CoNLL**（p.9 `p09-b004`）

- 指标：**accuracy**（原文未给出数值）（p.6 `p06-b004`）
- 指标：**F1** = 1.3（p.6 `p06-b014`）
- 指标：**F1**（原文未给出数值）（p.6 `p06-b014`）
- 指标：**accuracy** = 5（p.8 `p08-b015`）
- 指标：**perplexity**（原文未给出数值）（p.8 `p08-b016`）

### 2.2 超参数

- training steps：原文未给出可解析数值（p.3 `p03-b033`）
- parameters：原文未给出可解析数值（p.3 `p03-b033`）
- layers：原文未给出可解析数值（p.3 `p03-b037`）
- attention heads：原文未给出可解析数值（p.3 `p03-b037`）
- hidden size：原文未给出可解析数值（p.3 `p03-b037`）
- parameters：110（p.3 `p03-b038`）
- hidden size：12（p.3 `p03-b038`）
- batch size：32（p.6 `p06-b003`）
- epochs：32（p.6 `p06-b003`）
- learning rate：5（p.6 `p06-b003`）
- hidden size：5.2（p.6 `p06-b004`）
- epochs：5（p.6 `p06-b012`）
- batch size：48（p.7 `p07-b021`）
- batch size：16（p.7 `p07-b026`）
- learning rate：2（p.7 `p07-b026`）
- epochs：2（p.7 `p07-b026`）
- parameters：2017（p.8 `p08-b015`）
- parameters：340（p.8 `p08-b015`）
- hidden size：200（p.9 `p09-b001`）
- layers：95.5（p.9 `p09-b014`）
- layers：0.3（p.9 `p09-b018`）

## 3 结果

| 数据集 | 指标 | 数值 | 出处 |
|---|---|---|---|
| — | F1 | 1.3 | p.6 `p06-b014` |
| — | accuracy | 5 | p.8 `p08-b015` |

## 4 可复现性检查

- learning rate：已有 — 学习率缺失则无法复现训练
- batch size：已有 — 批大小影响显存与收敛
- epochs：已有 — 训练轮数缺失则无法界定预算
- optimizer：**缺失** — 优化器缺失则无法复现更新规则
- warmup：**缺失** — warmup 策略影响早期稳定性
- random seed：**缺失** — 随机种子缺失则结果不可逐位复现
- code/data availability：已有 — 代码与数据可得性影响可复现性

