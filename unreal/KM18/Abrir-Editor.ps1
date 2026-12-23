# Abre o projeto no Unreal 5.9. Com -Automacao, roda sem janela e ativa o canal local de Scripts/send.py.
param([switch]$Automacao, [string]$Extra = "")
$ue = (Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -EA SilentlyContinue).InstalledDirectory
if (-not $ue) { $ue = "$env:USERPROFILE\Epic Games\UE_5.9" }
$proj = Join-Path $PSScriptRoot 'KM18.uproject'
$a = @("`"$proj`"", '-nosplash')
if ($Extra) { $a += $Extra }
if ($Automacao) { $a += "-RenderOffscreen"; $s = (Join-Path $PSScriptRoot 'Scripts/bridge.py') -replace '\\','/'; $a += "-ExecCmds=`"py $s`"" }
Start-Process (Join-Path $ue 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList $a -PassThru | Select-Object Id
