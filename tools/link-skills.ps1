# Windows: .claude\skills как копия .agents\skills.
# Симлинки на Windows требуют режима разработчика или прав администратора, поэтому делаем копию.
# После изменения скиллов в .agents\skills запусти скрипт снова: копия сама не обновляется.
# git покажет .claude/skills как измененный: не коммить это изменение.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $root ".agents\skills"
$target = Join-Path $root ".claude\skills"
if (Test-Path $target) { Remove-Item -Recurse -Force $target }
Copy-Item -Recurse $source $target
Write-Host "Готово: .claude\skills - копия .agents\skills"
Get-ChildItem $target -Directory | ForEach-Object { Write-Host "  $($_.Name)" }
