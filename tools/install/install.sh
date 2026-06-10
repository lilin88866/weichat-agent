#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

cd "${PROJECT_ROOT}"

PYTHON_CMD="${PYTHON_CMD:-python3}"

if ! command -v "${PYTHON_CMD}" >/dev/null 2>&1; then
  echo "Python command not found: ${PYTHON_CMD}"
  echo "Install Python 3.11+ first, or set PYTHON_CMD=/path/to/python."
  exit 1
fi

"${PYTHON_CMD}" tools/install/install.py "$@"
