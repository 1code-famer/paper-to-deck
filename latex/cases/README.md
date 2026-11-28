# 三份不同论文的 LaTeX 生成与真编译（示例，非赛题固定案例）

全部用 `scripts/build_all.py` 一条命令跑通：解析 → 生成 → **真编译** → 九项检查 → 证据。

| 案例 | 论文 | 源页数 | 引擎 | 编译 | PDF | 九项检查 |
|---|---|---|---|---|---|---|
| case1_attention | arXiv 双栏论文（Attention，15 页，英文） | 15 | tectonic | ok | 35,425 B | ✓/✓/✓/✓/✓/✓/✓/✓/✓ |
| case2_bert | 图表密集论文（BERT，16 页，ACL 文献表） | 16 | tectonic | ok | 35,721 B | ✓/✓/✓/✓/✓/✓/✓/✓/✓ |
| case3_cn | 中文公式型讲义（5 页，CJK） | 5 | tectonic | ok | 30,882 B | ✓/✓/✓/✓/✓/✓/✓/✓/✓ |

每个案例目录包含 `main.tex`、`refs.bib`、`main.pdf`、`build.log`、`verify_report.json`、`evidence.md`（引擎版本、命令、PDF 字节数与页数、日志尾部）。

## 观察

- 三份都能编译出 PDF（4 / 3 / 1 页），说明生成的源码在真实 TeX 引擎下可用，而不是"看起来像 LaTeX"。
- 中文讲义自动切到 xelatex + ctex 并编译成功（30,882 B）。
- BERT 的 43 条 bib 有 115 处缺字段，编译时 BibTeX 会警告但不中断；缺字段在 `refs.bib` 里标 `% MISSING`，不编造。
- 生成的 PDF 页数（1–4 页）远少于原论文页数：因为只抽取每节前两段正文，这是骨架不是全文复制——`evidence.md` 里如实记录，不夸大成"完整复现论文"。
