# 一个月系列化选题：AI Agent 工程落地实战

栏目定位：面向工程师、产品经理、技术创业者，持续讲 RAG Agent、代码 Agent、数据分析 Agent、Web Agent 如何从 demo 走向生产系统。

发布节奏建议：每周 3 期，共 4 周，合计 12 期。每期同时产出视频号 60-90 秒口播和公众号订阅号长文。

## 第 1 周：先建立“Agent 工程化”认知

### 第 1 期：代码 Agent 不是补全工具了，它正在变成工程队友

方向：代码 Agent

为什么值得做：OpenAI Codex、Claude Code、Cursor Cloud Agents 都在把代码 Agent 从“写几行代码”推进到“读代码库、改多文件、跑测试、开 PR”的工程队友形态。

视频号角度：用 60 秒讲清代码 Agent 和传统 Copilot 的区别。

订阅号角度：展开讲代码 Agent 进入真实研发流程后，开发者的工作如何从写代码变成拆任务、审查和验收。

核心观点：真正有价值的代码 Agent，不是补全代码，而是完成一个可 review 的工程闭环。

目标读者：工程师、Tech Lead、研发经理。

优先参考来源：OpenAI Codex、Claude Code、Cursor Blog、GitHub AI Blog。

风险点：不要夸大为替代工程师；必须强调人工 review、测试和权限边界。

### 第 2 期：一个 Agent 产品上线前，必须补齐哪 5 件事

方向：Agent 工程化

为什么值得做：很多 Agent demo 很快能跑，但真正上线会遇到日志、评测、权限、成本、失败兜底等问题。

视频号角度：用 checklist 方式讲上线前五件事。

订阅号角度：拆解 Agent 从 demo 到生产系统需要的最小工程栈。

核心观点：Agent 产品不是 prompt 写好就能上线，生产化能力决定稳定性。

目标读者：产品经理、工程负责人、AI 应用开发者。

优先参考来源：LangChain Blog、LangSmith、OpenAI Agents SDK、MCP。

风险点：避免讲成抽象架构课，要结合真实工程检查项。

### 第 3 期：MCP 为什么重要？它解决的是 Agent 接工具的问题

方向：Agent 基础设施

为什么值得做：MCP 正在成为 Agent 连接外部工具、文档、GitHub、Linear 等系统的重要标准。

视频号角度：用一个例子讲“没有 MCP 的 Agent”和“有 MCP 的 Agent”差别。

订阅号角度：说明 MCP 在企业 Agent 落地中的位置、适合场景和风险边界。

核心观点：Agent 真正有用，不只是会聊天，而是能安全地连接工具和上下文。

目标读者：后端工程师、平台工程团队、AI 工具负责人。

优先参考来源：Model Context Protocol、OpenAI Codex customization、Anthropic MCP 相关内容。

风险点：不要把 MCP 讲成万能协议，要强调权限、审计和安全。

## 第 2 周：RAG Agent 工程落地

### 第 4 期：RAG Agent 不是接个向量库就完了

方向：RAG Agent

为什么值得做：企业知识库问答是最常见的 Agent 场景，但很多失败都来自文档清洗、权限、召回、重排和评测没做好。

视频号角度：讲 RAG 最容易被低估的 5 个环节。

订阅号角度：给出企业 RAG Agent 的最小生产架构。

核心观点：向量库只是 RAG 的一部分，真正难的是数据、权限和质量闭环。

目标读者：AI 应用开发者、企业知识库负责人、产品经理。

优先参考来源：LlamaIndex Blog、Pinecone Learn、Milvus Blog、LangChain Blog。

风险点：不要只讲概念，要落到工程步骤。

### 第 5 期：企业知识库问答为什么容易胡说

方向：RAG Agent

为什么值得做：幻觉是 RAG Agent 上线最常见的问题，适合做科普和工程复盘。

视频号角度：用 3 个原因解释为什么“接了知识库还会胡说”。

订阅号角度：展开讲召回失败、上下文污染、引用不完整、模型过度补全等问题。

核心观点：RAG 的幻觉不只来自模型，也来自检索和上下文组织。

目标读者：工程师、知识库产品经理、技术管理者。

优先参考来源：LlamaIndex Blog、Pinecone Learn、Milvus Blog。

风险点：不要承诺完全消灭幻觉，只能降低风险。

### 第 6 期：RAG Agent 上线前，先想清楚文档权限

方向：RAG Agent

为什么值得做：权限是企业知识库场景最容易被忽视但风险最高的问题。

视频号角度：讲一个“员工问到了不该看的文档”的风险场景。

订阅号角度：说明文档级权限、用户级权限、检索过滤和审计日志如何设计。

