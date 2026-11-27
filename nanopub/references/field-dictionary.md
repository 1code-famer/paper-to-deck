# 字段字典与受控词表

改这里的规则等于改抽取行为；改完请同步 `scripts/assertion_split.py` 的 `RELATIONS` /
`RELATION_PATTERNS`，并跑一次 `verify_nanopubs.py`（C5 会拦住词表外的关系）。

## 1. 断言字段

| 字段 | 类型 | 含义 | 缺失时 |
|---|---|---|---|
| `id` | string | 断言标识，`A001` 起，按排序后重编 | 不允许缺失 |
| `subject` | string | 断言主体（名词短语） | 无法抽取时回落到论文主体，`subject_source=paper_subject` |
| `subject_source` | enum | `clause` / `pronoun_resolved` / `paper_subject` | 不允许缺失 |
| `relation` | enum | 受控词表中的一个（见 §3） | 默认 `reports` |
| `relation_iri` | string | TriG 里用的谓词 | 随 relation 派生 |
| `object` | object | `{value, unit}` 或 `{label}` | 关系要求数值而无数值 → 整条拒绝 |
| `qualifiers` | string[] | 条件/范围（`on WMT 2014`、`with 8 GPUs`） | 允许为空 |
| `statement` | string | 该断言对应的原文分句（逐字，≤400 字符） | 不允许缺失 |
| `evidence.type` | enum | `direct_quote`（本工具只产出直接引用） | 不允许缺失 |
| `evidence.page` | int | 原文页码（1 起） | 不允许缺失 |
| `evidence.anchor` | string | 块锚点 `pNN-bNNN` | 不允许缺失 |
| `evidence.quote` | string | 逐字子串，必须能在该块文本中匹配到 | 不允许缺失 |
| `source` | object | title/authors/year/doi/pdf/pages/source_id | 缺作者/年份 → 记入 `uncertainty` |
| `confidence.basis` | string | 为何相信它（`verbatim numeric quote` / `verbatim sentence`） | 不允许缺失 |

## 2. 块角色（决定能不能作为断言来源）

| role | 判定 | 可作断言来源 |
|---|---|---|
| `prose` | 正文段落 | ✅ |
| `caption` | 以 `Figure/Fig./Table/图/表 + 编号` 开头 | ❌ |
| `label` | 长度 < 45 且空格 ≤ 7 | ❌ |
| `footer` | 页面底部 6% 以内 | ❌ |
| `footnote` | 脚注编号开头或含 URL | ❌ |
| `noise` | arXiv 页眉、版权、会议模板字样 | ❌ |
| `collapsed` | 字间空格丢失且重建失败 | ❌ |

## 3. 受控词表（relation）

| relation | 谓词 | 宾语类型 | 触发动词（节选） |
|---|---|---|---|
| `achieves` | `ex:Achieves` | 数值 | achieve / reach / obtain / attain / 达到 / 取得 |
| `outperforms` | `ex:Outperforms` | 实体或数值 | outperform / better than / surpass / exceed / 优于 / 超过 |
| `improves` | `ex:Improves` | 数值 | improve / increase / reduce / decrease / gain / 提升 / 降低 |
| `uses` | `ex:Uses` | 实体 | use / employ / adopt / based on / trained on / 采用 / 使用 |
| `causes` | `ex:Causes` | 实体 | because / due to / lead to / result in / 因此 / 导致 |
| `correlates` | `ex:CorrelatesWith` | 实体 | correlate / associated with / related to / 相关 |
| `reports` | `ex:Reports` | 实体 | represent / denote / indicate / show / suggest / 说明 / 表示 |

**取值规则**：句中最早出现的触发动词决定关系，而不是词表顺序。

## 4. 拆解规则（原子性判据）

1. 句末标点（`.` `。` `!` `?`）与分号 `;` 切句；缩写 `e.g. / i.e. / et al. / Fig. / vs. / cf. / Sec. / Eq. / approx.`
   用哨兵保护，不当作句末。
2. `, but/while/whereas/which/although/however`、`because / due to / as a result / therefore / thus` 处分句。
3. `A and B` 仅在两侧都出现带单位数值时拆开。
4. 分句长度 <30 字符丢弃；>400 字符拒绝。
5. 以 `Unlike / As / These / Those / Such / While / Whereas / Although / If / When / Where / For example /
   In contrast / Similarly / Therefore / Thus / Because / Due to` 开头的片段是**从句碎片**，拒绝。
6. `In this section / This paper / We present / Section N / Figure N / Table N` 等**元叙述**拒绝。
7. 附录问答（`Answer: / Question: / Note: / However:`）拒绝。
8. 归一化后的 `(主语, 关系, 宾语)` 重复 → 拒绝（`duplicate_assertion`）。

## 5. 拒绝原因表（`nanopubs.json.rejected[].reason`）

| reason | 含义 | 处置建议 |
|---|---|---|
| `meta_sentence` | 元叙述（本文结构说明） | 无需处理 |
| `subordinate_fragment` | 从句碎片，无法独立判断真假 | 人工合并到主句后再抽 |
| `relation_needs_numeric_object` | 关系要求数值但句中没有 | 换关系或人工补数值 |
| `appendix_qa` | 附录问答体 | 单独建规则抽取 |
| `duplicate_assertion` | 与已有断言重复 | 无需处理 |
| `clause_too_long` | 分句过长，可能含多个断言 | 人工再切 |

## 6. 扩展

- **换语言**：在 `RELATION_PATTERNS` 里补对应语言的触发动词；`SUBORDINATE_RE` / `META_RE` 同理。
- **换学科**：`NUMBER_RE` 的单位表按领域补（如 `mol/L`、`eV`、`nm`）。
- **换导出格式**：`assertion_split.py` 里 TriG 段落可替换为 JSON-LD；字段不变，校验器无需改。
- **加关系**：`RELATIONS` 与 `RELATION_PATTERNS` 同步加，`verify_nanopubs.py` 的 `RELATIONS` 集合也要加，
  否则 C5 会把新关系判为越界。
