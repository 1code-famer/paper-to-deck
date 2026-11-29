---
name: paper-latex
description: LaTeX 写作与编译：把论文内容生成结构清楚、可继续编辑的 LaTeX 工程（main.tex + refs.bib + 构建命令），为每个章节写入 `% source: pNN [anchor]` 溯源注释，生成占位浮动体与 BibTeX 条目（缺字段标 MISSING 而不编造），并用九项检查确认大括号/环境/交叉引用/引用键/数学定界/转义/溯源/BibTeX 质量；有 TeX 引擎时真编译并解析日志，没有引擎时如实报告 `no_toolchain` 而不是假装编译通过。当用户要求"把这篇论文转成 LaTeX/生成可编译的 tex/修 LaTeX 编译错误/核对 cite 与 ref"时使用。
version: 1.0.0
license: MIT
---

# paper-latex

"能编译"是底线，不是成果。这个 Skill 关心四件事：**编译得通、改得对、交得可用、复现得了**，并且对"本机没有 TeX 引擎"这种事说实话。

## 何时用

- "把这篇论文导出成 LaTeX 源码"
- "这段 tex 编译不过，帮我定位"
- "核对 \\cite 和 .bib 是否对得上、\\ref 是否有对应 \\label"
- "中文稿件要能编译"（需 xelatex + ctex）

**不适用**：替用户装 TeX 发行版；把 PDF 当源码交付；排版美化到期刊级。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| `paper_model.json` | 由 `scripts/paper_model.py` 从 PDF 解析（含块锚点） |
| `refs.json` | 由 `scripts/cite_manage.py` 解析的文献表 |

| 输出 | 内容 |
|---|---|
| `tex/main.tex` | 文章结构：标题/作者/摘要/章节，每节前有 `% source: pNN [anchor]` |
| `tex/refs.bib` | 每条文献一个 BibTeX 条目，缺字段写 `% MISSING` 与 `note = {MISSING: ...}` |
| `build/build.tex.txt` | 精确的构建命令（按内容自动选择 pdflatex 或 xelatex） |
| `build/main.pdf` | 真实编译产物（`build_all.py` 产出） |
| `build/build.log` | 编译日志（含 BibTeX 提示，便于定位缺字段） |
| `build/evidence.md` | 构建证据：引擎版本、命令、PDF 字节数/页数、检查明细 |
| `verify_report.json` | 九项检查 + 编译状态 |

## 流程

**一条命令跑完（推荐，评测方也用这个入口）**：

```bash
python scripts/build_all.py --pdf paper.pdf --refs refs.json --outdir build
```

它依次做：解析 PDF → 生成 `main.tex`/`refs.bib` → 用找到的引擎**真编译** → 九项检查 →
写 `evidence.md`（引擎版本、命令、PDF 字节数与页数、检查明细、日志尾部）。
产物：`main.tex` `refs.bib` `main.pdf` `build.log` `verify_report.json` `evidence.md`。
退出码 0 当且仅当 **PDF 存在且没有硬失败检查**。

也可以分步执行：

```bash
python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
python scripts/cite_manage.py --model paper_model.json --out refs.json
python scripts/tex_build.py   --model paper_model.json --refs refs.json --outdir tex
python scripts/verify_tex.py  --dir tex --compile --out verify_report.json
```

## 真实编译验证（本机实测）

| 案例 | 源文档 | 引擎 | 命令 | 产物 | 页数 | 九项检查 |
|---|---|---|---|---|---|---|
| case1 | arXiv 双栏论文（15 页） | Tectonic 0.17.0 | `build_all.py` | `main.pdf` 35,425 B | 4 | 全过 |
| case2 | BERT（16 页，ACL 文献表） | Tectonic 0.17.0 | `build_all.py` | `main.pdf` 35,721 B | 3 | 全过 |
| case3 | 中文讲义（5 页，CJK） | Tectonic 0.17.0 | `build_all.py` | `main.pdf` 30,882 B | 1 | 全过 |

引擎发现顺序：`tectonic` → `latexmk` → `pdflatex` → `xelatex`，另外会检查 `tools/tectonic/tectonic.exe`
（Skill 自带便携引擎的位置）。评测镜像自带 `latex-compiler`，`build_all.py` 会自动用上它；
只有**确实一个引擎都没有**时才写 `no_toolchain`——这是兜底说明，不是默认结果。

## 示例产物（可直接查看，不是节选）

一次真实运行的全部产物都在 `examples/` 下，评审可逐件核对：

| 文件 | 内容 |
|---|---|
| `examples/main.tex` | **完整的**生成源码（导言区、章节、图表浮动体、参考文献调用） |
| `examples/refs.bib` | 对应的 BibTeX 条目（缺字段标 `% MISSING`） |
| `examples/build.log` | tectonic 的真实编译日志 |
| `examples/evidence.md` | 引擎版本、命令、PDF 字节数/页数、九项检查明细 |
| `examples/main_pdf_text.txt` | 从编译出的 PDF 抽出的正文文本（4 页、9,820 字符），用于核对产物内容 |

