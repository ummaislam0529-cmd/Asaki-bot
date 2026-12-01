# Запуск бота АСАКИ. Останавливает старую копию (после подтверждения) и запускает новую.
Set-Location $PSScriptRoot
$main = "main." + [char]0x0440 + [char]0x0443   # имя файла main.ру
function Find-Python {
    foreach ($c in @(@("py","-3"), @("python"))) {
        $exe = $c[0]; $args_ = @($c | Select-Object -Skip 1)
        $cmd = Get-Command $exe -ErrorAction SilentlyContinue
        if ($cmd) {
            if ($cmd.Source -like "*WindowsApps*") { continue }   # заглушка Microsoft Store
            & $exe @args_ -c "import sys" 2>$null
            if ($LASTEXITCODE -eq 0) { return ,$c }
        }
    }
    return $null
}
$Py = Find-Python
if (-not $Py) {
    Write-Host "Python не найден. Установите его с python.org/downloads (галочка 'Add python.exe to PATH') и запустите снова." -ForegroundColor Red
    Read-Host "Enter — выход"; exit 1
}
$PyExe = $Py[0]; $PyArgs = @($Py | Select-Object -Skip 1)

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
& $PyExe @PyArgs $main
Read-Host "Бот остановлен. Enter — закрыть"
