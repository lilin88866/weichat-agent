# Helm 环境配置

这个目录用于放置 Helm Chart。当前提供 `wechat-agent` chart，用于把 FastAPI Agent 和可选 MongoDB 部署到 Kubernetes。

## 渲染检查

```bash
helm template wechat-agent tools/helm/wechat-agent
```

Windows PowerShell：

```powershell
helm template wechat-agent tools/helm/wechat-agent
```

## 安装示例

```bash
helm upgrade --install wechat-agent tools/helm/wechat-agent \
  --namespace wechat-agent \
  --create-namespace \
  --set image.repository=your-registry/wechat-ai-article-agent \
  --set image.tag=latest \
  --set secrets.QWEN_API_KEY=replace-me \
  --set secrets.OPENAI_API_KEY=replace-me
```

Windows PowerShell：

```powershell
helm upgrade --install wechat-agent tools/helm/wechat-agent `
  --namespace wechat-agent `
  --create-namespace `
  --set image.repository=your-registry/wechat-ai-article-agent `
  --set image.tag=latest `
  --set secrets.QWEN_API_KEY=replace-me `
  --set secrets.OPENAI_API_KEY=replace-me
```

Windows 前置要求：

- `helm` 已加入 `PATH`。
- `kubectl` 已配置好目标集群 kubeconfig。

生产环境建议使用独立的密钥管理方案，不要把真实 API Key 写入 `values.yaml`。
