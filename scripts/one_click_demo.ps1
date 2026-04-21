$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$demoScript = Join-Path $repoRoot "scripts\one_click_demo.py"

Write-Host "[INFO] Running one-click demo script..."
python "$demoScript"
if ($LASTEXITCODE -ne 0) {
    throw "Demo script failed with exit code $LASTEXITCODE"
}
