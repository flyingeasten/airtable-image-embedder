param(
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$distDir = Join-Path $repoRoot "dist"
$buildDir = Join-Path $repoRoot "build"
$stagingDir = Join-Path $buildDir "installer-payload"
$sedPath = Join-Path $buildDir "installer.sed"
$exePath = Join-Path $distDir "AirtableImageEmbedder.exe"
$installScript = Join-Path $repoRoot "packaging\install_app.ps1"

function Get-ProjectVersion {
    $match = Select-String -Path (Join-Path $repoRoot "pyproject.toml") -Pattern '^version = "(.+)"$' | Select-Object -First 1
    if (-not $match) {
        throw "Unable to read version from pyproject.toml"
    }
    return $match.Matches[0].Groups[1].Value
}

function New-IExpressSedFile {
    param(
        [string]$TargetName,
        [string]$SourceDir,
        [string]$Version
    )

    @"
[Version]
Class=IEXPRESS
SEDVersion=3
[Options]
PackagePurpose=InstallApp
ShowInstallProgramWindow=0
HideExtractAnimation=1
UseLongFileName=1
InsideCompressed=0
CAB_FixedSize=0
CAB_ResvCodeSigning=0
RebootMode=N
InstallPrompt=%InstallPrompt%
DisplayLicense=%DisplayLicense%
FinishMessage=%FinishMessage%
TargetName=%TargetName%
FriendlyName=%FriendlyName%
AppLaunched=%AppLaunched%
PostInstallCmd=%PostInstallCmd%
AdminQuietInstCmd=%AdminQuietInstCmd%
UserQuietInstCmd=%UserQuietInstCmd%
SourceFiles=SourceFiles
[Strings]
InstallPrompt=
DisplayLicense=
FinishMessage=Airtable Image Embedder $Version setup has completed.
TargetName=$TargetName
FriendlyName=Airtable Image Embedder Setup
AppLaunched=powershell.exe -ExecutionPolicy Bypass -NoProfile -File install_app.ps1 -ExeName AirtableImageEmbedder.exe -Version $Version
PostInstallCmd=<None>
AdminQuietInstCmd=
UserQuietInstCmd=
FILE0="AirtableImageEmbedder.exe"
FILE1="install_app.ps1"
[SourceFiles]
SourceFiles0=$SourceDir
[SourceFiles0]
%FILE0%=
%FILE1%=
"@
}

if ($Clean) {
    if (Test-Path $buildDir) {
        Remove-Item $buildDir -Recurse -Force
    }
    if (Test-Path $distDir) {
        Remove-Item $distDir -Recurse -Force
    }
}

Push-Location $repoRoot
try {
    & (Join-Path $PSScriptRoot "build_exe.ps1")

    if (-not (Test-Path $exePath)) {
        throw "Missing packaged EXE: $exePath"
    }
    if (-not (Test-Path $installScript)) {
        throw "Missing installer script: $installScript"
    }

    New-Item -ItemType Directory -Path $stagingDir -Force | Out-Null
    Copy-Item -LiteralPath $exePath -Destination (Join-Path $stagingDir "AirtableImageEmbedder.exe") -Force
    Copy-Item -LiteralPath $installScript -Destination (Join-Path $stagingDir "install_app.ps1") -Force

    $version = Get-ProjectVersion
    $setupPath = Join-Path $distDir "AirtableImageEmbedder-Setup-$version.exe"
    $sedContent = New-IExpressSedFile -TargetName $setupPath -SourceDir $stagingDir -Version $version
    Set-Content -Path $sedPath -Value $sedContent -Encoding ASCII

    & "$env:WINDIR\System32\iexpress.exe" /N $sedPath

    if (-not (Test-Path $setupPath)) {
        throw "Installer build finished without output: $setupPath"
    }

    Write-Host ""
    Write-Host "Installer finished:" -ForegroundColor Green
    Write-Host $setupPath
}
finally {
    Pop-Location
}