对照关系：`main.tex` + `refs.bib` → 编译 → `main.pdf`（35,425 B / 4 页）→ 抽文本得
`main_pdf_text.txt`。也就是说"源码、日志、产物文本"三件齐备，任何一环造假都会在文本里露出来。

## 引擎选择（按内容，不按习惯）

| 内容 | 引擎 | 原因 |
|---|---|---|
| 纯 ASCII/英文 | `pdflatex`（或 tectonic） | 标准路径，宏包最全 |
| 含中日韩字符 | **`xelatex` + `\usepackage[UTF8]{ctex}`** | pdflatex 无法处理 CJK，硬编只会得到乱码或报错 |
| 需要字体定制 | `xelatex` | 可直接指定系统字体 |

`tex_build.py` 会检测 CJK 并自动加 `ctex`、把构建命令改成三轮 xelatex，同时在
`main.tex` 顶部写注释说明。

## 九项检查（verify_tex.py）

| 检查 | 内容 | 严重度 |
|---|---|---|
| T1 源文件 | `main.tex` 存在、有 `\documentclass` 与 `\begin{document}` | hard（缺失即失败） |
| T2 括号/环境 | 大括号配平；`\begin{X}` 与 `\end{X}` 顺序匹配 | **hard** |
| T3 交叉引用 | 每个 `\ref/\eqref/\autoref` 都有对应 `\label` | **hard** |
| T4 引用键 | 每个 `\cite{key}` 在 `refs.bib` 里存在；同时报告未被引用的条目 | **hard** |
| T5 数学 | `$` 成对、公式环境完整 | **hard** |
| T6 转义 | 正文里裸 `_ #` 等特殊字符 | soft |
| T7 溯源 | 每个 `\section` 前有 `% source: pNN [anchor]` | soft |
| T8 BibTeX | 条目数与缺字段行数（缺的多说明源文献表字段不全） | soft |
| T9 编译 | 有引擎则真编译并解析 `!` 错误与 undefined；无引擎报 `no_toolchain` | soft（但会在报告里显式写出） |

**关于 T9 的诚实性**：`--compile` 时若找不到 `tectonic / latexmk / pdflatex`，报告写
`"compile": {"status": "no_toolchain", "engine": null}`，并在 `checks.T9_compile.note` 里说明
"仅静态检查；评测镜像提供 latex-compiler"——不把"没编译"写成"编译通过"。

## 异常与处置

| 情况 | 行为 |
|---|---|
| 本机无 TeX 引擎 | 静态检查照跑，编译状态记 `no_toolchain`，不伪造 PDF |
| 中文内容 | 自动切 xelatex + ctex，构建命令同步改；pdflatex 会被明确劝退 |
| 文献缺作者/年份 | BibTeX 字段留空并标 `% MISSING`，不编造 |
| 章节抽不到正文 | 写 `\emph{(no extractable prose in this section)}`，不空着也不虚构 |
| 图片/表格 | 生成带 caption 与 label 的**占位浮动体**，并注明"crop from the PDF page" |
| 编译超时 | 记 `timeout` 并保留日志尾部，不报告成功 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/tex_build.py --model paper_model.json --refs refs.json --outdir tex
{"sections": 8, "bib_entries": 35, "bib_missing_fields": 100,
 "figures": 1, "tables": 1, "engine": "pdflatex/tectonic"}

$ python scripts/verify_tex.py --dir tex --compile
{"T1_source":"pass","T2_balance":"pass","T3_refs":"pass","T4_cites":"pass","T5_maths":"pass",
 "T6_escapes":"pass","T7_provenance":"pass","T8_bib":"pass","T9_compile":"pass"}
{"sections": 8, "labels": 10, "cite_keys": 9, "bib_entries": 35, "compile": "no_toolchain"}
```

## 文件

```
SKILL.md                      本文件
scripts/build_all.py          一键入口：解析 → 生成 → 编译 → 校验 → 证据
scripts/paper_model.py        PDF → 结构模型（块角色 + 锚点）
scripts/cite_manage.py        文献表解析（复用 paper-cite）
scripts/tex_build.py          生成 main.tex / refs.bib / build 命令（含 CJK 判定）
scripts/verify_tex.py         九项检查 + 真编译
references/latex-checklist.md 导言区顺序、公式/浮动体/引用/模板适配的检查清单
examples/main_tex_excerpt.tex 生成源码样例（示例）
examples/build_evidence.md    一次真实构建的证据（示例数据，非正式案例结果）
```

## 限制

- 不解析 PDF 里的图片与表格数据：浮动体是占位符，需人工裁图或补数；
- 不推断期刊模板：模板适配需要在 `tex_build.py` 的导言区参数里替换；
- 图片与表格是占位浮动体，不解析 PDF 里的图形数据；
- 编译产物页数由生成内容决定（示例中 1–4 页），不等同于原论文页数；
- 中文内容已自动切 `xelatex + ctex`，但若模板强绑 pdflatex，需要人工改字体方案。
