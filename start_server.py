import os
import socket
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENV_DIR = PROJECT_ROOT / ".venv"
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"
ENV_FILE = PROJECT_ROOT / ".env"
ENV_EXAMPLE_FILE = PROJECT_ROOT / ".env.example"
MONGODB_HOST = os.getenv("MONGODB_HOST", "127.0.0.1")
MONGODB_PORT = int(os.getenv("MONGODB_PORT", "27017"))


def get_venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def get_python_launcher() -> str:
    if os.name == "nt":
        return "python"
    return "python3"


def run_command(command: list[str]) -> None:
    print(f"$ {' '.join(command)}")
    subprocess.check_call(command, cwd=PROJECT_ROOT)


def is_tcp_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def ensure_venv() -> Path:
    venv_python = get_venv_python()
    if not venv_python.exists():
        print("未找到项目虚拟环境 .venv，正在自动创建...")
        run_command([get_python_launcher(), "-m", "venv", str(VENV_DIR)])
    return venv_python


def install_dependencies(venv_python: Path) -> None:
    print("正在确认虚拟环境依赖...")
    run_command([str(venv_python), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
    run_command([str(venv_python), "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)])


def ensure_mongodb() -> bool:
    if is_tcp_port_open(MONGODB_HOST, MONGODB_PORT):
        print(f"MongoDB 已就绪：{MONGODB_HOST}:{MONGODB_PORT}")
        return True

    print("未检测到 MongoDB，正在通过 Docker Compose 启动 mongodb 服务...")
    try:
        run_command(["docker", "compose", "up", "-d", "mongodb"])
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("MongoDB 启动失败：请确认 Docker 已安装并正在运行。")
        print("也可以手动执行：docker compose up -d mongodb")
        return False

    for _ in range(30):
        if is_tcp_port_open(MONGODB_HOST, MONGODB_PORT):
            print(f"MongoDB 已就绪：{MONGODB_HOST}:{MONGODB_PORT}")
            return True
        time.sleep(1)

    print(f"MongoDB 未在 30 秒内就绪：{MONGODB_HOST}:{MONGODB_PORT}")
    print("请检查 Docker Desktop / Docker 服务，或确认 27017 端口没有被占用。")
    return False


def ensure_env_file() -> None:
    if ENV_FILE.exists():
        return
    if ENV_EXAMPLE_FILE.exists():
        ENV_FILE.write_text(ENV_EXAMPLE_FILE.read_text(encoding="utf-8"), encoding="utf-8")
        print("未找到 .env，已从 .env.example 创建。请在 .env 中填入真实 API Key。")
    else:
        print("未找到 .env.example，请手动创建 .env。")


def main() -> int:
    ensure_env_file()
    venv_python = ensure_venv()
    install_dependencies(venv_python)
    if not ensure_mongodb():
        return 1

    command = [
        str(venv_python),
        "-m",
        "uvicorn",
        "app.main:app",
        "--reload",
        "--reload-dir",
        str(PROJECT_ROOT),
        "--reload-include",
        "*.py",
        "--reload-include",
        ".env",
        "--reload-exclude",
        ".venv/*",
        "--reload-exclude",
        "__pycache__/*",
        "--host",
        "0.0.0.0",
        "--port",
        "8000",
    ]
    return subprocess.call(command, cwd=PROJECT_ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
