# 外部模型调用与写作交接

在已选择的分工确实需要外部模型时使用；普通写作可直接由当前宿主完成。
调用脚本为本技能下的 `scripts/model_bridge.py`，不新增公开技能或运行时守护进程。
默认配置位于 `~/.config/research-agent/models.json`；也可显式传 `--config`。

## 配置与连接

从 [配置示例](model-bridge.example.json) 建立自己的本地配置。模型名留空时不执行，
先用 `providers` 查看配置中的提供方名称，再用 `models --provider <实际名称>`
查询实际 ID，填写所需角色。`gateway` 只是示例名，本机也可能使用 `cpa`。
不要依据偏好标签
假定接口提供 Gemini 4、Astra 或任何指定型号。服务列出模型不等于生成已成功。

默认用 `api_key_env` 引用已设置的环境变量；已有本机 CPA 时也可沿用
`cpa_config_file` 引用现有 YAML，两种方式只选一种。CPA 方式复用已安装的
PyYAML，仅在内存中读取首个客户端密钥，限定回环地址并核对端口；不复制或
修改凭据文件，不将密钥写入提示、日志、输出或仓库。环境变量方式只需标准库。
升级不要求强制迁移已有安全接入。安装技能不会启动 CPA、登录或获得订阅额度。

```powershell
python <skill-dir>/scripts/model_bridge.py providers
python <skill-dir>/scripts/model_bridge.py models --provider gateway
python <skill-dir>/scripts/model_bridge.py call --role writer --instruction-file task.md --evidence evidence.md --evidence outline.md --output writing_runs/paragraph_01
```

在真实 shell 中把 `<skill-dir>` 换成已安装技能目录；路径有空格时加引号。
第二行的 `gateway` 换成 `providers` 实际返回的名称。
指令和证据文件应为 UTF-8 文本。PDF、Word、表格先用原有读取工具取得相关原文、
数值和定位，再组成该次需要的材料；API 收到实际文件内容，不能只给本机路径。
`--output` 选择项目内新的两级目录，已有目录会在发请求前被拒绝，保护原稿。

## Research Agent 的自动接续

1. 从当前任务和已有授权确定角色与范围。`writer` 用于 Gemini 拟投稿写作，
   `idea_peer` 用于开放讨论；`story` / `plan_peer` 仅在有高价值问题时显式调用，
   不默认消耗 Claude。Astra/Codex 若为当前宿主，直接承担自己的工作，不再调用自身 API。
2. 准备一次必要的作者请求和证据，执行一次 `call`。返回 `AWAITING_HOST_REVIEW`
   代表已有候选文本，当前 Research Agent 必须继续读取 `response.md` 并核对输入，
   不向用户把这个中间状态当成最终交付，也不要求用户手工搬运模型返回稿。
   写作任务按下方交接要求准备；若返回的是具体证据冲突而非正文，协调者先处理
   该问题，不把诊断文字作为稿件交付。
3. Codex/当前协调者核对数字、引用支持、范围、因果、确定程度和重要遗漏。
   请求/返回型号不一致时说明实际记录，不能冒充指定型号。模型自报身份与核验均非
   独立证明。保留自然表达，不做第二轮全篇防御性重写。
4. 无实质问题时，在原任务授权内用相应文档工具保存干净正文；如需 Word/PDF，
   沿用既有文档生成和版面检查。核对理由和调用记录留在该次目录，正文不混入过程。
   实质事实问题需广泛重写时，最多再做一次明确修正的 writer 调用，使用新的输出目录；
   仍有关键科学分歧则报告分歧，由作者决定，不进入无限审稿循环。

每次 `call` 只发一次生成 HTTP 请求，无隐式 Claude、重试、备用模型或投票。
配置中的输出 token 请求上限可被 `--max-output-tokens` 覆盖；它是传给服务的参数，
不是价格或账户剩余额度。CPA 自身可能有重试，不能把桥接次数称为上游实际调用次数。
429、连接超时、空文本、无效响应和截断均显式失败；截断文本保留为
`partial_response.md`，不能作为完成稿。失败后不自动重复消耗额度。

已获授权改用其他型号时，可在原 `call` 命令中加
`--model-override <实际ID> --override-reason "更换原因"`，两项必须一起提供。
这只改变该次请求，不改配置、不自动回退；`result.json` 同时记录配置型号、
请求型号、返回自报型号及更换原因，失败也保留。换型号的权限仍来自当前任务，
不能仅因 CLI 支持就自动跨提供方、调用 Claude 或突破作者选择。

`usage` 保留提供方报告的 token 用量；仅在响应明确提供时记录
`reported_reasoning_tokens`，否则为未知。另计可见字符数和非空白字符数，
不把它们换算成“真实 token”或推断隐藏思考量。请求的输出 token 上限是传给
服务的参数，是否被遵守及其语义需由该服务证明；`finish_reason`、文本完整性、
任务字数要求分别检查。用量超出请求值不自动等同截断，也不证明其原因是思考。

## 写作材料交接

写作交接的内容要求见[共享协作规则](../../nature-shared/core/model-collaboration.md#现有连接交接与额度)。
把本次适用的写作指导放进 `--instruction-file`，研究事实和来源放进 `--evidence`。
外部模型不会继承协调者已读的本机技能。`request.md` 是实际发送内容，可据此
核验所需主线、段落任务、已选指导和证据是否送达，不能用本机文件路径代替。

## 来源与采用范围

参考实现已检查，以下仅借鉴设计，未复制上游代码或安装整套工作流：

- [Trivium](https://github.com/MetaQiu/Trivium/tree/2c89d260b70fb5654ad3c1294c8642b132d11005)：
  `scripts/paper_workflow.py` 的协调者与外部调用分离、文件化材料交接。
  未采用三模型逐段起草、Claude 合稿、投票达成共识及多轮去 AI 味链。
  该固定版本根目录 LICENSE 路径返回 404，不据此假定其代码可再分发。
- [ARIS llm-chat](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/8f493923f28c3f991dcca1287db97aa780d0969b/mcp-servers/llm-chat/server.py)：
  OpenAI-compatible 调用、请求与返回型号分开记录、审查调用不自动重试及空返回检查。
  上游 MIT；本地桥接器独立实现，未采用 MCP 服务、审查投票门槛、自动模型切换或日志框架。
- [CCG-Scholar](https://github.com/xlx777/ccg-scholar)：仅参考其配置化角色分配说明。
  未安装其 wrapper、MCP 集合，也未采用 Claude 正文主笔的默认分工。

借鉴来源和测试通过均不证明本地写作质量优于单模型；用实际任务的证据保真和
作者修改负担判断效果，不以多个模型赞同作为科学可靠性的保证。
