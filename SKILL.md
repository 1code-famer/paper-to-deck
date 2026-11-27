---
name: paper-to-deck
description: 把一篇研究论文的 PDF 变成可编辑、可核验的学术汇报 PPT（.pptx）。抽出论文主线（问题→缺口→方法→证据→限制→结论），为每页保留页级证据映射（页码 + 图表编号 + 块锚点），生成与页面文字不重复的讲稿备注，并导出真实渲染预览供复核。当用户要求"把这篇论文做成组会汇报 / 学术 PPT / 讲解幻灯片"，或需要核对每页结论能否回到原文图、表、章节时使用。
version: 1.0.0
license: MIT
---

# paper-to-deck

论文是连续的叙述，PPT 是离散的页级表达。本 Skill 只做一件事：**把论文结构重写成页序，并让每一页都能被追溯和复核**——不是把段落切块贴进页面。

## 何时用

- "把这篇 PDF 做成 15 分钟的组会汇报"
- "这几页引用的图和表对不对"
- "我要在给定模板里排，但不想丢证据"
- 需要复核：每页数字、图表编号能否回到原文

**不适用**：凭空生成论文没有的结论；科研绘图美化；替代精读。

## 输入 / 输出

| 输入 | 说明 |
|---|---|
| 论文 PDF | 必需。文本型 PDF 可直接跑；扫描件需 OCR（见"异常"） |
| 模板 .pptx | 可选。给了就用它的母版/版式，不给就用 `templates/layout_spec.json` 的 16:9 版式 |
| 参数 | `--audience`（听众）、`--minutes`（时长）、`--max-slides`（页数上限） |

| 输出 | 内容 |
|---|---|
| `paper_model.json` | 论文结构模型：块锚点 `p07-b012`、章节层级、图表题注、公式号、带单位数值 |
| `deck_plan.json` | 页级大纲：每页 claim / bullets / evidence / notes，**可人工改后再渲染** |
| `deck.pptx` | 可编辑演示文件，每个文本框都是真实形状，备注页带讲稿 |
| `figures/` | 从 PDF 版面裁出的图表区域（仅在能确定区域时生成） |
| `render/` | 导出 PDF + 逐页 PNG 预览 + `render_report.json` |
| `verify_report.json` | 六项自检结果（见"自查"） |

## 流程（4 步，全部可重跑）

```bash
# 1. PDF → 结构模型（含页级锚点、图表题注、数值）
python scripts/paper_model.py --pdf paper.pdf --out paper_model.json

# 2. 结构模型 → 页级大纲（主线重写；可人工编辑 deck_plan.json）
python scripts/plan_deck.py --model paper_model.json --out deck_plan.json \
    --audience "课题组组会" --minutes 15 --max-slides 12

# 3. 大纲 → 可编辑 PPTX（--template 时写入组织方模板的占位符）
python scripts/build_deck.py --plan deck_plan.json --model paper_model.json \
    --out deck.pptx --spec templates/layout_spec.json \
    [--template organizer.pptx] --pdf paper.pdf --figures

# 4. 渲染 + 自检
python scripts/render_deck.py --deck deck.pptx --outdir render
python scripts/verify_deck.py --plan deck_plan.json --model paper_model.json \
    --pptx deck.pptx --render render/render_report.json --out verify_report.json
```

**关键设计**：第 2 步的 `deck_plan.json` 是人和 Agent 之间的契约。自动生成的主线只是初稿；改 claim、删页、换图都在这份 JSON 里做，第 3 步只负责渲染。这样"改一页"不需要重新解析 PDF。

## 模板模式（--template）

给了 `--template 组织方.pptx` 时，`build_deck.py` 会：

1. 在该模板的版式里选评分最高的一套（有 title + content 占位符、名字含 content 的优先），记在 `build_report.template.layout`；
2. **把标题写进 `TITLE` 占位符、正文写进 `BODY/OBJECT` 占位符、证据行写进 `FOOTER` 占位符、页码写进 `SLIDE_NUMBER` 占位符**；
3. 不覆盖模板的字体与配色（继承母版），因此换机打开不会崩版；
4. 只有"主张行"和图片是用自建文本框补的（模板没有对应占位符），位置按 16:9 版心计算；
5. 模板缺失或没有可用版式时，退回自带版式并在 `build_report.warnings` 写明原因。

`build_report.json` 里 `mode`、`title_placeholders`、`body_placeholders` 可以直接核对占位符是否真的被用上。

## 已验证的输入（三份不同类型文档）

| 案例 | 类型 | 页 | 章节 | 图表 | 产出页数 | 占位符 | 嵌入图 | 六项自检 |
|---|---|---|---|---|---|---|---|---|
| case1 | 英文双栏论文（arXiv） | 15 | 25 | 5图/5表 | 6 | 6+6 | 0 | 全过 |
| case2 | 图表密集论文（BERT） | 16 | 21 | 6图/9表 | 5 | 5+5 | 2 | 全过 |
| case3 | 中文公式型教学材料 | 5 | 1 | 0 | 3 | 3+3 | 0 | 全过 |

三份都在 `--template` 模式下运行，标题与正文全部落在模板占位符里。已知弱项：公式型材料的标题会带上公式片段；承载图注的段落字间空格丢失时不嵌图。原始产物见仓库 `demo/cases/`。

## 依赖

