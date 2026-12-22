# Copia da engine instalada o conteudo da Epic que nao pode ser publicado neste repositorio.
param([string]$Unreal = "$env:USERPROFILE\Epic Games\UE_5.9")
$c = Join-Path $PSScriptRoot 'Content'; $t = Join-Path $Unreal 'Templates'
if (-not (Test-Path $t)) { throw "Unreal 5.9 nao encontrado em $Unreal. Informe -Unreal." }
foreach ($n in 'Characters', 'Input', 'LevelPrototyping') { if (-not (Test-Path "$c\$n")) { Copy-Item "$t\TemplateResources\High\$n\Content" "$c\$n" -Recurse; "copiado $n" } else { "ja existe $n" } }
if (-not (Test-Path "$c\ThirdPerson")) { Copy-Item "$t\TP_ThirdPersonBP\Content\ThirdPerson" "$c\ThirdPerson" -Recurse; 'copiado ThirdPerson' } else { 'ja existe ThirdPerson' }
