---
name: nature-polishing
description: Polish, translate, or shorten existing Chinese or English academic prose within its established argument and evidence. Use for 论文润色、同论证学术改写、SCI语言编辑、Results压缩、去防御性啰嗦; NEVER merge polishing with de-AI-fication (use academic-humanizer for English/bilingual academic de-AI, lieflat-less-ai-tone for strict Chinese whitelist cleanup, humanizer-zh for general Chinese prose, nature-writing for argument restructuring, and nature-paper-format for layout-only work).
---

# Academic Polishing — 学术润色与保真改写

对已有中英文学术文本做语言润色、去防御性啰嗦、翻译或同论证压缩。**由当前已授权宿主直接完成**（仅当用户明确要求跨 Agent 润色或第二视角时，按 `../nature-shared/core/model-collaboration.md` 经 Orca 协作），不再强制走多文件预读链，也不套用机械词数配额或标点禁令。**润色与去 AI 痕迹严格分家、禁止在本技能内合并执行。**

## 按任务直达参考（按需读取，勿预读全库）

| 任务需求 | 直接读取对应参考 | 处理原则 |
|---|---|---|
| 普通中英文学术润色、翻译、同论证压缩 | 无需加载额外参考；若用户要求极简改稿，仅直接输出干净正文 | 保持科学事实、数字、分母、单位、引文、因果强度、语气修饰与段落逻辑不变；不添加无依据的 `may`/`可能` 等防御性限定词 |
| 修复“不是……而是……”、反复自我辩护或实验日志体 | [anti-defensive-writing/guide.md](references/anti-defensive-writing/guide.md) | 区分真科学边界与纯修辞防御；只清理无效防御，保留真实局限与反证 |
| 独立去 AI 痕迹 / AI 降重 | 不在本技能内合并执行 | 润色与去 AI 痕迹必须分步解耦：英文/双语 SCI 学术去 AI 痕迹交 `academic-humanizer`，中文严格白名单最小手术交 `lieflat-less-ai-tone`，中文通用 31 类表达去模板化交 `humanizer-zh` |
| 中文润色防误改（避免过度口语化/乱改并列与连词） | [zh-ai-tone-myths.md](references/zh-ai-tone-myths.md) | 保留正常被动句、专有名词重复、三项并列与 `然而/因此/此外` 等正式连接 |
| 整篇 Results 压缩或正/附材料分配 | `../nature-shared/core/main-text-discipline.md` | 仅在涉全稿或 Results 删减分配时加载 |
| 跨多轮改稿一致性检查或期刊硬性规格 | `../nature-shared/core/consistency-sweep.md`、`../nature-shared/journal-formats/<journal>.md` | 仅当涉及多章节术语/单位/数值一致性或特定 Nature 系期刊约束时按需读取 |
| LaTeX 浮动体与版面调整 | 转交 `nature-paper-format`（其会按需复用 `references/latex-layout.md`） | 排版任务不做语义润色 |

## 边界与交付纪律

1. **禁止机械教条**：不强制“每句 ≤30 词”或“禁止 <10 词短句”，不默认禁用破折号，不把合理科学表达（如 `demonstrate`/`enables`）一刀切判为错误。
2. **区分改写边界**：仅改语言与句式衔接；若发现必须改核心主张、调整段落论证顺序或重构证据链，明确提示并转入 `nature-writing`，不越权改写科学结论。
3. **默认输出干净正文**：对粘贴段落做直接润色时，直接交付干净可贴用的学术文本，不在正文前后夹带术语表、轴标签、审计代码或过程话术（除非用户明确要求列出修改说明）。
4. **保真与溯源**：若编辑磁盘上的版本化稿件，改前核对原文并在完成后对照原句抽检数字、引用和因果强度未漂移。
