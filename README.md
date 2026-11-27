# paper-to-deck 与同系列论文处理 Skill

本仓库是 **玻尔产品周赛 · 北化分站赛第一期** 的参赛作品集合，共九份 Skill。
它们共用同一套 PDF 结构解析层（分栏阅读顺序 + 字符间隙重建空格 + 行尾连字符还原 + 页级锚点 `pNN-bNNN`），
每份 Skill 只做一件事，并各自带一套确定性自检。

## 作品一览

| 作品 | 目录 | 赛题 | 一句话 |
|---|---|---|---|
| **paper-to-deck** | [`仓库根目录（`SKILL.md`）`](仓库根目录（`SKILL.md`）) | [`ppt-c7b80f0d`](https://play.bohrium.com/challenge/ppt-c7b80f0d) | 论文 PDF → 可编辑学术 PPT（页级证据 + 讲稿备注） |
| **paper-notes** | [`notes/`](notes/) | [`product-arena-06-6d8cf72b`](https://play.bohrium.com/challenge/product-arena-06-6d8cf72b) | 论文 PDF → 结构化可核验笔记（章节对齐 + 卡片 + 知识点） |
| **paper-nanopub** | [`nanopub/`](nanopub/) | [`product-arena-09-0e8befd4`](https://play.bohrium.com/challenge/product-arena-09-0e8befd4) | 论文正文 → 可核验断言 + Nanopublication（JSON/TriG） |
| **paper-kg** | [`kg/`](kg/) | [`product-arena-10-760d1a0b`](https://play.bohrium.com/challenge/product-arena-10-760d1a0b) | 论文 → 带证据的知识图谱（实体/关系/查询/增量合并） |
| **paper-polish** | [`polish/`](polish/) | [`product-arena-02-7051d92d`](https://play.bohrium.com/challenge/product-arena-02-7051d92d) | 学术润色 + 语义守恒校验（数值/引用/限定强度/术语） |
| **paper-cite** | [`cite/`](cite/) | [`product-arena-03-429cc14d`](https://play.bohrium.com/challenge/product-arena-03-429cc14d) | 引用核对 / 判重 / 重排编号 / 三种样式重建 |
| **paper-intro** | [`intro/`](intro/) | [`product-arena-04-4b82ad21`](https://play.bohrium.com/challenge/product-arena-04-4b82ad21) | 引言与相关工作四段骨架 + 逐句溯源 + 引用覆盖 |
| **paper-method** | [`method/`](method/) | [`product-arena-05-64faa4a2`](https://play.bohrium.com/challenge/product-arena-05-64faa4a2) | 方法与实验章节（步骤/超参/结果/可复现性缺口） |
| **paper-latex** | [`latex/`](latex/) | [`product-arena-07-865de7e4`](https://play.bohrium.com/challenge/product-arena-07-865de7e4) | LaTeX 工程生成 + 九项检查（CJK 引擎判定、无工具链如实报告） |

## 共同设计

1. **锚点可回原文**：每个文本块有稳定编号 `pNN-bNNN`（第 NN 页第 NNN 块，按分栏阅读顺序），
   所有产出的证据字段都用这个编号，评审可按页码翻原文核对。
2. **块角色判定**：正文 / 图注 / 页脚 / 脚注 / 图标签 / 字间空格丢失块被分别标记，只有正文可被引用。
3. **拒绝优于编造**：解析不到、字段缺失、引用不存在、数值对不上，一律如实标注，不补、不猜、不平均。
4. **自检是硬门槛**：每份 Skill 都有 6–9 项检查，关键项（证据逐字、锚点存在、引用可解析）失败即报错。
5. **无工具链时说实话**：本机没有 TeX 引擎时，LaTeX 那份会写 `no_toolchain` 而不是假装编译通过。

## 目录约定

每份 Skill 目录下结构一致：

```
SKILL.md            用途、输入输出、规则、异常处置、最小示例
scripts/            可独立运行的脚本（纯标准库 + python-pptx / pymupdf 可选）
references/         字段字典、规则表、检查清单
examples/           最小示例（标明为示例）
cases/              三份不同论文上的真实运行结果与自检报告
GITHUB_URL.txt      本题作品位置
```

## 环境

```bash
pip install pymupdf pdfplumber python-pptx   # PDF 解析与 PPT 生成
# LaTeX 那份需要 TeX 引擎：tectonic / TeX Live / MiKTeX 任一
```

## 许可

MIT，见 [LICENSE](LICENSE)。
