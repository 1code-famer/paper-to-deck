---
name: paper-cite
description: 参考文献与引用管理：解析稿件正文的引用点与文末文献表，把每个引用点对到具体条目，检出悬空引用、重复条目、未引用条目、年份/编号不一致与缺字段；按声明的操作（合并、删除、插入、改序）重排编号并重写文末列表，可输出 GB/T 7714、APA、IEEE 三种样式，全程产出 old→new 映射与改动台账。当用户要求"对一下正文引用和文献表/统一参考文献格式/合并重复文献/重排编号"时使用。
version: 1.0.0
license: MIT
---

# paper-cite

引用管理的核心不是排版，而是**每一处引用都能落到一条真实条目上，并且编号在改动后仍然同步**。

## 何时用

- "正文引用和文末文献表对不上，帮我核一遍"
- "合并重复文献、删掉不引的、重排编号"
- "把参考文献改成 GB/T 7714 / APA / IEEE"
- "这条引用在文献表里是不是不存在"

**不适用**：联网核验 DOI 是否真实存在（无网络依赖）；代替精读判断论断与文献主题是否匹配。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 稿件 PDF（或已有的 `paper_model.json`） | 需含正文与文末文献表 |
| `ops.json`（可选） | 声明的操作：`merge` / `delete` / `insert` / `style` |

| 输出 | 内容 |
|---|---|
| `refs.json` | 条目字段（作者/年份/题名/DOI/页）、缺失字段清单、重复标记 |
| `cites.json` | 每个引用点：句子、样式、标签、解析到的条目、页码 + 块锚点 |
| `issues.json` | 悬空引用 / 重复条目 / 未引用条目 / 年份不符 / 缺字段 / 编号断档 |
| `bibliography_rebuilt.md` | 重排 + 重排后的文献表（目标样式） |
| `renumber.json` | old→new 编号映射、合并记录、删除清单、缺字段统计 |
| `verify_report.json` | 八项校验 + **解析覆盖率** |

## 流程

```bash
# 1. 解析：正文引用点 + 文献表条目，互相解析
python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
python scripts/cite_manage.py --model paper_model.json --out refs.json

# 2. 重建：合并/删除/重排 + 目标样式（操作必须声明，脚本不猜）
python scripts/cite_apply.py --refs refs.json --ops ops.json --style gbt7714

# 3. 校验：一致性、覆盖率、映射完整性
python scripts/verify_cite.py --refs refs.json --cites cites.json \
    --model paper_model.json --out verify_report.json
```

## 文献表解析（三种结构，按证据选择）

| 结构 | 判定 | 切分依据 |
|---|---|---|
| 顺序编码制 | 出现 `[12]` 标记 | 按 `[n]` 切，同号分块合并 |
| 段落结构型（ACL 等） | ≥25% 的块以四位年份开头 | 按块边界切，年份块并回上一条 |
| 著者—出版年（APA） | 出现 `Surname, X.` 起始 | 按作者起点切 |

**引用解析**：数字引用按 `[n]` → 条目编号；文献表不带 `[n]` 时按**列表位置**解析（可复核的约定，写在 `renumber.json` 里）；著者—年份按 `(姓, 年)` 匹配，允许 1 年误差并标记 `year_match`。

## 声明式操作（ops.json）

```json
{"merge": [["[5]", "[6]"]], "delete": ["[12]"], "style": "gbt7714"}
```

- `merge`：保留组内第一条，其余编号指向它，记录 `basis: declared_by_operator`；
- `delete`：从未引用/不需要的条目里删除；
- `insert`：给定 `after` 与条目字段，插入后统一重排；
- 任何操作都产出 `old→new` 映射，正文与列表同步。

## 校验（verify_cite.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| C1 解析 | 每个引用点能否落到条目；**同时给出覆盖率**（不达标不判死，如实报告） | soft |
| C2 标识 | 条目有作者、年份、题名；缺字段逐条列出 | soft |
| C3 重复 | 无同 DOI、无同归一题名的两条 | **hard** |
| C4 未引用 | 有条目但正文没引用 → 列出来，不静默丢弃 | soft |
| C5 编号 | 列表编号 1..N 连续、引用不超过条目数 | soft |
| C6 样式 | 正文引用样式内部一致（数字 / 著者—年份） | soft |
| C7 锚点 | 每个引用点带存在的页码与块锚点 | **hard** |
| C8 计数 | `refs/cites/issues` 三份输出互相吻合 | soft |

**为什么很多项是 soft**：文献表解析有覆盖率上限（样例中英文双栏论文为 92% / 75%），把"解析不到"判成硬失败会掩盖真实任务——所以硬检查只保留工具自己能完全控制的两项（不产生重复、不丢锚点），其余如实列进 `issues.json`。

## 异常与处置

| 情况 | 行为 |
|---|---|
| 稿件没有文献表 | `status: no_reference_section`，不产出空表、不报错退出 |
| 正文引用文献表里没有 | 记 `dangling_citation`，不替作者补一条 |
| 同一文献多种写法 | 先按 DOI、再按 80 字归一题名判重；判重依据写进 `duplicate_of` |
| 条目缺 DOI/页码 | 只记 `missing_fields`，**不编造** |
| 编号断档 | 记 `numbering_gap`，重排时补齐并给映射 |
| 扫描件/无文本层 | 上游解析失败即报错退出，不产出假条目 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/cite_manage.py --model paper_model.json --out refs.json
{"entries": 42, "citations": 131, "resolved": 121, "issues": 61,
 "by_type": {"dangling_citation": 10, "missing_fields": 50, "year_mismatch": 1}}

$ python scripts/cite_apply.py --refs refs.json --ops ops.json --style gbt7714
{"in": 42, "out": 41, "merged": 1, "deleted": 1, "entries_with_missing_fields": 41}
```

示意输出（示例）：`[5]` 与 `[6]` 合并后，原 `[37]` 重排为 `[38]`，映射写在 `renumber.json`。

## 文件

```
SKILL.md                      本文件
scripts/paper_model.py        PDF → 结构模型（块角色 + 锚点）
scripts/cite_manage.py        解析条目与引用点、判重、产出 issues
scripts/cite_apply.py         合并/删除/重排 + 三种样式输出 + 映射
scripts/verify_cite.py        八项校验 + 覆盖率
references/field-dictionary.md 三种文献表结构、样式的字段要求、判重与编号规则
examples/refs_sample.json     条目与引用点样例（示例数据）
examples/ops_sample.json      声明式操作样例
```

## 限制

- 不做联网 DOI 核验：真实性核验依赖稿件自身的 DOI 字段与重复检测；
- 参考文献样式输出为**字段拼接**：缺卷期页的条目会短一截，但不会编造字段；
- 中文学位论文的 GB/T 7714 细节（文献类型标识 `[J]/[M]/[D]`）需在 `references/field-dictionary.md` 的映射表里扩展；
- 论断与所引文献主题是否匹配属语义判断，不在本 Skill 的自动结论内。
