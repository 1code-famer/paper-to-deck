# 风格指南与规则表

改规则要同步改三处：`scripts/lint_text.py` 的 `RULES`、`scripts/verify_polish.py` 的守恒集合、本表。
规则号在台账里被引用，不要复用旧号。

## 1. 规则表

| 规则 | 类别 | 触发 | 自动修 | 理由 |
|---|---|---|---|---|
| R01 | concision | `in order to` | → `to` | 冗余不定式标记 |
| R02 | concision | `due to the fact that` | → `because` | 冗长连词 |
| R03 | concision | `a large number of` | → `many` | 数量表达啰嗦 |
| R04 | concision | `it is important/worth (to note/noting) that` | 删除 | 空转开头 |
| R05 / R05b–d | word_choice | `utilize/utilizes/utilized/utilizing` | → `use/uses/used/using` | 按人称变形，不能一律换 use |
| R06 | register | `a lot of / lots of` | → `many` | 口语量词 |
| R07 | register | `don't / doesn't / isn't…` | 只报告 | 缩写形式不符合学术语域，展开方式取决上下文 |
| R08 | register | `very/quite/really + adj` | 只报告 | 程度副词弱化语气 |
| R09 | hedging | `obviously / clearly / of course` | 只报告 | 无证据的断言副词 |
| R10 | hedging | `proves` | → `indicates` | 强度过高；整句改写由 Agent 处理 |
| R11 | hedging | `always / never / all` | 只报告 | 绝对量词，需与数据核对 |
| R12 | chinglish | `With the development of…` | 只报告 | 需按具体动因重写整句 |
| R13 | chinglish | `play an important role in` | 只报告 | 替换要同时调主谓一致 |
| R14 | chinglish | `more and more` | 只报告 | `increasingly` 需重排语序 |
| R15 | citation | `according to the author/paper/literature` | 只报告 | 指代不明，须补具体引用 |
| R16 | clarity | `the research/study shows` | 只报告 | 主语过泛 |
| R17–R19 | format | 多余空格、标点前后空格 | 自动 | 纯格式 |
| R20 / R21 | concision | `in spite of the fact that` / `based on the fact that` | → `although` / `because` | 冗长连词 |
| R22 | concision | `it can be seen that` | 删除 | 空转句式 |
| R23 | register | `as we all know` | 删除 | 口语套语 |
| R24 | register | `firstly/secondly/thirdly` | 只报告 | 英文多用 first/second |
| R25 | nominalization | 连续 `of` 结构 | 只报告 | 名词化堆叠 |
| G01 | terminology | 术语大小写漂移 / 变体 | 自动替换为 canonical | 术语表驱动 |

**为什么大量规则"只报告"**：`proves→indicates` 之外，`utilize`、`play a role`、`more and more` 这类替换
几乎都要同时调整主谓、语序或整句重心；机械替换会造出
`As deep learning, increasingly researchers use…` 这种新错误。挑战要求"改得对，而不是被换一种说法掩盖"，
所以这些交给 Agent，并要求在台账里写理由。

## 2. 限定强度阶梯（V5 的判据）

| 强度 | 词 | 规则 |
|---|---|---|
| 断言 | prove, establish, demonstrate, clearly, always | 不得在润色中新增 |
| 强相关 | show, find, indicate, consistent with | 可保留，不可升级 |
| 弱相关 | suggest, appear, tend to, may, might, could | **不得在润色中删除或替换为更强表述** |
| 不确定 | possibly, likely, approximately, partly | 同上 |

改写时唯一安全的移动方向是**从强到弱**（并且要写理由），反向移动即使语法更"利落"也不允许。

## 3. 语域速查

| 语域 | 允许 | 避免 |
|---|---|---|
| 期刊论文 | 被动语态、名词化（适量）、hedge | 第一人称口语、绝对化、宣传词 |
| 学位论文 | 第一人称复数为常见 | 缩写形式、感叹 |
| 基金申请 | 明确的可行性、影响力陈述 | 空洞的 "novel/groundbreaking" |
| 审稿回复 | 直接回应、逐点对应 | 辩解式措辞、模糊承诺 |

## 4. 中译英要点（直译腔三联）

1. **主语重排**：中文"通过……可以……"→ 英文以动作者或方法为主语。
2. **信息重心后置**：中文先因后果，英文常先结论后条件。
3. **连接词降级**：`因此/所以` 不必然对应 `therefore`，多数情况零连接更自然。

## 5. 台账字段

| 字段 | 说明 |
|---|---|
| `sentence` | `S001` 起，与 `findings.json` 同一编号体系 |
| `type` | `grammar / register / hedging / terminology / citation / chinglish / concision / format / meaning` |
| `rule` | 规则号；Agent 语义改写填最贴近的规则号，必要时新增 |
| `before` / `after` | 必须能在原句中精确匹配到 `before`，否则该条被拒 |
| `reason` | **必填**：说明为什么改、以及为什么没有改变原意/强度 |
