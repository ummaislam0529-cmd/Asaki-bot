"""Клиент Open API Точка Банка (только чтение: счета, баланс, выписка).

Токен (JWT) выпускается в интернет-банке Точки: «Интеграции и API» →
«Подключить» → выбрать права только на чтение счетов, балансов и выписок.
Токен передаётся через переменную окружения TOCHKA_TOKEN и никогда не
хранится в коде.
"""

import asyncio
import os
import ssl
from datetime import date
from urllib.parse import quote

import httpx

BASE_URL = os.environ.get("TOCHKA_BASE_URL", "https://enter.tochka.com/uapi")
API = "/open-banking/v1.0"


def _ssl_context() -> ssl.SSLContext:
    """Стандартные корневые сертификаты + российский корневой сертификат Минцифры.

    Сертификат enter.tochka.com выдан «Russian Trusted Root CA», которого нет в
    стандартных хранилищах. Скачайте его с https://www.gosuslugi.ru/crt
    (файл russian_trusted_root_ca.cer) и укажите путь в TOCHKA_CA_FILE.
    По умолчанию используется копия из certs/russian_trusted_root_ca.pem.
    """
    import certifi

    ctx = ssl.create_default_context(cafile=certifi.where())
    bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs", "russian_trusted_root_ca.pem")
    extra = os.environ.get("TOCHKA_CA_FILE") or (bundled if os.path.exists(bundled) else None)
    if extra:
        with open(extra, "rb") as f:
            raw = f.read()
        if b"BEGIN CERTIFICATE" in raw:
            ctx.load_verify_locations(cadata=raw.decode("ascii", "ignore"))
        else:  # бинарный DER — так часто скачивается .cer с Госуслуг
            ctx.load_verify_locations(cadata=raw)
    return ctx


class TochkaError(Exception):
    pass


class TochkaClient:
    def __init__(self, token: str):
        self._client = httpx.AsyncClient(
            base_url=BASE_URL,
            headers={"Authorization": f"Bearer {token}"},
            timeout=20,
            verify=_ssl_context(),
        )

    async def _request(self, method: str, path: str, **kwargs) -> dict:
        try:
            resp = await self._client.request(method, API + path, **kwargs)
        except httpx.ConnectError as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise TochkaError(
                    "не доверен сертификат банка — укажите TOCHKA_CA_FILE "
                    "(российский корневой сертификат с gosuslugi.ru/crt)"
                ) from e
            raise TochkaError(f"нет связи с банком: {e.__class__.__name__}") from e
        except httpx.HTTPError as e:
            raise TochkaError(f"нет связи с банком: {e.__class__.__name__}") from e
        if resp.status_code == 401:
            raise TochkaError("токен недействителен или истёк (401)")
        if resp.status_code == 403:
            raise TochkaError("у токена нет прав на это действие (403)")
        if resp.status_code >= 400:
            raise TochkaError(f"ошибка банка {resp.status_code}: {resp.text[:200]}")
        return resp.json()

    @staticmethod
    def _acc(account_id: str) -> str:
        # accountId имеет вид «номер_счёта/БИК», слэш остаётся частью пути
        return quote(account_id, safe="/")

    async def accounts(self) -> list[dict]:
        data = await self._request("GET", "/accounts")
        return data.get("Data", {}).get("Account", [])

    async def balance(self, account_id: str) -> dict | None:
        data = await self._request("GET", f"/accounts/{self._acc(account_id)}/balances")
        balances = data.get("Data", {}).get("Balance", [])
        # Предпочитаем текущий доступный остаток
        for kind in ("Expected", "ClosingAvailable", "OpeningAvailable"):
            for b in balances:
                if b.get("type") == kind:
                    return b
        return balances[0] if balances else None

    async def statement(self, account_id: str, start: date, end: date) -> list[dict]:
        body = {
            "Data": {
                "Statement": {
                    "accountId": account_id,
                    "startDateTime": start.isoformat(),
                    "endDateTime": end.isoformat(),
                }
            }
        }
        created = await self._request("POST", "/statements", json=body)
        st = created.get("Data", {}).get("Statement", {})
        if isinstance(st, list):
            st = st[0] if st else {}
        statement_id = st.get("statementId")
        if not statement_id:
            raise TochkaError("банк не вернул номер выписки")

        # Выписка формируется асинхронно — ждём готовности
        path = f"/accounts/{self._acc(account_id)}/statements/{statement_id}"
        for _ in range(15):
            data = await self._request("GET", path)
            items = data.get("Data", {}).get("Statement", [])
            if isinstance(items, dict):
                items = [items]
            if items and items[0].get("status") == "Ready":
                return items[0].get("Transaction", []) or []
            if items and items[0].get("status") == "Error":
                raise TochkaError("банк не смог сформировать выписку")
            await asyncio.sleep(2)
        raise TochkaError("выписка не успела сформироваться, попробуйте ещё раз")

    async def close(self):
        await self._client.aclose()


def money(amount) -> str:
    try:
        value = float(amount)
    except (TypeError, ValueError):
        return str(amount)
    return f"{value:,.2f}".replace(",", " ").replace(".", ",") + " ₽"
