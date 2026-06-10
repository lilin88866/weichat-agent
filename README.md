# 微信公众号 AI 文章 Agent

一个基于 FastAPI + LangChain + LangServe + MongoDB 的最小可用文章草稿 Agent。当前版本只做“自动生成草稿 + 人工复制发布”，不会自动发布到微信公众号。

模型配置：

- 主写作：Qwen-Max
- 审核：Qwen-Max
- 分类/摘要：Qwen-Max
- 向量检索：OpenAI `text-embedding-3-small`
- 公众号：李林3229

## 项目结构

```text
.
├── .github
│   └── workflows
│       └── ci.yml
├── app
│   ├── api
│   │   └── articles.py
│   ├── agents
│   │   └── article_agent.py
│   ├── chains
│   │   ├── article_draft.py
│   │   └── image_rewrite.py
│   ├── core
│   │   └── config.py
│   ├── db
│   │   └── mongodb.py
│   ├── prompts
│   │   ├── article_draft.md
│   │   └── image_rewrite_prompt.md
│   ├── schemas
│   │   └── article.py
│   ├── services
│   │   ├── image_extraction.py
│   │   └── vector_search.py
│   ├── skills
│   │   └── agent_skills.md
│   ├── strategy
│   │   ├── content_sources.json
│   │   ├── monthly_topic_plan.md
│   │   └── weekly_explanation_plan.md
│   └── main.py
├── docs
│   └── cicd-agent-plan.md
├── docker-compose.yml
├── Dockerfile
├── evals
│   └── article_cases.jsonl
├── install.bat
├── install.ps1
├── install.sh
├── scripts
│   ├── evaluate_article_agent.py
│   ├── validate_prompts.py
│   └── validate_strategy_sources.py
├── tests
│   ├── test_api_smoke.py
│   ├── test_article_agent.py
│   ├── test_prompts.py
│   └── test_strategy_sources.py
├── tools
│   ├── README.md
│   ├── ci
│   │   ├── windows
│   │   │   └── run-local-ci.ps1
│   │   ├── jenkins
│   │   │   ├── Jenkinsfile
│   │   │   └── Jenkinsfile.windows
│   │   └── zuul
│   │       ├── playbooks
│   │       ├── zuul.yaml
│   │       └── zuul-windows.yaml
│   ├── docker
│   │   └── compose.local.example.yml
│   ├── helm
│   │   └── wechat-agent
│   │       ├── Chart.yaml
│   │       ├── values.yaml
│   │       └── templates
│   ├── install
│   │   ├── install.py
│   │   ├── install.sh
│   │   └── install.ps1
│   └── k8s
│       └── app-all-in-one.yaml
├── requirements.txt
└── .env.example
```

## 一键安装：Linux / Windows / macOS

本项目代码本身同时支持 Linux、Windows 和 macOS。推荐优先使用 `tools/install` 下的一键安装脚本。

一键安装会自动完成：

1. 检查 Python 3.11+。
2. 从 `.env.example` 创建 `.env`。
3. 创建 `.venv`。
4. 安装 `requirements.txt`。
5. 尝试用 Docker Compose 启动 MongoDB。

脚本不会自动安装 Python、Docker Desktop、kubectl 或 helm；这些系统级工具需要提前安装。

### Linux / macOS 一键安装

```bash
cd fastapi-demo
bash install.sh
```

如果 Python 命令不是 `python3`：

```bash
PYTHON_CMD=python bash install.sh
```

安装后顺便跑本地门禁：

```bash
bash install.sh --with-ci-checks
```

跳过 Docker MongoDB：

```bash
bash install.sh --skip-docker
```

### Windows PowerShell 一键安装

```powershell
cd fastapi-demo
.\install.ps1
```

如果 Python 命令是 `py`：

```powershell
.\install.ps1 -PythonCommand py
```

安装后顺便跑本地门禁：

```powershell
.\install.ps1 -WithCiChecks
```

跳过 Docker MongoDB：

