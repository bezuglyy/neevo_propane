from __future__ import annotations
from typing import Any
import aiohttp
import base64
from .const import API_URL

class NeevoApiError(Exception):
    pass

class NeevoClient:
    def __init__(self, session: aiohttp.ClientSession, token: str | None = None, username: str | None = None, password: str | None = None) -> None:
        self._session = session
        self._token = token.strip() if token else None
        self._username = username
        self._password = password

    def _build_token(self) -> str:
        if self._token:
            return self._token
        if self._username is None or self._password is None:
            raise NeevoApiError("invalid_auth")
        raw = f"{self._username}:{self._password}".encode("utf-8")
        return base64.b64encode(raw).decode("ascii")

    async def fetch_devices(self) -> list[dict[str, Any]]:
        headers = {
            "Authorization": f"Basic {self._build_token()}",
            "Content-Type": "application/json",
        }
        async with self._session.get(API_URL, headers=headers, timeout=aiohttp.ClientTimeout(total=20)) as resp:
            if resp.status == 401:
                raise NeevoApiError("invalid_auth")
            if resp.status >= 400:
                raise NeevoApiError(f"http_{resp.status}")
            data = await resp.json(content_type=None)
            if not isinstance(data, list):
                raise NeevoApiError("unexpected_payload")
            return data