核心观点：RAG Agent 的安全边界必须从数据层开始设计。

目标读者：企业应用负责人、后端工程师、安全团队。

优先参考来源：LlamaIndex Blog、LangChain Blog、MCP。

风险点：避免给出不完整的安全方案，要提示需要结合企业权限系统。

## 第 3 周：代码 Agent 工程落地

### 第 7 期：长时间运行的代码 Agent，最适合先做哪些任务

方向：代码 Agent

为什么值得做：Cursor、Codex、Claude Code 都在发展长时间运行和云端 Agent，但团队需要知道哪些任务适合先交给 Agent。

视频号角度：讲 5 类适合先交给 Agent 的任务。

订阅号角度：展开任务分级：低风险可验证任务、中风险重构任务、高风险核心业务任务。

核心观点：Agent 越自主，任务边界和验收标准越重要。

目标读者：工程师、Tech Lead、研发管理者。

优先参考来源：Cursor Blog、OpenAI Codex、Claude Code。

风险点：不要建议把支付、权限、安全等核心链路直接交给 Agent。

### 第 8 期：代码 Agent 做 Code Review，哪些问题真的能发现

方向：代码 Agent

为什么值得做：Code Review 是代码 Agent 最容易落地的团队场景之一，因为结果可人工复核。

视频号角度：讲 Agent Review 最适合发现的 4 类问题。

订阅号角度：比较 Agent Review 和人工 Review 的边界，给出团队接入建议。

核心观点：Agent Review 适合做第一道筛查，但不能替代业务判断。

目标读者：工程师、Tech Lead、平台工程团队。

优先参考来源：OpenAI Codex best practices、GitHub AI Blog、Anthropic Claude Code。

风险点：强调误报和漏报都存在，不要把它当最终审批。

### 第 9 期：代码 Agent 真正上线，难点不是模型，而是治理

方向：代码 Agent 治理

为什么值得做：企业部署代码 Agent 时，权限、日志、审计、成本、测试门禁比模型选择更关键。

视频号角度：讲代码 Agent 进入团队后必须有的 5 个治理点。

订阅号角度：输出代码 Agent 工程化治理清单。

核心观点：买工具只是开始，真正难的是让 Agent 在团队流程里安全稳定地工作。

目标读者：研发管理者、DevOps、平台工程负责人。

优先参考来源：GitHub AI Blog、OpenAI Codex customization、LangSmith tracing。

风险点：不要过度承诺全自动开发，要强调审批和可审计。

## 第 4 周：数据分析 Agent 与 Web Agent

### 第 10 期：数据分析 Agent 最大风险不是 SQL 写错，而是口径错

方向：数据分析 Agent

为什么值得做：自然语言查数很吸引人，但业务口径、权限和数据质量才是上线难点。

视频号角度：用一个“同一个指标查出两个结果”的场景开头。

订阅号角度：讲数据分析 Agent 需要的数据字典、指标口径、权限和结果解释。

核心观点：数据 Agent 要先管住口径，再谈自动分析。

目标读者：数据分析师、BI 团队、产品经理、数据平台工程师。

优先参考来源：LangChain Blog、LlamaIndex Blog、Hugging Face Blog。

风险点：避免给出未经验证的数据结论，要强调人工确认。

### 第 11 期：Web Agent 能做什么？从自动填表到后台运营自动化

方向：Web Agent

为什么值得做：Web Agent 很容易被理解，因为它能操作网页，但真实落地会遇到登录、验证码、页面变化和权限问题。

视频号角度：讲 Web Agent 适合做的 4 类工作。

订阅号角度：拆解 Web Agent 的可行边界和失败场景。

核心观点：Web Agent 最适合做低风险、重复性、可回滚的网页流程。

目标读者：运营团队、自动化工程师、后台系统负责人。

优先参考来源：GitHub Trending TypeScript、Hugging Face Blog、MCP。

风险点：不要鼓励绕过验证码、风控或平台限制。

### 第 12 期：AI Agent 工程化路线图：从 demo 到生产系统

方向：系列总结

为什么值得做：作为一个月系列收官，总结 RAG、代码、数据、Web Agent 的共性工程能力。

视频号角度：用路线图方式总结 Agent 上线需要补齐的能力。

订阅号角度：整理成可收藏的 Agent 工程化 checklist。

核心观点：不同 Agent 场景不同，但生产化能力高度相似：上下文、工具、权限、评测、观测、人工确认。

目标读者：所有关注 Agent 落地的人。

优先参考来源：OpenAI、Anthropic、LangChain、Cursor、GitHub AI Blog、MCP。

风险点：避免总结得太泛，要提供可执行检查清单。
