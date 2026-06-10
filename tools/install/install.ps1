param(
    [string]$PythonCommand = "python",
    [switch]$SkipDocker,
    [switch]$WithCiChecks
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Resolve-Path (Join-Path $ScriptDir "..\..")
Set-Location $ProjectRoot

$ArgsList = @("tools/install/install.py")

if ($SkipDocker) {
    $ArgsList += "--skip-docker"
}

if ($WithCiChecks) {
    $ArgsList += "--with-ci-checks"
}

& $PythonCommand @ArgsList
