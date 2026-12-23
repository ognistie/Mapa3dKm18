# Abre o KM 18 como jogo, sem o editor. -Roteiro executa a validacao automatica fora da tela e grava capturas e CSV em Saved.
param([switch]$Roteiro, [int]$Largura = 1920, [int]$Altura = 1080)
$ue = (Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -EA SilentlyContinue).InstalledDirectory
if (-not $ue) { $ue = "$env:USERPROFILE\Epic Games\UE_5.9" }
$a = @("`"$(Join-Path $PSScriptRoot 'KM18.uproject')`"", '-game', '-nosplash', '-DisablePlugins=PythonScriptPlugin', "-ResX=$Largura", "-ResY=$Altura")
if ($Roteiro) { $a += '-RenderOffscreen', '-Roteiro', '-ForceRes', '-windowed' } else { $a += '-fullscreen' }
Start-Process (Join-Path $ue 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList $a -PassThru | Select-Object Id
