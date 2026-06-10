# Kubernetes 环境配置

这个目录用于放置原生 Kubernetes YAML 示例。

## 文件说明

- `app-all-in-one.yaml`：一个最小可运行示例，包含 Namespace、ConfigMap、Secret 示例、应用 Deployment、应用 Service、MongoDB Deployment 和 MongoDB Service。

## 使用方式

先构建并推送镜像：

```bash
docker build -t your-registry/wechat-ai-article-agent:latest .
docker push your-registry/wechat-ai-article-agent:latest
```

修改 `app-all-in-one.yaml` 中的镜像地址和 Secret 占位值后应用：

```bash
kubectl apply -f tools/k8s/app-all-in-one.yaml
```

Windows PowerShell 中命令相同：

```powershell
kubectl apply -f tools/k8s/app-all-in-one.yaml
```

Windows 前置要求：

- Docker Desktop，并启用 Kubernetes；或配置好远端 Kubernetes 集群的 kubeconfig。
- `kubectl` 可执行文件已加入 `PATH`。

注意：示例 Secret 只用于说明字段结构，不要把真实 API Key 提交到 Git。
