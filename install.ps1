param(
    [string]$PythonCommand = "python",
    [switch]$SkipDocker,
    [switch]$WithCiChecks
)

$ArgsList = @()

if ($PythonCommand) {
    $ArgsList += "-PythonCommand"
    $ArgsList += $PythonCommand
}

if ($SkipDocker) {
    $ArgsList += "-SkipDocker"
}

if ($WithCiChecks) {
    $ArgsList += "-WithCiChecks"
}

& .\tools\install\install.ps1 @ArgsList
