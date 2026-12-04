# 系统边界

## 研究者主导的协作

作者当前优先尝试的科研路径是：阅读与感悟 → 广搜和候选展开 → 深搜筛选 →
最小预实验 → 修订计划与正式实验 → Gemini 写稿、Codex 核对、按图件类型出图。
预实验或正式实验若改变关键判断，回到候选或计划；已有成果可从任意位置接续。
这不是四个公开入口，也不是每次任务必须跑完的阶段链。

| 阶段 | 内部承接 | 当前协作用途与产物 |
|---|---|---|
| Idea discovery | 当前宿主结合 `nature-literature-kb` / `nature-academic-search` / `nature-scientific-insight`；已有环境观测驱动的假设用 `nature-research-discovery` | 展开不同视角与竞争解释，聚类去重形成可检验候选 |
| Method & Plan design | `nature-method-design` 与 `nature-methods` | 明确研究设计、基线对照、验证路线及分析前完整 Methods 方案 |
| Experiment bridge | `nature-data-analysis`，按需证据审计 | 优先 `codex` 主导代码与关键复算（规则清晰的批量清洗可交 `zcode`）；实际输出回流到计划 |
| Paper writing & de-AI | `nature-writing` / `nature-polishing`；独立去 AI 痕迹使用 `academic-humanizer` / `lieflat-less-ai-tone` / `humanizer-zh` | 拟投稿核心正文优先 `antigravity` 主笔，`codex` 核验事实与引文；润色与去 AI 痕迹分步独立执行 |
| Figure production | `nature-figure` | 定量数据图由真实数据与脚本生成；概念图按需使用宿主原生生图能力 |

阶段职责与 Orca 原生跨 Agent 编排边界（含 `codex` / `antigravity` / `zcode`
真实能力定位、净收益派发门槛及防套娃纪律）见
[统一协作分工](../skills/nature-shared/core/model-collaboration.md)。历史 CPA
反代与 `model_bridge.py` 已全面停用归档；HERO 防过度防御原则（仅增加能回答科学
问题或处理已见问题的实验，避免无收益全套扫描）保留于工作流约束中。

面向作者的统一科研入口是 Research Agent。写作、方法设计、润色、独立去 AI 痕迹
与其他技能按交付物由它协调或直接触发；它覆盖选题、文献、方法、数据分析、结果
解释、图件、写作、投稿和返修，允许从任意阶段开始，不默认运行所有阶段。模型分工由
[统一协作规则](../skills/nature-shared/core/model-collaboration.md)约束。

Research Agent 持续负责请求的最终成果。单步或轻量任务由当前宿主直办；需要跨
Agent 视角碰撞或并行分工时，通过本地 Orca 桌面端原生编排协同。未配置多模型或
脱离 Orca 托管会话时，直接由当前宿主完成任务。

你提出当前任务、指定材料和约束。Research Agent 选择一个主要 owner，按需使用
检索、下载、证据审计、格式化等支持能力，在已授权范围内完成工作。
必要的工具调用无需逐步询问；研究问题、实质方法取舍、主张或受保护产物发生
变化时，才把有证据支撑的选项交给作者。

`nature-scientific-insight`（科研洞察与判断）是作者于 2026-10-13 指定的核心技能：独立判断任务由它
负责；发现、设计、结果解释与写作按需复用其标准及已成立的判断。Research Agent
负责当前任务协调，作者保留科学取舍。纯语言编辑和已确认方案的普通执行直接
使用对应技能，核心判断不形成自动阶段链。

它交付研究价值、贡献、解释可信度与下一步科学取舍建议。2026-10-25 按作者要求，
领域图谱、宽泛选题与初步文献梳理可由当前宿主结合 `nature-literature-kb` 与
`nature-academic-search` 完成；从已有环境观测、数据条件或先行研究发展过程
假设及区分性验证时，自动使用 `nature-research-discovery`。路由从任务和材料
推断，无需作者确认学科或技能，同一任务不重复发现。研究方法设计与完整实验计划由
`nature-method-design` 负责，分析前及论文 Methods 正文撰写由 `nature-methods` 负责。
（注：原 `academic-research-suite` 已于 2026-12-04 从活跃分发中移除。）
可以在选题、设计或结果阶段调用，不固定在“读完文献”之后，也不新增平行入口。

