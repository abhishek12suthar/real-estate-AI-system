from __future__ import annotations

from typing import Any, Dict, Optional

import httpx


class ComoCRMClient:
    """Thin async wrapper around Como CRM's REST API."""

    def __init__(self, base_url: str, api_key: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=self.timeout)

    async def _request(
        self,
        method: str,
        path: str,
        json: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = await self._client.request(method, url, headers=headers, json=json)
        response.raise_for_status()
        return response.json()

    async def upsert_lead(self, lead_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create or update a lead/contact record."""

        return await self._request("POST", "/api/leads/upsert", json=lead_payload)

    async def log_interaction(self, interaction_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Record conversational events for compliance and analytics."""

        return await self._request("POST", "/api/interactions", json=interaction_payload)

    async def aclose(self) -> None:
        await self._client.aclose()

