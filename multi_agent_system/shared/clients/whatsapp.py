from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any, Dict, Optional

import httpx


class WhatsAppWebhookValidator:
    """Validates Meta / WhatsApp webhook callbacks."""

    def __init__(self, verify_token: Optional[str], app_secret: Optional[str] = None) -> None:
        self.verify_token = verify_token or ""
        self.app_secret = app_secret

    def verify_token_challenge(self, token: str, challenge: str) -> str:
        if token != self.verify_token:
            raise ValueError("Invalid verify token provided by Meta.")
        return challenge

    def verify_signature(self, signature: str, payload: bytes) -> None:
        if not self.app_secret:
            return
        expected = hmac.new(
            self.app_secret.encode("utf-8"),
            msg=payload,
            digestmod=hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(expected, signature.replace("sha256=", "")):
            raise ValueError("Invalid WhatsApp signature.")


class WhatsAppBusinessClient:
    """Minimal wrapper for the Meta WhatsApp Business Cloud API."""

    def __init__(
        self,
        phone_number_id: str,
        access_token: str,
        base_url: str = "https://graph.facebook.com/v20.0",
    ) -> None:
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=10.0)

    async def send_text_message(self, to: str, text: str, message_id: Optional[str] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text},
        }
        if message_id:
            payload["context"] = {"message_id": message_id}
        response = await self._client.post(url, headers=headers, content=json.dumps(payload))
        response.raise_for_status()
        return response.json()

    async def aclose(self) -> None:
        await self._client.aclose()