```mermaid
flowchart TB
    U[研究者：任务、材料、已确认决定] --> R[Research Agent：选择当前任务 owner]
    R --> S[原文证据综合与现有本地工具]
    S --> T[现有运行时与工具：Codex、脚本、检索、文档]
    T --> A[可审阅产物与实际验证结果]
    A --> U
    C[项目本地上下文与证据] --> R
    A -. 记录项目状态 .-> C
    F[作者认可的改进反馈] --> B[候选分支与针对性评估]
    B -. 通过后维护源码 .-> S
```

## 四类信息分别维护

| 信息 | 存放位置 | 用途 |
|---|---|---|
| 可复用技能与工具 | 本仓库 `skills/`、`scripts/` | Git 版本管理与改进 |
| 科研协作偏好 | 本文及相关 owner | 中文优先、证据边界、修订粒度 |
| 项目事实与已确认决定 | 研究项目已有 `.agent/` 或等效文件 | 跨会话恢复与当前证据定位 |
| 凭据、API 配置、论文库、未公开案例 | 运行环境与研究项目；本仓库外 | 按任务授权使用 |

现有 `.agent/NEXT.md`、`STATE.md` 足以承担恢复入口，不建立第二套项目记忆库。
长期稳定背景、已确认决策与短期工作状态分开；任何记忆都不能替代原文件证据。

## 当前明确保留的科研习惯

- 中文沟通优先，中文与英文论文均可处理；语言润色保持事实和主张强度。
- 从作者指定阶段开始；采用已认可的摘要、大纲和当前正式稿作为相应权威。
- 引用核对回到原文；检索命中和知识库片段只提供候选证据。
- 相关研究、补引用与实质写作默认先使用本地精选论文，已有充分证据直接复用；
  缺少最新、近邻、反证或覆盖时补外部检索。写作范例优先选择问题、文类和证据
  适配的 NCS 与领域 Top 期刊。整篇研究中的构思、设计、方法、分析、图件及
  写作均可按任务学习；重点学习摘要、引言和讨论共同形成的科学叙事，并对照
  结果与图件，把主线、信息顺序和意义展开用于实际稿件。
- 手稿写作需要本地文献时，由 Research Agent 自动执行上下文回读并补读必要范围，
  不要求作者运行检索命令。统一“科研文献库”入口覆盖修复主库、补充、Zotero、专题和有效增量；
  “研究笔记库”和“图件参考库”保留各自证据用途，历史目录名继续作为内部来源标识。具体调用与
  分页约定位于 `nature-literature-kb`；写作 owner 负责读原文、核对证据并继续成稿。
- 对科学对象、分析尺度、对照、指标和因果强度保持精确。
- 先完成可复核的具体工作；正式稿与修改说明分开交付。
- 真实失败驱动技能改进，既有规则执行失误不直接导致更多规则。
- 图形沿用现有 figure owner；数据正确性、可编辑性和渲染可读性分别验证。
- 作者保留科研判断。默认不启动多代理、阶段流水线、日程或自我修改。

## 能力边界与复用

按交付物选择一个主要 owner，已有充分输入时直接进入该任务：

