from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
VENV_DIR = PROJECT_ROOT / ".venv"
ENV_FILE = PROJECT_ROOT / ".env"
ENV_EXAMPLE_FILE = PROJECT_ROOT / ".env.example"
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"


def venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess:
    print(f"$ {' '.join(command)}")
    return subprocess.run(command, cwd=PROJECT_ROOT, check=check)


def ensure_python_version() -> None:
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11+ is required.")
    print(f"Python OK: {sys.version.split()[0]}")


def ensure_env_file() -> None:
    if ENV_FILE.exists():
        print(".env already exists.")
        return
    if not ENV_EXAMPLE_FILE.exists():
        raise RuntimeError(".env.example not found; cannot create .env.")
    ENV_FILE.write_text(ENV_EXAMPLE_FILE.read_text(encoding="utf-8"), encoding="utf-8")
    print("Created .env from .env.example. Fill API keys before generating articles.")


def ensure_venv() -> Path:
    python_path = venv_python()
    if python_path.exists():
        print(".venv already exists.")
        return python_path
    run([sys.executable, "-m", "venv", str(VENV_DIR)])
    return python_path


def install_dependencies(python_path: Path) -> None:
    run([str(python_path), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
    run([str(python_path), "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)])


def is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def ensure_mongodb(skip_docker: bool) -> None:
    if is_port_open("127.0.0.1", 27017):
        print("MongoDB OK: 127.0.0.1:27017")
        return
    if skip_docker:
        print("Skipped Docker MongoDB startup. Start MongoDB manually before running the app.")
        return
    if shutil.which("docker") is None:
        print("Docker not found. Install Docker Desktop/Engine or start MongoDB manually.")
        return

    result = run(["docker", "compose", "up", "-d", "mongodb"], check=False)
    if result.returncode != 0:
        print("Docker Compose could not start MongoDB. Check Docker Desktop/Engine status.")
        return

    for _ in range(30):
        if is_port_open("127.0.0.1", 27017):
            print("MongoDB OK: 127.0.0.1:27017")
            return
        time.sleep(1)
    print("MongoDB did not become ready within 30 seconds.")


def run_ci_checks(python_path: Path) -> None:
    run([str(python_path), "-m", "compileall", "app", "scripts", "tests"])
    run([str(python_path), "scripts/validate_strategy_sources.py"])
    run([str(python_path), "scripts/validate_prompts.py"])
    run([str(python_path), "scripts/evaluate_article_agent.py"])
    run([str(python_path), "-m", "pytest"])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install fastapi-demo local development environment.")
    parser.add_argument("--skip-docker", action="store_true", help="Do not try to start MongoDB with Docker Compose.")
    parser.add_argument("--with-ci-checks", action="store_true", help="Run deterministic local CI checks after install.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ensure_python_version()
    ensure_env_file()
    python_path = ensure_venv()
    install_dependencies(python_path)
    ensure_mongodb(skip_docker=args.skip_docker)
    if args.with_ci_checks:
        run_ci_checks(python_path)

    print("\nInstall completed.")
    print("Next steps:")
    if os.name == "nt":
        print(r"  .\.venv\Scripts\Activate.ps1")
    else:
        print("  source .venv/bin/activate")
    print("  python start_server.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
