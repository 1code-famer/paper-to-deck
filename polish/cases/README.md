# 三份不同输入的润色结果（示例，非赛题固定案例）

| 案例 | 输入 | 问题数 | 自动修 | 应用修改 | 九项校验 |
|---|---|---|---|---|---|
| case_a_fixture | 故意含典型问题的英文段落（6 句） | 17 | 10 | 5（Agent 语义改写） | 全过 |
| case_b_paper | 真实论文段落（Attention，8 句） | 0 | 0 | 0 | 全过 |
| case_c_markdown | Markdown + LaTeX 引用 + 图表指向 | 4 | 3 | 3 | 全过 |

校验项依次为 V1 数值 / V2 引用 / V3 单位 / V4 图表指向 / V5 限定强度 / V6 否定范围 / V7 台账 / V8 结构 / V9 术语。

## 观察

- case_b 是干净的真实论文文字：**0 条问题、0 处改动**——不为了显得有用而改写。
- case_c 保留 \\cite{} 与 (Fig. 2)、Table 1 的指向不变，只修了空转句首与 utilize。
- case_a 里 5 处语义改写（chinglish/register/hedging/terminology/citation）都由 Agent 给出理由，
  V5 拦住"把 may 改成 is"这类加限定强度；把 always 删掉属于从强到弱，允许。
