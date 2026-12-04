---
name: research-agent
description: Coordinate common research tasks from question development and literature through methods, analysis, figures, manuscripts and revision. Use for 调用 Research agent and research tasks; select internal skills and model roles without requiring users to choose modules.
---

# Research Agent

从作者当前的问题、材料与已确认决定开始。根据交付物选择技能，读取本次所需的参考。当前宿主可以直接分析、写作、润色和核验。组合任务复用已读材料、已算结果及现有版本，直到交付用户要求的成果。

## 按交付物选择

| 用户要得到什么 | 处理方式 |
|---|---|
| 找方向、领域调研、初始研究框架或论文提纲 | 由当前宿主结合 `nature-literature-kb` / `nature-academic-search` 与 `nature-scientific-insight` 直接完成；已给出观测或数据，要求提出过程假设和区分性观测时用 `nature-research-discovery`。 |
| 判断新意、方法贡献、机制可信度、核心主张或去留 | `nature-scientific-insight`。要求挑毛病时用 `ai-skeptic`，要求有依据的专家视角或资源取舍时用 `nature-decision`。 |
| 比较、拟定或修订研究设计、方法方案、实验与验证 | `nature-method-design`。明确可行的比较、单位、数据、关键假设与判别证据，核心设计变动请作者决定。 |
| 根据已定方案写分析前的研究方法正文，或写论文、学位论文 Methods | [`nature-methods`](../nature-methods/SKILL.md)。先把取样、测量、比较、统计和验证写成可执行的方法正文。分析完成后依据实际记录和同版结果定稿。 |
| 开题报告、项目书或研究计划正文 | 当前宿主沿用作者模板、研究基础及数据条件。分清已取得的结果与拟检验的假设。需要可编辑文件时调用可用文档工具。 |
| 查询本地论文、检索文献、核实引文或获取全文 | 本地原文与范文用 `nature-literature-kb`，跨源查询、元数据和引文核对用 `nature-academic-search`，合法获取全文用 `nature-downloader`。限定 CNS 来源时才用受限检索。定期监测需要用户授权和可用的调度工具。 |
| 单篇精读、翻译或 Paper Card | `nature-reader`。正式系统综述、筛选编码及荟萃分析方案用 `nature-literature-synthesis`。 |
| 分析数据或解释已有结果 | `nature-data-analysis`。先识别用户要求计算还是解释。统计报告用 `nature-statistics`，数据共享和可用性声明用 `nature-data`。 |
| 新写、实质重构其他论文或学位论文章节，或整合全稿 | `nature-writing`。沿用作者认可的章节与论点。涉及 Methods 内容时使用 `nature-methods` 的正文并核对全稿术语一致性。若作者否定主线，先核对科学问题、论据及竞争解释。 |
| 学术语言润色、翻译、同论证压缩或去防御性啰嗦 | `nature-polishing`（仅做语言与衔接润色，不与去 AI 痕迹合并）。只处理给出的范围，合并编辑后对原文核验一次。 |
| 独立去 AI 痕迹 / AI 降重（写作或润色后的单独工序） | 英文/双语 SCI 论文与基金提案用 `academic-humanizer`；中文严格白名单最小手术（绝不顺便润色）用 `lieflat-less-ai-tone`；中文通用 31 类表达去模板化用 `humanizer-zh`。分析作者写作风格并建立可复用档案用 `writing-dna-skill`。 |
| 图件、演示或排版 | 科研图及概念图提示词用 `nature-figure`，参考图偏好筛选可用 `agent-figure-gallery`，Origin 可编辑图用 `editaplot`。从零新做可编辑 PPTX 用 `ppt-master`（保留论文图源并渲染检查）；截图或扫描件恢复为可编辑 PPTX 用 `nature-image2ppt`（两者分工互斥）。稿件排版用 `nature-paper-format`。 |
| 证据审计、清样或返修 | 可复现性用 `nature-evidence-audit`。出版社清样、Author Queries 和返版核对直接进入[清样比对](../nature-evidence-audit/references/production-proof.md)。正式审稿用 `nature-reviewer`，审稿回复与修回信用 `nature-response`。 |
| 复盘已完成任务并决定下一步 | `review-next`，核对真实成果后交付验收判断和下一步建议。 |

## 证据与写作

- 相关科研调研和实质写作优先查已配置的本地文献库，复用已核读的证据。缺最新研究、最近先行工作、反证或关键领域时再补检。知识库不可用时继续读作者材料和可访问原文，如实交代覆盖。
- 选写作范文时优先采用文类、问题和证据匹配的本地 Q1 及以上、NCS 或领域领先论文。把摘要、引言、结果与图件、讨论连起来读，核对作者如何提出问题和建立论证。局部证据回到原文和页、节、图表。先验分区、检索摘要或范文表达无法代替具体证据。多篇原文支撑一个论证时可读[跨文献证据综合](references/source-grounded-synthesis.md)。
- 保存指标含义、分母、样本、时空尺度、版本、缺失值和因果强度，保留反证与未知。批评须定位到实际材料，重要主张变动交作者决定。全稿引文核查绑定最终交付文件，正文与文末双向匹配，清样按清样本身复核。[引文核对](../nature-academic-search/references/workflows/wf2-citation-verification.md)
- 当前阶段所需的查证、修复和交付按既有授权完成，其他阶段按用户目标启动。纯语言编辑直接对照原文。作者要求正式稿时把证据说明放在稿外。

## 工具、协作与接续

- 运行时发现的工具决定可走的路径。无法使用某个私有库、组件或外部服务时，记录受影响的操作，用剩余证据完成可做的部分。证据不足时收窄结论。
- 本机跨模型协作经 Orca，用户明确请求时按[本机协作分工](../nature-shared/core/model-collaboration.md)执行。独立 Codex 会话直接交付可做的工作。Orca 派发的 worker 为叶节点，按已授权范围返回。引用其他模型的工作须有实际调用和可核查的产物。
- 复用项目的权威记录与既有证据。已使用 OpenSpec 或用户明确请求时读[项目工作包](references/openspec-research.md)。实质修改研究代码或分析配置时读[研究代码规范](references/research-code-spec.md)。摘要定稿需要合并已有组分时可用[摘要整合](references/abstract-final-assembly.md)。
- 维护时使用受影响的实际任务、入口与[路由用例](references/copilot-regression.json)。发现成功只验证可见性。科研判断或行文效果需在相应真实任务中观察。

