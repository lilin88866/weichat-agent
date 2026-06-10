# CI 平台配置

这个目录用于放置不同 CI 平台的流水线配置示例。GitHub Actions 的主配置仍放在 `.github/workflows/ci.yml`，这里补充 Jenkins 和 Zuul，方便接入企业内部 DevOps 平台。

## 目录说明

- `jenkins/`：Jenkins Pipeline 示例。
- `zuul/`：Zuul job 和 project pipeline 示例。
- `windows/`：Windows PowerShell 本地/CI 门禁脚本。

## 门禁原则

CI 默认只运行确定性检查，不真实调用 Qwen/OpenAI：

```bash
python -m compileall app scripts tests
python scripts/validate_strategy_sources.py
python scripts/validate_prompts.py
python scripts/evaluate_article_agent.py
python -m pytest
docker build -t fastapi-demo-agent:ci .
```

Windows PowerShell 等价入口：

```powershell
.\tools\ci\windows\run-local-ci.ps1
```

真实模型评测应使用单独 job，并通过受控 Secret 和人工审批启用。
