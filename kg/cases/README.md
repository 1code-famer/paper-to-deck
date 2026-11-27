# 三份不同材料上的图谱构建结果（示例，非赛题固定案例）

| 案例 | 材料 | 节点 | 边 | 实体类型 | 关系 | 合并 | 冲突 | Q1/Q2/Q3/Q4 | 八项自检 |
|---|---|---|---|---|---|---|---|---|---|
| case1_attention | 英文双栏论文（Attention Is All You Need） | 27 | 6 | author:2、dataset:1、method:23、result:1 | evaluated_on:1、outperforms:1、part_of:2、uses:2 | 27 | 0 | 1/0/1/20 | ✓/✓/✓/✓/✓/✓/✓/✓ |
| case2_bert | 图表密集论文（BERT），字间空格需重建 | 65 | 21 | author:6、dataset:5、method:52、metric:1、result:1 | evaluated_on:9、outperforms:3、part_of:6、reports_metric:1、uses:2 | 54 | 0 | 9/1/3/26 | ✓/✓/✓/✓/✓/✓/✓/✓ |
| case3_cn_math | 中文公式型讲义（无章节标题） | 1 | 0 | result:1 | — | 0 | 0 | 0/0/0/1 | ✓/✓/✓/✓/✓/✓/✓/✓ |

自检项依次为 K1 节点锚点 / K2 表面形式逐字 / K3 拓扑 / K4 边证据逐字 / K5 身份唯一 / K6 导出 / K7 查询 / K8 合并。

## 增量更新实测

把 Attention 图（27 节点 / 6 边）作为既有图，再并入 BERT：结果 89 节点 / 27 边，`N0001`–`N0005` 编号保持不变，新增节点从后续编号继续，合并记录 82 条。

## 观察

- 英文论文的实体（GLUE/SQuAD/BERT/WordPiece）与 `evaluated_on`、`outperforms` 边都能回原文。
- 中文讲义没有任何可抽取的命名实体关系，图退化为 1 个结论节点、0 条边，`status: no_edges`——这是如实结果，不是失败。
- 精度优先的代价是召回：`uses` 边只在宾语也是显著实体时才建，宁可少一条边也不建一条假边。
