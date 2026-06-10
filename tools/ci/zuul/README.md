# Zuul CI

`zuul.yaml` 和 `playbooks/ci.yaml` 是 Linux Zuul 配置示例，`zuul-windows.yaml` 和 `playbooks/ci-windows.yaml` 是 Windows Zuul node 示例。它们用于把当前工程接入 Zuul 的 `check` 和 `gate` pipeline。

## 文件说明

- `zuul.yaml`：定义 `fastapi-demo-agent-ci` job，并把它挂到 `check` 和 `gate`。
- `playbooks/ci.yaml`：Ansible playbook，执行 Python 依赖安装、compileall、策略校验、prompt 校验、smoke eval、pytest，以及可选 Docker build。
- `zuul-windows.yaml`：定义 `fastapi-demo-agent-ci-windows` job，用于 Windows node。
- `playbooks/ci-windows.yaml`：通过 `win_shell` 执行 PowerShell 门禁脚本，并检查 kubectl/helm 客户端。

## 使用方式

根据公司 Zuul tenant 约定，把 `tools/ci/zuul/zuul.yaml` 的内容合并到项目根目录 `.zuul.yaml` 或 tenant config 中。

Windows node 使用 `tools/ci/zuul/zuul-windows.yaml`。Windows node 需要安装：

- Python 3.11+
- PowerShell
- 可选：Docker Desktop 或 Docker Engine
- 可选：kubectl、helm

CI 默认不调用真实 Qwen/OpenAI。真实模型评测建议拆成独立 Zuul job，并通过受控 secret 和人工审批启用。
