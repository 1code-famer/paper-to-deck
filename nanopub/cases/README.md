# 三份不同材料上的断言抽取结果（示例，非赛题固定案例）

| 案例 | 材料 | 页 | 断言 | 拒收 | 含数值 | 关系分布 | 八项自检 |
|---|---|---|---|---|---|---|---|
| case1_attention | 英文双栏论文（Attention Is All You Need） | 15 | 48 | 36 | 3 | correlates:1、causes:1、reports:14、achieves:1、outperforms:2、uses:29 | ✓/✓/✓/✓/✓/✓/✓/✓ |
| case2_bert | 图表密集论文（BERT），字间空格需重建 | 16 | 60 | 58 | 17 | achieves:2、improves:2、causes:5、outperforms:3、reports:17、uses:31 | ✓/✓/✓/✓/✓/✓/✓/✓ |
| case3_cn_math | 中文公式型讲义（无章节标题） | 5 | 18 | 6 | 0 | reports:18 | ✓/✓/✓/✓/✓/✓/✓/✓ |

自检项依次为 C1 原子性 / C2 证据逐字 / C3 数值在引用内 / C4 元数据 / C5 受控词表 / C6 导出 / C7 主语 / C8 去重。

## 观察

- 英文论文：每条断言都带页码与块锚点，C2 逐字匹配保证引用没有改写原文。
- BERT 那篇的字间空格靠字符间隙重建，否则断言会是 `webrieﬂyreview` 这类假词。
- 中文讲义没有章节标题、也缺作者年份：断言仍能抽（18 条），来源以 `source_id` 追溯，缺失项写进 `uncertainty` 而不是编一个作者。
