# Настройка бота АСАКИ: зависимости и токены.
# Токены вводятся здесь и сохраняются в переменных окружения пользователя Windows.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "== Установка зависимостей ==" -ForegroundColor Cyan
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Не удалось установить зависимости. Установлен ли Python?" -ForegroundColor Red; Read-Host "Enter — выход"; exit 1 }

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
