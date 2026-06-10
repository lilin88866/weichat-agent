# DevOps 环境部署配置

`tools/` 用于集中管理当前工程的 DevOps 环境部署配置。根目录保留最小运行入口，`tools/` 下按部署技术拆分，方便后续 CI/CD、测试环境、预发布环境和生产环境继续扩展。

## 目录说明

- `docker/`：Docker Compose 覆盖配置、本地容器环境配置。
- `k8s/`：原生 Kubernetes YAML 示例。
- `helm/`：Helm Chart 示例，适合后续按环境维护 `values-dev.yaml`、`values-staging.yaml`、`values-prod.yaml`。
- `ci/`：Jenkins、Zuul 等 CI 平台配置示例。
- `install/`：Linux、macOS、Windows 一键安装脚本。

## 使用建议

- 本地开发优先使用根目录 `docker-compose.yml`。
- 首次安装优先使用 `tools/install`。
- 本地容器调试可叠加 `tools/docker/compose.local.example.yml`。
- 简单 K8s 验证可使用 `tools/k8s/app-all-in-one.yaml`。
- 环境差异较多时，优先使用 `tools/helm/wechat-agent` 管理模板和值文件。
- 企业内部流水线可参考 `tools/ci/jenkins` 或 `tools/ci/zuul`。
- Windows 本机或 Windows CI 节点可使用 `tools/ci/windows/run-local-ci.ps1`。
