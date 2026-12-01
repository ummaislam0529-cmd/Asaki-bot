# Настройка бота АСАКИ: зависимости и токены.
# Токены вводятся здесь и сохраняются в переменных окружения пользователя Windows.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "== Установка зависимостей ==" -ForegroundColor Cyan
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
& $PyExe @PyArgs -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Не удалось установить зависимости (ошибка pip выше)." -ForegroundColor Red; Read-Host "Enter — выход"; exit 1 }

function Read-Secret($prompt) {
    $s = Read-Host -AsSecureString $prompt
    $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
    try { return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
}

function Save($name, $value) {
    if ($value) {
        [Environment]::SetEnvironmentVariable($name, $value.Trim(), "User")
        Write-Host "  $name сохранён" -ForegroundColor Green
    } else {
        Write-Host "  $name пропущен (оставлено прежнее значение)" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "== Токены (ввод не отображается; Enter без ввода — пропустить) ==" -ForegroundColor Cyan
Save "BOT_TOKEN"    (Read-Secret "Новый токен бота из @BotFather")
Save "TOCHKA_TOKEN" (Read-Secret "Ключ (JWT) из Точка Банка")
Save "ADMIN_IDS"    (Read-Host "Ваш Telegram ID (если не знаете — Enter, узнаете командой /myid)")

Write-Host ""
Write-Host "Готово. Теперь запустите start.bat" -ForegroundColor Green
Read-Host "Enter — закрыть"
