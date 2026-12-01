# Запуск бота АСАКИ. Останавливает старую копию (после подтверждения) и запускает новую.
Set-Location $PSScriptRoot
$main = "main." + [char]0x0440 + [char]0x0443   # имя файла main.ру

foreach ($n in "BOT_TOKEN","TOCHKA_TOKEN","ADMIN_IDS") {
    $v = [Environment]::GetEnvironmentVariable($n, "User")
    if ($v) { Set-Item "env:$n" $v }
}
if (-not $env:BOT_TOKEN) { Write-Host "BOT_TOKEN не задан — сначала запустите setup.bat" -ForegroundColor Red; Read-Host "Enter — выход"; exit 1 }

$old = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like "*main.*" -and $_.ProcessId -ne $PID }
if ($old) {
    Write-Host "Найден уже запущенный бот (PID: $($old.ProcessId -join ', '))." -ForegroundColor Yellow
    if ((Read-Host "Остановить его? (y/n)") -eq "y") { $old | ForEach-Object { Stop-Process -Id $_.ProcessId -Force } ; Start-Sleep 2 }
}

if (-not $env:ADMIN_IDS) { Write-Host "ADMIN_IDS не задан: напишите боту /myid, затем снова setup.bat и впишите число." -ForegroundColor Yellow }
Write-Host "Запускаю бота... (Ctrl+C — остановить)" -ForegroundColor Cyan
python $main
Read-Host "Бот остановлен. Enter — закрыть"
