# FastAPI Agent CI/CD 能力规划

## 当前判断

`fastapi-demo` 现在是一个本地可运行的 FastAPI + MongoDB + LangChain 文章 Agent，核心入口在 `app/main.py`，生成 API 在 `app/api/articles.py`，Agent 逻辑在 `app/agents/article_agent.py`。

当前已经补齐首批 CI/CD 基础设施：`.github/workflows`、项目测试目录、prompt/JSON 策略校验脚本、离线评测集、镜像构建和部署门禁。

市场趋势上，2026 年 AI Agent CI/CD 的核心已经不只是单元测试，而是把 evals 当成测试门禁：PR 上跑 smoke eval，关键 prompt/agent 变更跑 full eval，并把结果作为 merge gate。LangSmith 官方也给出了 GitHub Actions + 离线评测 + preview/prod deployment 的示例流程：[LangSmith CI/CD pipeline example](https://docs.langchain.com/langsmith/cicd-pipeline-example)。行业文章也强调 agent CI/CD 需要报告 tool calls、retrieval、prompt version、latency、cost、score movement，而不只看最终输出：[Confident AI agent CI/CD comparison](https://www.confident-ai.com/knowledge-base/compare/best-ci-cd-tools-testing-ai-agents-before-production-2026)。

## 建议目标

把这个工程升级成“可在 CI/CD 中稳定演进的微信文章 Agent”：

- 代码改动能自动跑 lint、compile、API smoke test。
- prompt、JSON 策略文件、HTML 输出规则能自动校验。
- Agent 生成质量有小规模离线评测，防止 prompt 改坏。
- 后续可接 GitHub Actions、Docker 镜像和部署环境。
- 生产问题可通过日志、trace、评测记录回溯。

## 推荐分阶段实施

### 第一阶段：基础 CI 门禁

新增最小测试和 GitHub Actions：

- 新增 `tests/`，覆盖 FastAPI 路由、schema、prompt 加载、策略 JSON 解析。
- 新增 `pytest`、`httpx` 或 FastAPI `TestClient` 测试依赖。
- 新增 `.github/workflows/ci.yml`：
  - 安装 Python 3.11。
  - 安装依赖。
  - 运行 `python -m compileall app`。
  - 运行 `pytest`。
  - 校验 JSON：`app/strategy/content_sources.json` 和 `app/strategy/agent_official_docs.json`。

建议先不要在 CI 里真实调用 Qwen/OpenAI，避免费用和密钥问题。第一阶段只做不依赖外部模型的确定性检查。

### 第二阶段：Prompt 和策略文件质量检查

这个项目的大量行为由 prompt 和 JSON 策略驱动，所以要把它们当“代码”检查：

- 新增 `scripts/validate_prompts.py`：
  - 检查 prompt 模板变量是否只包含预期变量。
  - 检查 `article_draft` 和 `image_rewrite` 能被 LangChain 正常 format。
  - 检查正文规则中不能出现冲突要求，例如同时要求正文有 `[1]` 又禁止 `[1]`。
- 新增 `scripts/validate_strategy_sources.py`：
  - 检查每条来源必须有 `name`、`url`、`category`、`topics`、`priority`、`use_for`。
  - 对 `agent_official_docs.json` 额外检查 `official`、`provider`、`demo_priority`、`related_urls`。
- 在 CI 中加入这些脚本。

重点文件：

- `app/prompts/shared/source_policy.md`
- `app/prompts/shared/demo_rules.md`
- `app/strategy/agent_official_docs.json`
- `app/strategy/content_sources.json`

### 第三阶段：Agent 离线评测

新增一个小型 golden dataset，用来测每次 prompt/agent 改动是否退化：

- 新增 `evals/article_cases.jsonl`，包含 5-10 个固定问题，例如：
  - “Agent 是怎么工作的”
  - “RAG Agent 从 demo 到生产系统的坑”
  - “MCP 和普通 API 工具调用区别”
  - “代码 Agent 如何接入 CI/CD”
- 新增 `scripts/evaluate_article_agent.py`，先支持 mock 模式，不真实调用模型。
- 后续再支持真实模型评测，使用环境变量控制：`RUN_LLM_EVALS=true`。
- 评测指标建议先用规则型检查：
  - 是否输出微信 HTML。
  - 正文是否没有 `[1]` 和原始查询信息。
  - 是否包含 VS Code 黑色 demo 块。
  - 是否包含图片解释规则。
  - 来源链接栏目是否完整。
  - 风险提示是否包含人工复核项。

这个阶段先不要追求复杂 LLM-as-judge，先用可解释的规则检查防止明显回归。

### 第四阶段：可观测性和调试日志

市场上的 Agent CI/CD 趋势强调 trace、prompt version、latency、cost 和 run comparison。这个项目可以先做轻量版本：

- 增加 `MODEL_DEBUG` 和 `MODEL_DEBUG_LOG_DIR` 配置。
- 在 `app/chains/article_draft.py` 或 Agent 层记录：
  - prompt 版本 hash。
  - 输入主题。
  - 匹配到的策略来源。
  - 图片 URL 数量。
  - 模型输出长度。
  - 解析后的栏目完整性。
- 日志落到 `logs/model_debug/`，并加入 `.gitignore`。
- 后续可接 LangSmith 或 OpenTelemetry。OpenTelemetry 正成为 Agent 可观测性的通用方向，行业趋势也在强调 OTel-compatible traces。

### 第五阶段：Docker 和部署流水线

当前只有 `docker-compose.yml` 里的 MongoDB，还没有应用镜像。建议增加：

- `Dockerfile`
- `.dockerignore`
- `docker-compose.yml` 增加 `app` 服务。
- 新增 `tools/`，集中放 DevOps 环境部署配置：
  - `tools/docker/compose.local.example.yml`：本地或测试环境 Docker Compose 覆盖配置。
  - `tools/k8s/app-all-in-one.yaml`：Kubernetes 示例清单，包含 ConfigMap、Secret 示例、Deployment、Service 和 MongoDB。
  - `tools/helm/wechat-agent/`：Helm chart 示例，用于后续维护 dev、staging、prod 等环境差异。
  - `tools/ci/windows/`：Windows PowerShell 本地/CI 门禁脚本。
  - `tools/ci/jenkins/`：Linux / Windows Jenkins Pipeline 示例。
  - `tools/ci/zuul/`：Linux / Windows Zuul check/gate job 示例。
- GitHub Actions 增加镜像构建检查。
- 如果未来部署到云上，再加：
  - staging 环境。
  - production 环境。
  - 手动审批发布。
  - 健康检查 `/health`。
  - secrets 从 GitHub Actions Secrets 注入。

### 第六阶段：CI/CD Agent 功能本身

这个工程后续可以新增“CI/CD 内容 Agent”能力，用来生成文章选题和技术解析：

- 新增策略来源：GitHub Actions、GitLab CI、Argo CD、Tekton、Jenkins、LangSmith、OpenTelemetry、Docker、Kubernetes、AWS/GCP/Azure DevOps。
- 新增 prompt 模块：`shared/cicd_rules.md`。
- 文章生成时支持主题：
  - “AI Agent 如何接入 GitHub Actions”
  - “为什么 Agent 需要 eval gate”
  - “Prompt 改动怎么做回归测试”
  - “从本地 FastAPI Agent 到 Docker 部署”

## 推荐架构图

```mermaid
flowchart TD
  dev[Developer] --> pr[PullRequest]
  pr --> ci[GitHubActionsCI]
  ci --> codeChecks[CompileAndUnitTests]
  ci --> promptChecks[PromptAndJSONValidation]
  ci --> smokeEval[SmokeAgentEval]
  smokeEval --> gate[QualityGate]
  gate --> preview[PreviewOrStaging]
  preview --> manualReview[ManualReview]
  manualReview --> prod[Production]
  prod --> observability[LogsTracesEvals]
  observability --> dataset[GoldenDatasetUpdates]
  dataset --> smokeEval
```

## 首批落地建议

先做最小闭环，不要一次上完整平台：

1. 加 `pytest` 和基础测试。
2. 加 prompt/JSON 校验脚本。
3. 加 GitHub Actions CI。
4. 加 5 条 golden eval case 和规则型 smoke eval。
5. 加 Dockerfile。

这样这个项目就会从“本地能跑”升级到“每次改 prompt、策略文件和 Agent 逻辑都有自动门禁”。
