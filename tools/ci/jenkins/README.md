# Jenkins Pipeline

`Jenkinsfile` 是 Linux Jenkins agent 的 Declarative Pipeline 示例，`Jenkinsfile.windows` 是 Windows Jenkins agent 示例。两者覆盖当前项目的基础质量门禁：

- 安装 Python 依赖。
- 编译 `app/`、`scripts/`、`tests/`。
- 校验策略 JSON 和 prompt。
- 运行规则型 Agent smoke eval。
- 运行 pytest。
- 如果 Jenkins agent 有 Docker，则构建应用镜像。

## 使用方式

在 Jenkins Pipeline job 中把 Script Path 指向：

```text
tools/ci/jenkins/Jenkinsfile
```

Windows Jenkins agent 使用：

```text
tools/ci/jenkins/Jenkinsfile.windows
```

Windows agent 需要安装：

- Python 3.11+
- PowerShell
- 可选：Docker Desktop 或 Docker Engine
- 可选：kubectl、helm

CI 默认不调用真实 Qwen/OpenAI。真实模型评测建议拆成独立 Jenkins job，并通过 Jenkins Credentials 注入密钥。
