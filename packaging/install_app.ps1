param(
    [string]$ExeName = "AirtableImageEmbedder.exe",
    [string]$Version = "0.1.0"
)

$ErrorActionPreference = "Stop"

$appName = "Airtable Image Embedder"
$appFolderName = "AirtableImageEmbedder"
$installRoot = Join-Path $env:LOCALAPPDATA "Programs\$appFolderName"
$startMenuDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
$desktopShortcut = Join-Path ([Environment]::GetFolderPath("Desktop")) "$appName.lnk"
$startMenuShortcut = Join-Path $startMenuDir "$appName.lnk"
$uninstallShortcut = Join-Path $startMenuDir "Uninstall $appName.lnk"
$sourceExe = Join-Path $PSScriptRoot $ExeName
$targetExe = Join-Path $installRoot $ExeName
$uninstallScript = Join-Path $installRoot "Uninstall-AirtableImageEmbedder.ps1"
$registryKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$appFolderName"

if (-not (Test-Path $sourceExe)) {
    throw "Installer payload missing executable: $sourceExe"
}

New-Item -ItemType Directory -Path $installRoot -Force | Out-Null
Copy-Item -LiteralPath $sourceExe -Destination $targetExe -Force
Set-Content -Path (Join-Path $installRoot "VERSION.txt") -Value $Version -Encoding UTF8

$uninstallContent = @"
`$ErrorActionPreference = "Stop"
`$installRoot = Join-Path `$env:LOCALAPPDATA "Programs\$appFolderName"
`$desktopShortcut = Join-Path ([Environment]::GetFolderPath("Desktop")) "$appName.lnk"
`$startMenuDir = Join-Path `$env:APPDATA "Microsoft\Windows\Start Menu\Programs"
`$startMenuShortcut = Join-Path `$startMenuDir "$appName.lnk"
`$uninstallShortcut = Join-Path `$startMenuDir "Uninstall $appName.lnk"
`$registryKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$appFolderName"

Remove-Item -LiteralPath `$desktopShortcut -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath `$startMenuShortcut -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath `$uninstallShortcut -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath `$installRoot -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath `$registryKey -Recurse -Force -ErrorAction SilentlyContinue
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.MessageBox]::Show("$appName has been removed.", "$appName")
"@
Set-Content -Path $uninstallScript -Value $uninstallContent -Encoding UTF8

$wsh = New-Object -ComObject WScript.Shell

$shortcut = $wsh.CreateShortcut($desktopShortcut)
$shortcut.TargetPath = $targetExe
$shortcut.WorkingDirectory = $installRoot
$shortcut.IconLocation = $targetExe
$shortcut.Save()

$shortcut = $wsh.CreateShortcut($startMenuShortcut)
$shortcut.TargetPath = $targetExe
$shortcut.WorkingDirectory = $installRoot
$shortcut.IconLocation = $targetExe
$shortcut.Save()

$shortcut = $wsh.CreateShortcut($uninstallShortcut)
$shortcut.TargetPath = "powershell.exe"
$shortcut.Arguments = "-ExecutionPolicy Bypass -NoProfile -File `"$uninstallScript`""
$shortcut.WorkingDirectory = $installRoot
$shortcut.IconLocation = "shell32.dll,131"
$shortcut.Save()

New-Item -Path $registryKey -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "DisplayName" -PropertyType String -Value $appName -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "DisplayVersion" -PropertyType String -Value $Version -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "Publisher" -PropertyType String -Value "OpenAI Codex" -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "DisplayIcon" -PropertyType String -Value $targetExe -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "InstallLocation" -PropertyType String -Value $installRoot -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "UninstallString" -PropertyType String -Value "powershell.exe -ExecutionPolicy Bypass -NoProfile -File `"$uninstallScript`"" -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "NoModify" -PropertyType DWord -Value 1 -Force | Out-Null
New-ItemProperty -Path $registryKey -Name "NoRepair" -PropertyType DWord -Value 1 -Force | Out-Null

Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.MessageBox]::Show(
    "$appName $Version has been installed.`r`n`r`nLocation: $installRoot",
    "$appName"
) | Out-Null
