param(
    [string]$PythonCommand = "python",
    [switch]$SkipDockerBuild
)

$ErrorActionPreference = "Stop"

Write-Host "Using Python command: $PythonCommand"
& $PythonCommand --version

if (-not (Test-Path ".venv")) {
    & $PythonCommand -m venv .venv
}

$VenvPython = Join-Path ".venv" "Scripts\python.exe"

& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r requirements.txt

& $VenvPython -m compileall app scripts tests
& $VenvPython scripts/validate_strategy_sources.py
& $VenvPython scripts/validate_prompts.py
& $VenvPython scripts/evaluate_article_agent.py
& $VenvPython -m pytest

if (-not $SkipDockerBuild) {
    $DockerCommand = Get-Command docker -ErrorAction SilentlyContinue
    if ($DockerCommand) {
        docker build -t fastapi-demo-agent:ci .
    }
    else {
        Write-Host "Docker is not available; skipping image build."
    }
}
