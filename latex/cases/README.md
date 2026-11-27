# 三份不同论文的 LaTeX 生成与校验（示例，非赛题固定案例）

| 案例 | 论文 | 页 | 章节 | label | cite 键 | bib 条目 | 编译状态 | 九项校验 |
|---|---|---|---|---|---|---|---|---|
| case1_attention | 英文双栏论文（Attention） | 15 | 8 | 10 | 9 | 35 | no_toolchain | 全过 |
| case2_bert | 图表密集论文（BERT） | 16 | 8 | 10 | 0 | 43 | no_toolchain | 全过 |
| case3_cn | 中文公式型讲义 | 5 | 1 | 1 | 0 | 0 | no_toolchain | 全过 |

编译状态 no_toolchain 的含义：本机没有 TeX 引擎（tectonic / latexmk / pdflatex 均未安装），
报告如实记录"未编译"，只做九项静态检查；评测镜像自带 latex-compiler，--compile 会在那里真编译并解析日志。

## 观察

- 英文论文：8 章节全部带 `% source: pNN [anchor]`，9 个 cite 键与 35 条 bib 对得上，括号、环境、数学定界、交叉引用全通过。
- BERT：43 条 bib、缺字段 115 处——源文献表字段不全，Skill 标 MISSING 而不编造作者与年份；cite 键为 0 是因为选中段落里没有可解析的行内引用，如实记 0。
- 中文讲义：自动判定 CJK，加载 ctex、构建命令改为 xelatex 三轮；只有 1 个可识别章节，静态检查仍全过。
