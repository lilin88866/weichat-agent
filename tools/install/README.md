# 一键安装

这个目录提供 Linux、macOS、Windows 的一键安装入口。安装脚本会完成：

- 检查 Python 3.11+。
- 从 `.env.example` 创建 `.env`。
- 创建 `.venv`。
- 安装 `requirements.txt`。
- 尝试用 Docker Compose 启动 MongoDB。
- 可选运行本地确定性 CI 门禁。

脚本不会自动安装 Python、Docker Desktop、kubectl 或 helm；这些系统级工具需要提前安装。

项目根目录也提供了更短的快捷入口：

- Linux / macOS：`bash install.sh`
- Windows PowerShell：`.\install.ps1`
- Windows CMD：`install.bat`

## Linux / macOS

```bash
./tools/install/install.sh
```

如果 Python 命令不是 `python3`：

```bash
PYTHON_CMD=python ./tools/install/install.sh
```

跳过 Docker MongoDB：

```bash
./tools/install/install.sh --skip-docker
```

安装后顺便跑本地门禁：

```bash
./tools/install/install.sh --with-ci-checks
```

## Windows PowerShell

```powershell
.\tools\install\install.ps1
```

如果 Python 命令是 `py`：

```powershell
.\tools\install\install.ps1 -PythonCommand py
```

跳过 Docker MongoDB：

```powershell
.\tools\install\install.ps1 -SkipDocker
```

安装后顺便跑本地门禁：

```powershell
.\tools\install\install.ps1 -WithCiChecks
```

如果 PowerShell 禁止执行脚本：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 安装后启动

Linux / macOS：

```bash
source .venv/bin/activate
python start_server.py
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
python start_server.py
```
