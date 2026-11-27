# paper-to-deck

## 本仓库包含七份参赛作品

| 作品 | 目录 | 赛题 |
|---|---|---|
| **paper-to-deck**：论文 PDF → 可编辑学术 PPT | 仓库根目录（SKILL.md） | [ppt-c7b80f0d](https://play.bohrium.com/challenge/ppt-c7b80f0d) |
| **paper-notes**：论文 PDF → 结构化可核验笔记 | [
otes/](notes/) | [product-arena-06-6d8cf72b](https://play.bohrium.com/challenge/product-arena-06-6d8cf72b) |

两份作品共用同一套 PDF 结构解析层（分栏阅读顺序 + 字符间隙重建空格 + 页级锚点 pNN-bNNN），
各自有不同的产出与自检：PPT 侧查"越界/证据/渲染"，笔记侧查"覆盖/锚点/数值/可引用"。
# 作品一：paper-to-deck（论文转学术 PPT）

把一篇研究论文的 PDF 转成**可编辑、可核验**的学术汇报 PPT。

> 玻尔产品周赛 · 北化分站赛第一期 · **文献文档解析**（论文转学术 PPT）参赛作品
> 赛题：[`ppt-c7b80f0d`](https://play.bohrium.com/challenge/ppt-c7b80f0d)

论文是连续的叙述，PPT 是离散的页级表达。这个 Skill 只做一件事：**把论文结构重写成页序，并让每一页都能被追溯和复核**——而不是把段落切块贴进页面。

## 它解决的具体问题

| 常见失败 | 本 Skill 的做法 |
|---|---|
| 把摘要和段落按顺序贴进页面，主线丢失 | 规则化重写为「问题 → 缺口 → 方法 → 证据 → 限制 → 结论」，断言与证据分离 |
| 图表编号与正文引用错位 | 每页 `evidence[]` 记录 `页码 + 图表编号 + 块锚点`，页脚渲染成 `证据：p.8 Table 2 [p08-b016]` |
| 数字在搬运中被改写 | 页面上每个数字都会与原文逐字比对，找不到就 **hard fail**（`verify_deck.py` C3） |
| 长句塞进窄框溢出/缩成看不清 | 按画布容量估算行数，逐级缩字号到下限仍超出则丢条并记录，不静默溢出 |
| 讲稿备注重复页面文字 | 备注写讲法、过渡、补充证据；C4 检查发现复述即判失败 |
| 导出后字体崩坏、打不开 | `render_deck.py` 真实导出 PDF/PNG，C6 校验页数一致 |

## 30 秒试用

```bash
pip install python-pptx pymupdf pdfplumber

python scripts/paper_model.py --pdf paper.pdf --out paper_model.json
python scripts/plan_deck.py   --model paper_model.json --out deck_plan.json --minutes 15
python scripts/build_deck.py  --plan deck_plan.json --model paper_model.json \
    --out deck.pptx --spec templates/layout_spec.json --pdf paper.pdf --figures
python scripts/render_deck.py --deck deck.pptx --outdir render
python scripts/verify_deck.py --plan deck_plan.json --model paper_model.json \
    --pptx deck.pptx --render render/render_report.json --out verify_report.json
```

`deck_plan.json` 是人与 Agent 之间的契约：改页序、改主张只改这份 JSON，不必重跑解析。

## 目录

```
SKILL.md                     Skill 本体（含 YAML frontmatter、调用说明、异常处置）
scripts/paper_model.py       PDF → 结构模型：分栏阅读顺序、章节层级、图表题注、公式号、带单位数值、块锚点
scripts/plan_deck.py         结构模型 → 页级大纲
scripts/build_deck.py        大纲 → 可编辑 .pptx（版式约束、越界控制、裁图、备注）
scripts/render_deck.py       .pptx → PDF/PNG 预览
scripts/verify_deck.py       六项自检
templates/layout_spec.json   16:9 版式参数
references/deck-rules.md     页结构与讲稿的写作规范
examples/example_plan.json   最小 deck_plan 示例（示例数据）
demo/                        一次真实运行的产物（见下）
```

## demo/ 说明

`demo/` 是**在公开材料上的一次真实运行**，用于说明接口与产物形态，**不是赛题固定案例的结果**：

- `deck.pptx` — 6 页可编辑演示文件（每页带证据脚注与讲稿备注）
- `deck_plan.json` — 该次运行的页级大纲
- `verify_report.json` — 六项自检，全部 pass
- `render/deck.pdf`、`render/slide-01.png`、`render/slide-05.png` — 真实渲染预览
- `cases/` — **三份不同类型文档**（英文双栏论文、图表密集论文、中文公式型教学材料）在同一套流程下的产物与自检报告，见 [demo/cases/README.md](demo/cases/README.md)

## 模板模式

`build_deck.py --template organizer.pptx` 时，标题写进 `TITLE` 占位符、正文写进 `BODY` 占位符、
证据行写进 `FOOTER` 占位符、页码写进 `SLIDE_NUMBER` 占位符，字体与配色继承母版；
`build_report.json` 的 `mode` / `title_placeholders` / `body_placeholders` 可直接核对。

## 依赖

| 组件 | 版本 | 缺失时 |
|---|---|---|
| Python | ≥ 3.9 | 无法运行 |
| python-pptx | ≥ 0.6.21 | 第 3 步失败并提示 |
| PyMuPDF | ≥ 1.23 | 回退 pdfplumber，再回退 pypdf（丢版面） |
| LibreOffice | 任意近期版本 | 预览步骤报错并给出替代（宿主 office 工具导出 PDF 后 `--pdf-src` 传入） |

## 许可

MIT，见 [LICENSE](LICENSE)。