| 交付物 | 主要 owner | 支持边界 |
|---|---|---|
| 研究价值、创新性、方法价值、证据强度、主张选择与研究去留判断 | `nature-scientific-insight` | 复用已有原文与分析；建议改变问题或核心主张交给作者决定 |
| 对 idea、手稿或交付作品提出最强有据反对意见 | `ai-skeptic`（AI怀疑者） | 按需提供质疑、影响和解除条件；不自动增加评审轮次，科学取舍与正式审稿保留原分工 |
| 对生活、学习、投资、职业和跨领域资源选择提供决策建议 | `nature-decision` | 直接应用内置的公开资料蒸馏卡，比较选项、风险与反转条件；保留个人隐私和用户决定权，纯科研判断默认仍由 `nature-scientific-insight` 负责，明确要求名家视角时使用本技能 |
| 从公开语料蒸馏作者或账号的可复用写作 DNA（≥20 篇完整文章） | `writing-dna-skill` | 六层产物（语言/结构/选题/素材/认知/视觉）+ 中英模板；写作前必读全部分层产物和 5 篇相关原文，收尾用 `lieflat-less-ai-tone` 清理 AI 痕迹；PolyForm NC 非商业许可 |
| 论文、学位论文章节与论证重构 | `nature-writing`（Methods 章节与分析前方法正文由 `nature-methods` 承接） | 开题与研究计划由当前宿主沿用作者模板完成（原 `nature-proposal-writer` 已退役） |
| 已有文本的润色、翻译与同论证压缩 | `nature-polishing` | 仅做语言润色与去防御啰嗦，**不与去 AI 痕迹合并**；纯排版由 `nature-paper-format` 负责 |
| 独立去 AI 痕迹（后置工序） | `academic-humanizer` / `lieflat-less-ai-tone` / `humanizer-zh` | 英文/双语学术走 `academic-humanizer`，中文严格白名单走 `lieflat-less-ai-tone`，通用中文走 `humanizer-zh` |
| 投稿图件设计、渲染与审查 | `nature-figure` | 核验数据直接绘制；新计算由 `nature-data-analysis` 完成，同一图只使用一个渲染流程 |
| 系统综述方法与跨论文综合资产 | `nature-literature-synthesis` | 数值执行交给 `nature-data-analysis`，论文正文交给 `nature-writing` |
| 数据执行与已完成结果解释 | `nature-data-analysis` 的计算或结果解释模式 | 只需解释时复用已完成计算 |
| 溯源审计与模拟审稿 | `nature-evidence-audit` 或 `nature-reviewer` | 按所需审查产物选择，不自动串联 |
| 已完成任务的验收与下一步规划 | `review-next` | 按请求核查实际成果并给出验收结论、唯一推荐和可复制指令，等待授权后推进 |

OpenSpec 是已有工作包的记录工具，不是所有任务的入口。科学定义保留在其权威文档，
工作包链接要求与验收，`.agent/` 保存恢复指针。owner 模板只补缺失字段，
不生成第二份任务状态。历史 ARS 与 `model_bridge` 适配已从活跃树退役；默认入口按交付物分工，
不启用完整 ARS 写作流水线，也不新增统一验证 Agent。

2026-10-12 的逐项诊断、完整技能处置清单和修改边界见
[架构重叠审查](architecture_review.md)。

科学发现与外部 AI for Science 建议的核验和选择性优化见
[科学发现审查](scientific_discovery_review.md)；发现、方法与实验设计复用
`nature-research-discovery`、`nature-method-design` 的方法方案与 experiment-plan 模式，不新增自动运行的五层 Agent 链。

## 分发与运行边界

当前仓库提供技能源码、明确的启用清单、共享依赖、显式安装、安装检查与维护测试。
`skills/catalog.json` 决定分发集合，历史参考不因目录存在而启用。
以下仍由原安装或项目提供：技能发现、模型/tool loop、权限、Word/PPT/Origin、
私有知识库及全文获取账户。未绑定库时可使用用户提供的原文与公共检索。
`stage` 只复制到新目录供审阅，不安装、不激活；`install --target` 才执行安装，
且在复制前拒绝全部同名冲突，不改运行配置、不启动服务。

这种分层允许今后更换运行时，但尚未实现跨运行时适配。只有现有运行时在真实
科研任务中出现可复现的缺口时，才考虑抽取新的执行组件。
