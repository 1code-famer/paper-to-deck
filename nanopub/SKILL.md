---
name: paper-nanopub
description: 把论文正文拆成一条条可独立判断真假的断言，为每条绑定最小证据片段（页码 + 块锚点 + 逐字引用）与来源元数据，并导出可被下游程序直接解析的 Nanopublication 结构（JSON + TriG + CSV）。当用户要求"把这篇论文的结论拆成断言/做纳米出版物/给每条结论配证据/导出可机读的知识单元"时使用。
version: 1.0.0
license: MIT
---

# paper-nanopub

一段摘要不是知识单元。这个 Skill 输出的是**能一条条核对真假**的断言，每条都带自己的证据与来源。

## 何时用

- "把这篇论文的关键结论拆成可核验的断言"
- "给每条结论找到支撑它的原句和页码"
- "导出成下游程序能直接读的结构（JSON/TriG）"
- "检查这些断言是不是说得太宽、证据够不够"

**不适用**：代替同行评审；对跨文献的断言做整合（本 Skill 只处理单篇内断言）；无文本层扫描件（需先 OCR）。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | 文本型；`--pdf` 直接给，无需预转文本 |
| 输出目录 | 五个文件同目录，便于随论文归档 |

| 输出 | 内容 |
|---|---|
| `paper_model.json` | 中间结构：块锚点 `pNN-bNNN`、块角色（prose/caption/footer/…）、章节、图表、数值 |
| `nanopubs.json` | 断言列表 + 证据 + 来源元数据 + 被拒片段及原因 + `uncertainty` |
| `nanopubs.trig` | TriG 序列化：每条断言一个命名图，含 `prov:wasDerivedFrom` 指向 PDF 页锚点 |
| `assertions.csv` | 扁平表，便于表格里并排核对 |
| `index.md` | 人读清单，一行一条断言 + 锚点 |
| `verify_report.json` | 八项自检 |

## 一条断言看起来是什么样

```json
{
  "id": "A002",
  "subject": "Both BERTBASE and BERTLARGE",
  "relation": "outperforms",
  "relation_iri": "ex:Outperforms",
  "object": {"value": 4.5, "unit": "%"},
  "qualifiers": ["on all tasks"],
  "statement": "Both BERTBASE and BERTLARGE outperform all systems on all tasks by a substantial margin, obtaining 4.5% and 7.1%",
  "evidence": {"type": "direct_quote", "page": 6, "anchor": "p06-b004",
               "quote": "Both BERTBASE and BERTLARGE outperform all systems …"},
  "source": {"title": "BERT: …", "authors": "Jacob Devlin …", "year": 2019,
             "doi": null, "pdf": "…/bert.pdf", "pages": 16, "source_id": "pdf:bert"},
  "confidence": {"basis": "verbatim numeric quote", "level": "high"}
}
```

## 流程（两步 + 自检）

```bash
python scripts/paper_model.py    --pdf paper.pdf --out paper_model.json
python scripts/assertion_split.py --model paper_model.json --out nanopubs.json
python scripts/verify_nanopubs.py --nanopubs nanopubs.json --model paper_model.json \
    --out verify_report.json
```

## 拆解规则（可复核，不是黑箱）

1. **只从 `role=prose` 的块里取**：图注、页脚、脚注、图标签、字间空格丢失块一律不作断言来源。
2. **先断句再断分句**：句号/分号切句；`, but/while/whereas/which` 与 `because/due to` 切分句；
   `A and B` 只有在两侧都带测量值时才拆开。缩写（`e.g. / i.e. / et al. / Fig.`）用哨兵保护，不会被当成句末。
3. **一句一断言**：超过 400 字符或仍含多个句末的片段直接拒绝（`clause_too_long` / 非原子）。
4. **关系取句中最早出现的动词**，映射到受控词表（见 `references/field-dictionary.md`）：
   `achieves / outperforms / improves / uses / causes / correlates / reports`。
5. **主语**取动词前最后一个逗号分隔片段、去掉介词引导；遇到 `it/this/these` 时解析为论文主体并标
   `subject_source: "pronoun_resolved"`（可审计，而不是假装没有代词）。
6. **证据**是断言自身所在的那一句原文，逐字保留；`anchor` 指向它所在的块。
7. **拒绝比编造好**：拿不到主语、关系需要数值却没有数值、与已有断言重复——都进 `rejected` 并写明原因。

## 自查（verify_nanopubs.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| C1 原子性 | 一条断言只有一个分句，无句末/分号 run-on | soft |
| C2 证据 | 引用是所引块的**逐字子串**，锚点存在、页码一致 | **hard** |
| C3 数值 | 数值对象必须出现在它自己的引用里 | **hard** |
| C4 元数据 | id 唯一；来源有标识（title/source_id/doi），缺作者年份时记入 `uncertainty` | soft |
| C5 受控词表 | 关系必须在词表内 | **hard** |
| C6 导出 | TriG 命名图数 = 断言数；CSV 行数 = 断言数 + 1 | soft |
| C7 主语 | 主语非空、非裸代词、长度 ≤ 60 | soft |
| C8 去重 | 同一 `(主语, 关系, 宾语)` 不重复 | soft |

## 异常与处置

| 情况 | 行为 |
|---|---|
| 字间空格丢失（`Here,theencoder…`） | 先用字符 bbox 间隙重建；仍失败的块只作锚点、不作断言来源 |
| 行尾连字符断词（`repre- sentation`） | 视为换行断词还原为 `representation`；真正的复合词（`state-of-the-art`）保持连字符 |
| 无作者/无年份的非论文材料 | 以 `source_id` 追溯，缺失项逐条写进 `nanopubs.json.uncertainty` |
| 断言找不到数值但关系要求数值 | 拒绝该片段（`relation_needs_numeric_object`），不降级成模糊断言 |
| 加密/无文本层 PDF | 三个后端依次尝试后报错退出，不产出空断言集 |
| 超过 60 条 | 按"有类型关系 + 有数值"排序，每页最多 4 条，保证跨页覆盖 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/assertion_split.py --model paper_model.json --out nanopubs.json
{"assertions": 60, "rejected": 57, "relations": {"achieves": 2, "outperforms": 3,
 "improves": 2, "uses": 31, "causes": 5, "correlates": 0, "reports": 17}}

$ python scripts/verify_nanopubs.py --nanopubs nanopubs.json --model paper_model.json
{"C1_atomicity":"pass","C2_evidence":"pass","C3_numbers":"pass","C4_metadata":"pass",
 "C5_vocabulary":"pass","C6_export":"pass","C7_subject":"pass","C8_dedupe":"pass"}
```

## 文件

```
SKILL.md                       本文件
scripts/paper_model.py         PDF → 结构模型（分栏顺序、角色、锚点、数值）
scripts/assertion_split.py     结构模型 → 断言 + 证据 + TriG/CSV/MD
scripts/verify_nanopubs.py     八项自检
references/field-dictionary.md 字段字典、受控词表、拆解与拒绝规则
examples/sample_assertions.json 20 条断言样例（示例）
```

## 限制

- 关系是关键词映射，不做句法分析：复杂从句（嵌套因果、被动+比较）可能归到 `reports`；
- 主语抽取到名词短语为止，不解析共指链（代词只解析到论文主体一层）；
- 跨段落/跨图的断言不合并，宁可是两条各自可核验的断言。
