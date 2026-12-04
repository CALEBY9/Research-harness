# `nature-polishing` 技能

[English](README_EN.md)

`nature-polishing` 用于润色、翻译或精简已有学术文本，保持既定论证、证据边界和引用意图；输出语言依用户要求。

## 适合用它做什么

- 将中文学术段落翻译为投稿可用英文。
- 精简冗长句子，澄清既定论证与段落之间的衔接。
- 按 Nature / Nature Communications / Nature Machine Intelligence 论文范式调整摘要、引言、结果、讨论或标题。
- 对 NMI 识别独立路由，检查 3,500 词正文、150 词摘要、6 个 display、代码审查与会议论文实质扩展，不再误用旗舰 Nature 数字。
- 对旗舰 Nature、Nature Communications、NMI 及其他 Nature Portfolio 期刊的 Results–Discussion，保留 claim 递进、证据绑定的局部解释和跨结果综合，区分必要回顾与重复论证。
- 对所有 Nature / Nature Portfolio 目标的 Introduction，执行快速问题漏斗、精确 gap、文献张力、问题先行的 novelty 与 Introduction–Results 对齐检查。
- 对所有 Nature / Nature Portfolio 目标的 Abstract，保留一个主发现、1–2 个决定性支撑或边界，只在数字定义或实质支撑核心 claim 时保留，并用有边界的意义句收尾。这三组默认最初来自 NMI 语料归纳，其中 Results–Discussion 又经旗舰 Nature 论文对照加强；它们均非官方规则。
- 区分 research paper 与 methods paper 的写作重点。
- 检查夸张声称、过度因果表达、防御性套话和不自然搭配（独立去 AI 痕迹请使用 `academic-humanizer` 或 `lieflat-less-ai-tone`）。
- 对全文或多轮修改稿执行一致性扫描，定位术语、单位、数值精度和内部声称漂移。
- 对 Results 执行主文必要性审计：区分核心发现、必要支撑与稳健性/异质性/替代推断，分配到主文、图注或 SI；每次新增文字都触发删除或替换检查。

## 方法来源

- 写作策略：学术写作课程笔记中的沙漏结构、读者工作流和章节职责。
- 发表论文模式：精选 Nature 与 Nature Communications 文章的 section moves。
- 短语支持：Academic Phrasebank 中适合学术论文的表达族。

## 典型请求

- “把这段中文结果翻译成 Nature 风格英文，保持克制。”
- “润色 abstract，不要改变事实和引用意图。”
- “这段 introduction 学术表达不够自然且有防御性套话，帮我重构语言衔接。”（若需专门去 AI 痕迹，润色后再交 `academic-humanizer` 或 `lieflat-less-ai-tone`）

## 你需要提供

- 原文、目标章节、论文类型和希望保留的术语。
- 不能改变的事实、数据、引用和专有表达。
- 期望输出：只给改写版，还是给修改说明和风险标记。

## 产出

- 可粘贴的英文改写或中英对照版本。
- 关键修改说明：逻辑重排、语气收敛、术语统一和声称边界。
- 全文一致性风险清单；机械扫描结果逐条回到上下文确认后再修改。
- 主文压缩任务可附结果分配表、删除记录、统计位置记录和 claim repetition map。
- 需要作者确认的事实或引用意图。

## 边界

- 不会替作者新增结果、机制、统计意义或未给出的引用。
- 不会为了更像 Nature 而夸大 novelty、causality 或 generality。
- 新写或改变论证、段落架构与证据使用交给 `nature-writing`；纯排版交给 `nature-paper-format`。

## 相关技能

- `academic-humanizer`：英文/双语学术去 AI 痕迹（独立后置工序，不与润色混跑）。
- `lieflat-less-ai-tone`：中文严格白名单去 AI 痕迹（最小手术，绝不顺便润色）。
- `humanizer-zh`：通用中文去模板化表达。
- `nature-writing`：章节级起草和论证重建。
- `nature-response`：返修回复信和 cover letter 语言。
- `nature-statistics`：统计文本、图注和审稿统计回复。
