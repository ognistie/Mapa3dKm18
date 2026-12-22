# Gera o executavel independente do KM 18. Exige o Visual Studio Build Tools 2022 (MSVC 14.44 e SDK do Windows 11), pois
# as arvores e o clima usam plugins ausentes do UnrealGame.exe pronto. Uso: .\Empacotar.ps1 [-Destino pasta]
param([string]$Destino = "$env:USERPROFILE\Tools\KM18_Pacote", [string]$Unreal = "$env:USERPROFILE\Epic Games\UE_5.9")
$vs = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$msvc = if (Test-Path $vs) { & $vs -products * -latest -requires Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64 -property installationPath }
if (-not $msvc) { Write-Error 'Compilador MSVC 14.44 nao encontrado. Instale o Visual Studio Build Tools 2022 com a carga "Desenvolvimento para desktop com C++".'; exit 2 }
$projeto = Join-Path $PSScriptRoot 'KM18.uproject'
& "$Unreal\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$projeto" -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive "-archivedirectory=$Destino" -nocompileeditor "-unrealexe=$Unreal\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" -nop4 -utf8output -map=/Game/KM18/Maps/KM18
exit $LASTEXITCODE
