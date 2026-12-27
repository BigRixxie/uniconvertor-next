# Installs, checks and removes the program. It changes PATH of the user, so it
# runs only on machines of CI. Usage: test_installer.ps1 SETUP.exe PORTABLE.zip
param([string]$Setup, [string]$Portable)
$ErrorActionPreference = 'Stop'
if (-not $env:CI) { throw 'Run it in CI only' }
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$dir = "$env:LOCALAPPDATA\Programs\UniConvertor Next"
$key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\UniConvertorNext'
$link = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\UniConvertor Next.lnk"

function Get-UserPath {
    (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
}
function Assert($Condition, $Message) { if (-not $Condition) { throw $Message } }
function Invoke-Check($App) {
    python "$repo\packaging\check_app.py" $App
    Assert ($LASTEXITCODE -eq 0) "check of $App failed"
}
function Install-App {
    $process = Start-Process $Setup '/S' -Wait -PassThru
    Assert ($process.ExitCode -eq 0) "installer returned $($process.ExitCode)"
}

$before = Get-UserPath
Install-App
Assert (Test-Path "$dir\uniconvertor.exe") 'program is not installed'
Assert (Test-Path $link) 'no shortcut'
Assert ((Get-ItemProperty $key).DisplayName -eq 'UniConvertor Next') 'not in the list of programs'
Assert ((Get-UserPath).Split(';') -contains $dir) 'not in PATH'
foreach ($name in 'LICENSE.txt', 'THIRD-PARTY.txt', 'README.txt', 'licenses') {
    Assert (Test-Path "$dir\$name") "$name is missing"
}
Invoke-Check "$dir\uniconvertor.exe"

# the second installation replaces the first one, PATH has no duplicates
Set-Content "$dir\my file.txt" 'made by the user'
Install-App
Assert (@((Get-UserPath).Split(';') | Where-Object { $_ -eq $dir }).Count -eq 1) 'PATH has duplicates'
Invoke-Check "$dir\uniconvertor.exe"

Start-Process "$dir\uninstall.exe" '/S' -Wait
for ($i = 0; $i -lt 60 -and (Test-Path $key); $i++) { Start-Sleep 1 }
Assert (-not (Test-Path $key)) 'still in the list of programs'
Assert (-not (Test-Path $link)) 'the shortcut is left'
Assert ((Get-UserPath) -eq $before) 'PATH is not restored'
$left = @(Get-ChildItem $dir -Recurse -Force | ForEach-Object Name)
Assert (($left -join ',') -eq 'my file.txt') "left after removal: $left"

$portableDir = Join-Path $env:RUNNER_TEMP 'portable version'
Expand-Archive $Portable $portableDir
Invoke-Check (Get-ChildItem $portableDir -Recurse -Filter uniconvertor.exe).FullName
Assert ((Get-UserPath) -eq $before) 'the portable version changed PATH'
Write-Output 'Installed, updated and removed; the portable version works'