| 组件 | 版本 | 作用 | 缺失时 |
|---|---|---|---|
| Python | ≥ 3.9 | 全部脚本 | 无法运行 |
| python-pptx | ≥ 0.6.21 | 生成 .pptx | 第 3 步失败并提示 |
| PyMuPDF(`pymupdf`) | ≥ 1.23 | 文本+版面+裁图+渲染 | 回退 pdfplumber，再回退 pypdf（丢版面） |
| LibreOffice(`soffice`) | 任意近期版本 | pptx→pdf 预览 | 第 4 步报错并给出替代（用宿主 office 渲染工具） |

安装：`pip install python-pptx pymupdf pdfplumber`。模板与版式全部是文本 JSON，无需二进制资源。

## 页级证据映射怎么用

`paper_model.json` 里每个文本块有稳定锚点，形如 `p05-b012`＝第 5 页第 12 个文本块（按分栏阅读顺序编号）。`deck_plan.json` 每页的 `evidence[]` 就是锚点列表：

```json
{"page": 8, "anchor": "p08-b016", "what": "结果陈述", "label": "Table 2"}
```

页脚会把它们渲染成 `证据：p.8 Table 2 [p08-b016]`，复核时按页码翻原文即可。`verify_deck.py` 会检查每个页码不越界、每个图表编号在论文里真实存在——**引用对不上就报错，而不是静默通过**。

## 讲稿备注

备注由 `plan_deck.py` 生成，规则是"补充而不是重复"：写讲法、过渡与被追问时的补充证据，不抄页面文字。`verify_deck.py` 的 C4 会检查备注是否原样复述了某条 bullet，复述即判失败。

## 自查（verify_deck.py）

| 检查 | 内容 | 失败严重度 |
|---|---|---|
| C1 覆盖 | 每页至少一条证据锚点 | soft |
| C2 定位 | 引用的页码不越界、图表编号在原文存在 | **hard** |
| C3 数字 | 页面上的每个数字都能在原文逐字找到 | **hard** |
| C4 分离 | 备注没有原样复述页面文字 | soft |
| C5 页数 | 不超过 `--max-slides` | soft |
| C6 渲染 | 导出的 PDF 页数与幻灯片数一致 | **hard** |

hard 失败时脚本以退出码 1 结束，`verify_report.json` 列出每一处。

## 异常与处置

| 情况 | 行为 |
|---|---|
| 加密 PDF | PyMuPDF 打开失败 → 依次尝试其它后端 → 全部失败则报错退出，不伪造内容 |
| 扫描件（无文本层） | 模型为空 → 明确提示"需先 OCR"，不生成空白 PPT |
| 文字层丢空格（`Here,theencoder…`） | 该块标 `spacing: collapsed`，**不用于页面文字**（猜词边界等于编造），仅作证据锚点，`traceability.warnings` 记录 |
| 图表区域无法确定 | 不插图，页脚保留图表编号，`build_report.warnings` 说明原因——宁可无图，不可错图 |
| 模板占位符不足 | 用自带 16:9 版式并记录 `template` 缺失原因 |
| 单页文字超出画布 | 逐级缩字号到下限，仍超出则丢 bullet 并记入 `build_report.dropped` |
| 页数超限 | 按 `--max-slides` 截断，保留结论页 |

## 最小示例（示例数据，非正式案例结果）

```bash
$ python scripts/paper_model.py --pdf attention.pdf --out paper_model.json
{"backend": "pymupdf", "pages": 15, "blocks": 540, "sections": 25,
 "figures": 5, "tables": 5, "numbers": 284, "title": "Attention Is All You Need"}

$ python scripts/plan_deck.py --model paper_model.json --out deck_plan.json --max-slides 11
{"out": "deck_plan.json", "slides": 6,
 "kinds": ["title", "claim", "claim", "method", "evidence", "conclusion"]}

$ python scripts/build_deck.py --plan deck_plan.json --model paper_model.json \
    --out deck.pptx --spec templates/layout_spec.json --pdf attention.pdf --figures
{"out": "deck.pptx", "slides": 6, "dropped": 0, "figures": 1}
```

示意输出（示例，仅说明接口）：第 5 页标题 `3.1 Encoder and Decoder Stacks`，页脚 `证据：p.3 Figure 1 [p03-b001]`，右侧为 Fig. 1 版面裁图并标注 `Figure 1（原文 p.3）`。

## 文件

```
SKILL.md                    本文件
scripts/paper_model.py      PDF → 结构模型（分栏阅读顺序、章节、图表、数值）
scripts/plan_deck.py        结构模型 → 页级大纲（主线重写）
scripts/build_deck.py       大纲 → 可编辑 PPTX（版式约束、越界控制、裁图）
scripts/render_deck.py      PPTX → PDF/PNG 预览
scripts/verify_deck.py      六项自检（定位/数字/备注/页数/渲染）
templates/layout_spec.json  16:9 版式参数（字号、边距、配色、规则）
references/deck-rules.md    页结构与讲稿的写作规范（给人看）
examples/example_plan.json  一份最小 deck_plan 示例（2 页，示意用）
```

## 限制

- 只处理文本型 PDF 的版面结构；数学公式按"含编号的行"识别，不做符号语义还原
- 图表裁图依据"题注上方的空白带"，多图并列或题注在图上方的期刊可能裁偏 → 此时不插图
- 主线抽取是规则式的（章节关键词 + 首句），复杂论文仍需人工在 `deck_plan.json` 里调页序
