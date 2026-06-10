# Docker 环境配置

这个目录用于放置 Docker Compose 覆盖配置。根目录的 `Dockerfile` 和 `docker-compose.yml` 保持为最小本地运行入口；这里的文件用于本地容器调试、测试环境或 CI/CD 环境扩展。

## 文件说明

- `compose.local.example.yml`：本地或测试环境的 Docker Compose 覆盖配置示例。

## Docker Compose 示例

```bash
docker compose -f docker-compose.yml -f tools/docker/compose.local.example.yml up --build
```
