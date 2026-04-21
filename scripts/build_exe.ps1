param(
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$specPath = Join-Path $repoRoot "packaging\AirtableImageEmbedder.spec"

function Resolve-PyInstallerCommand {
    $commands = @(
        "pyinstaller.exe",
        (Join-Path $env:APPDATA "Python\Python314\Scripts\pyinstaller.exe"),
        (Join-Path $env:APPDATA "Python\Python313\Scripts\pyinstaller.exe"),
        (Join-Path $env:APPDATA "Python\Python312\Scripts\pyinstaller.exe")
    )

    foreach ($candidate in $commands) {
        if ([string]::IsNullOrWhiteSpace($candidate)) {
            continue
        }
        if ($candidate -eq "pyinstaller.exe") {
            $command = Get-Command $candidate -ErrorAction SilentlyContinue
            if ($command) {
                return $command.Source
            }
            continue
        }
        if (Test-Path $candidate) {
            return $candidate
        }
    }

    throw "PyInstaller was not found. Run: python -m pip install -e .[dev]"
}

if ($Clean) {
    $buildDir = Join-Path $repoRoot "build"
    $distDir = Join-Path $repoRoot "dist"
    if (Test-Path $buildDir) {
        Remove-Item $buildDir -Recurse -Force
    }
    if (Test-Path $distDir) {
        Remove-Item $distDir -Recurse -Force
    }
}

Push-Location $repoRoot
try {
    $pyInstaller = Resolve-PyInstallerCommand
    & $pyInstaller --noconfirm $specPath
    Write-Host ""
    Write-Host "Build finished:" -ForegroundColor Green
    Write-Host "dist\AirtableImageEmbedder.exe"
}
finally {
    Pop-Location
}
