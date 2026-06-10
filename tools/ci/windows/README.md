# Windows CI / 本地门禁

这个目录提供 Windows PowerShell 入口，用于在 Windows 本机、Windows Jenkins agent 或 Windows Zuul node 上执行和 Linux CI 一致的确定性门禁。

## 本地执行

在 PowerShell 中进入项目根目录：

```powershell
cd C:\path\to\fastapi-demo
.\tools\ci\windows\run-local-ci.ps1
```

如果系统里同时安装多个 Python 版本，可以指定 Python：

```powershell
.\tools\ci\windows\run-local-ci.ps1 -PythonCommand py
```

如果当前 Windows 环境没有 Docker Desktop，跳过镜像构建：

```powershell
.\tools\ci\windows\run-local-ci.ps1 -SkipDockerBuild
```

## 前置要求

- Python 3.11+
- PowerShell 5.1+ 或 PowerShell 7+
- 可选：Docker Desktop
- 可选：kubectl、helm

如果 PowerShell 禁止执行脚本，可以执行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