```powershell
.\install.ps1 -SkipDocker
```

如果 PowerShell 禁止执行脚本，可以先执行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 手动准备：Linux / Windows / macOS

如果不使用一键安装，三种系统也可以手动完成：

1. 安装 Python 3.11+。
2. 创建 Python 虚拟环境 `.venv`。
3. 执行 `pip install -r requirements.txt`。
4. 使用 Docker Compose 启动 MongoDB。
5. 使用 `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` 启动服务。

### macOS

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python@3.11
brew install --cask docker
```

安装完成后打开 Docker Desktop，等状态变成 `Docker Desktop is running`。

### Linux

Debian / Ubuntu：

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip docker.io docker-compose-plugin
sudo systemctl enable --now docker
```

RHEL / CentOS / Rocky Linux：

```bash
sudo dnf install -y python3 python3-pip docker docker-compose-plugin
sudo systemctl enable --now docker
```

如果当前用户没有 Docker 权限，可以执行：

```bash
sudo usermod -aG docker "$USER"
```

执行后需要重新登录终端。

### Windows

建议使用 PowerShell，并提前安装：

- Python 3.11+：[https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
- Docker Desktop：[https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/)

安装 Python 时勾选 `Add python.exe to PATH`。安装 Docker Desktop 后确认 Docker 正在运行。

### 初始化：Linux

```bash
cd fastapi-demo
cp .env.example .env
docker compose up -d mongodb
```

### 初始化：macOS

```bash
cd fastapi-demo
cp .env.example .env
docker compose up -d mongodb
```

### 初始化：Windows PowerShell

```powershell
cd fastapi-demo
copy .env.example .env
docker compose up -d mongodb
```

如果你不是在当前目录的上一级执行命令，请把 `cd fastapi-demo` 换成你本机项目实际路径，例如：

```bash
cd ~/workspace/fastapi-demo
```

如果系统里 `python` 已经指向 Python 3.11+，可以用 `python` 替代 `python3`。

编辑 `.env`，填入：

```bash
QWEN_API_KEY=你的阿里云百炼或 DashScope API Key
OPENAI_API_KEY=你的 OpenAI API Key
```

## API Key 获取方式

### QWEN_API_KEY

`QWEN_API_KEY` 用于调用 Qwen-Max。

1. 打开阿里云百炼控制台：[https://bailian.console.aliyun.com/](https://bailian.console.aliyun.com/)
2. 登录阿里云账号。
3. 进入模型服务相关页面，找到 API Key 管理入口。
4. 创建新的 API Key。
5. 复制 Key 后填入 `.env`：

```bash
QWEN_API_KEY=你的阿里云百炼APIKey
```

`QWEN_BASE_URL` 保持 `.env.example` 中的默认值即可：

```bash
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
```

### OPENAI_API_KEY

`OPENAI_API_KEY` 用于调用 `text-embedding-3-small`，给历史草稿做向量检索。

1. 打开 OpenAI API Keys 页面：[https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. 登录 OpenAI 账号。
3. 点击 `Create new secret key`。
4. 复制 Key 后填入 `.env`：

```bash
OPENAI_API_KEY=你的OpenAIAPIKey
```

如果暂时没有 OpenAI Key，可以先不填。文章生成仍然可以运行，只是历史相似草稿检索会自动跳过。

Windows 路径示例：

```powershell
cd C:\workspace\fastapi-demo
```

## 启动应用：Linux / Windows / macOS

推荐使用项目启动脚本。它会自动调用 `.venv` 里的 Python 来启动 server，避免误用系统 Python：

```bash
python start_server.py
```

首次运行时，`start_server.py` 会自动执行等价操作：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
docker compose up -d mongodb
```

脚本启动 server 前会检测 `127.0.0.1:27017`。如果 MongoDB 没有运行，会自动执行 `docker compose up -d mongodb` 并等待端口就绪。

Windows PowerShell 同样使用：

```powershell
python start_server.py
```

如果你已经手动激活虚拟环境，也可以直接启动：

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

本机浏览器访问：

- API 文档：[http://localhost:8000/docs](http://localhost:8000/docs)
- 健康检查：[http://localhost:8000/health](http://localhost:8000/health)
- Agent 输入页面：[http://localhost:8000/agent/input](http://localhost:8000/agent/input)
- Agent 结果页面：[http://localhost:8000/agent/result](http://localhost:8000/agent/result)
- Agent 历史记录：[http://localhost:8000/agent/history](http://localhost:8000/agent/history)

图片能力：

- 在输入页面填写“来源 URL”后，可以点击“从来源 URL 获取图片”，系统会尝试从网页 `<img>` 标签里提取图片链接。
- 生成草稿时如果没有真实图片链接，结果区会根据“封面图提示词”生成一张本地 SVG 封面图预览。
- 图片提取接口也可以在 API 文档里查看：`POST /agent/images/extract`。

## CI/CD 与本地门禁

本项目提供一套不依赖真实模型调用的确定性检查，适合本地开发和 PR 中运行。CI 配置在 `.github/workflows/ci.yml`，会安装 Python 3.11、安装依赖、编译 Python 模块、校验策略文件、校验 prompt、运行 smoke eval、运行 pytest，并检查 Docker 镜像能否构建。

```bash
python -m compileall app scripts tests
python scripts/validate_strategy_sources.py
python scripts/validate_prompts.py
python scripts/evaluate_article_agent.py
python -m pytest
docker build -t fastapi-demo-agent:local .
```

如果使用项目虚拟环境，可以执行：

```bash
.venv/bin/python -m compileall app scripts tests
.venv/bin/python scripts/validate_strategy_sources.py
.venv/bin/python scripts/validate_prompts.py
.venv/bin/python scripts/evaluate_article_agent.py
.venv/bin/python -m pytest
```

### 测试覆盖范围

- `tests/test_api_smoke.py`：验证 FastAPI 根路由和核心 Agent 路由是否注册。
- `tests/test_article_agent.py`：验证请求 schema、策略来源选择、图片 URL 格式化、富文本引用清理、prompt hash 和栏目完整性检查。
- `tests/test_prompts.py`：验证文章 prompt 和图片改写 prompt 能加载并正常 format。
- `tests/test_strategy_sources.py`：验证 `app/strategy/content_sources.json` 和 `app/strategy/agent_official_docs.json` 可以解析、必填字段完整、URL 合法。

### 校验脚本

- `scripts/validate_strategy_sources.py`：检查策略 JSON 必填字段、URL、优先级、官方文档扩展字段和重复 URL。
- `scripts/validate_prompts.py`：检查 prompt 模板变量、LangChain format、核心规则片段，以及正文中不能出现冲突的引用编号规则。
- `scripts/evaluate_article_agent.py`：使用 `evals/article_cases.jsonl` 做规则型 smoke eval，默认 mock 模式，不调用 Qwen/OpenAI。

CI 默认不真实调用 Qwen/OpenAI，避免 PR 检查产生费用或依赖密钥。后续如果要做真实模型评测，需要单独增加模型评测流程和 GitHub Actions Secrets。

`MODEL_DEBUG=true` 时，Agent 会把 prompt hash、输入主题、匹配来源、图片数量、模型输出长度和栏目完整性写入 `logs/model_debug/`。该目录默认不会提交到 Git。

## Docker 启动

初始化 `.env` 后，可以直接启动应用和 MongoDB：

```bash
cp .env.example .env
docker compose up --build
```

应用会监听 [http://localhost:8000](http://localhost:8000)，健康检查接口是 `/health`。

如果需要本地调试日志等环境覆盖配置，可以叠加 `tools/docker/compose.local.example.yml`：

```bash
docker compose -f docker-compose.yml -f tools/docker/compose.local.example.yml up --build
```

DevOps 环境部署相关配置集中放在 `tools/`：

- `tools/docker/`：Docker Compose 覆盖配置。
- `tools/k8s/`：原生 Kubernetes YAML 示例。
- `tools/helm/`：Helm chart 示例，适合后续维护 dev、staging、prod 环境差异。
- `tools/ci/`：Windows PowerShell、Jenkins、Zuul 等 CI 平台配置示例。

Kubernetes 示例配置放在 `tools/k8s/app-all-in-one.yaml`。使用前需要替换镜像地址和 Secret 占位值，不要把真实 API Key 提交到 Git。

Windows 本机或 Windows CI 节点可以使用：

```powershell
.\tools\ci\windows\run-local-ci.ps1
```

Windows Jenkins agent 使用 `tools/ci/jenkins/Jenkinsfile.windows`，Windows Zuul node 使用 `tools/ci/zuul/zuul-windows.yaml`。K8s 和 Helm 在 Windows 上同样通过 `kubectl`、`helm` 命令执行，前提是这些客户端已经加入 `PATH` 并配置好 kubeconfig。

## Linux / Windows / macOS 常见问题

如果 `docker compose up -d mongodb` 提示 Docker 未启动：

- macOS / Windows：先打开 Docker Desktop。
- Linux：确认 Docker 服务正在运行。

Linux 上如果提示 Docker 权限不足，确认当前用户已经加入 `docker` 组，或者临时使用：

```bash
sudo docker compose up -d mongodb
```

如果 `python3 -m venv .venv` 报错，确认 Python 版本：

```bash
python3 --version
```

建议使用 Python 3.11 或更高版本。

Windows 可以检查：

```powershell
py --version
python --version
```

如果 `uvicorn` 命令找不到，优先使用：

```bash
python start_server.py
```

或者确认已经激活虚拟环境：

```bash
source .venv/bin/activate
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
```

如果你已经激活虚拟环境，也可以用下面的方式启动：

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

如果启动时报 `ModuleNotFoundError: No module named 'langserve'`，说明当前 Python 环境没有安装项目依赖。先确认已经激活虚拟环境，再重新安装：

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

缺少 `langserve` 时，基础 API 仍可启动，但 `/langserve/article-draft` 路由不会注册。

如果 `27017` 端口被占用，说明本机可能已经有 MongoDB 在运行。可以先查看：

```bash
lsof -i :27017
```

Linux 如果没有 `lsof`，可以使用：

```bash
ss -lntp | grep 27017
```

Windows 可以使用：

```powershell
netstat -ano | findstr 27017
```

## 接口

- `GET /health`
- `POST /agent/articles/draft`
- `GET /agent/articles/drafts`
- `GET /agent/articles/drafts/{draft_id}`
- `POST /agent/images/extract`
- `POST /langserve/article-draft/invoke`

## 生成公众号草稿

```bash
curl -X POST http://localhost:8000/agent/articles/draft \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "AI 编程助手如何改变普通人的学习方式",
    "sources": [
      {
        "title": "今日头条科技榜中的 AI 编程工具热点",
        "url": "https://example.com/toutiao-ai-topic",
        "discovery_method": "用户从今日头条科技榜手动整理",
        "summary": "多款 AI 编程工具受到关注，普通用户开始用自然语言完成代码生成和学习辅助。"
      }
    ],
    "manual_notes": "请写成科普教学风格，适合公众号李林3229发布。",
    "save_to_db": true
  }'
```

响应里会包含：

- 标题候选
- 公众号摘要
- 正文文本
- 封面图提示词
- 标签
- 来源链接
- 风险提示
- 历史相似草稿

## LangServe 调用

```bash
curl -X POST http://localhost:8000/langserve/article-draft/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "account_name": "李林3229",
      "topic": "AI 搜索会如何影响学习",
      "target_audience": "对 AI 和科技知识感兴趣的微信公众号读者",
      "tone": "通俗、科普、教学型、克制营销",
      "manual_notes": "输出可复制到公众号的普通文本。",
      "sources": "来源：今日头条科技榜；摘要：AI 搜索工具热度上升。"
    }
  }'
```
