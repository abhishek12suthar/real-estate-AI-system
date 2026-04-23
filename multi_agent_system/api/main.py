from __future__ import annotations

import json
from collections import deque
from datetime import datetime
from typing import Any, Deque, Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from multi_agent_system.orchestrator.langgraph_orchestrator import AiraOrchestrator
from multi_agent_system.shared import Settings, get_settings
from multi_agent_system.shared.clients import ComoCRMClient, WhatsAppBusinessClient, WhatsAppWebhookValidator

app = FastAPI(
    title="LLM Orchestrator",
    version="0.1.0",
    description="WhatsApp + Como CRM orchestration layer built on LangChain Deep Agents 2.0",
)


class OrchestratorRequest(BaseModel):
    user_id: str
    message: str
    channel: str = "api"


class OrchestratorResponse(BaseModel):
    bot: Optional[str]
    reply: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    decision: Optional[Dict[str, Any]] = None


@app.on_event("startup")
async def startup_event():
    settings = get_settings()
    app.state.settings = settings
    app.state.orchestrator = AiraOrchestrator(openai_api_key=settings.openai_api_key)
    app.state.event_log = deque(maxlen=50)

    if settings.enable_whatsapp:
        app.state.validator = WhatsAppWebhookValidator(settings.whatsapp_verify_token)
        app.state.whatsapp_client = (
            WhatsAppBusinessClient(
                phone_number_id=settings.whatsapp_phone_number_id,
                access_token=settings.whatsapp_access_token,
                base_url=str(settings.whatsapp_api_base_url),
            )
            if settings.whatsapp_access_token and settings.whatsapp_phone_number_id
            else None
        )
    else:
        app.state.validator = None
        app.state.whatsapp_client = None

    if settings.enable_como_crm:
        app.state.crm_client = (
            ComoCRMClient(
                base_url=str(settings.como_api_base_url),
                api_key=settings.como_api_key,
            )
            if settings.como_api_base_url and settings.como_api_key
            else None
        )
    else:
        app.state.crm_client = None


@app.on_event("shutdown")
async def shutdown_event():
    whatsapp_client: Optional[WhatsAppBusinessClient] = getattr(app.state, "whatsapp_client", None)
    if whatsapp_client:
        await whatsapp_client.aclose()
    crm_client: Optional[ComoCRMClient] = getattr(app.state, "crm_client", None)
    if crm_client:
        await crm_client.aclose()


def get_orchestrator() -> AiraOrchestrator:
    orchestrator: AiraOrchestrator = app.state.orchestrator
    return orchestrator


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/diagnostics/events")
async def recent_events():
    events: Deque[Dict[str, Any]] = app.state.event_log
    return {"items": list(events)}


@app.post("/orchestrator/query", response_model=OrchestratorResponse)
async def invoke_orchestrator(
    payload: OrchestratorRequest,
    orchestrator: AiraOrchestrator = Depends(get_orchestrator),
):
    result = await orchestrator.handle_message(payload.user_id, payload.message, session_id=payload.user_id)
    await _maybe_sync_crm(result)
    _log_event(user_id=payload.user_id, channel=payload.channel, result=result)
    return OrchestratorResponse(**result)


@app.get("/webhooks/whatsapp", response_class=PlainTextResponse)
async def verify_whatsapp(
    hub_mode: str = Query("", alias="hub.mode"),
    hub_challenge: str = Query("", alias="hub.challenge"),
    hub_token: str = Query("", alias="hub.verify_token"),
):
    if not app.state.settings.enable_whatsapp:
        raise HTTPException(status_code=404, detail="WhatsApp integration disabled")
    validator: WhatsAppWebhookValidator = app.state.validator
    if hub_mode != "subscribe":
        raise HTTPException(status_code=403, detail="invalid_mode")
    try:
        return validator.verify_token_challenge(hub_token, hub_challenge)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc))


@app.post("/webhooks/whatsapp")
async def whatsapp_webhook(request: Request, orchestrator: AiraOrchestrator = Depends(get_orchestrator)):
    if not app.state.settings.enable_whatsapp:
        raise HTTPException(status_code=404, detail="WhatsApp integration disabled")
    validator: WhatsAppWebhookValidator = app.state.validator
    payload_bytes = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    try:
        validator.verify_signature(signature, payload_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    data = json.loads(payload_bytes.decode("utf-8"))
    responses: List[Dict[str, Any]] = []

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            messages = value.get("messages", [])
            for message in messages:
                if message.get("type") != "text":
                    continue
                user_id = message.get("from")
                text = message.get("text", {}).get("body", "")
                if not user_id or not text:
                    continue
                result = await orchestrator.handle_message(user_id, text, session_id=user_id)
                await _maybe_sync_crm(result)
                await _maybe_send_whatsapp(user_id, message.get("id"), result["reply"])
                _log_event(user_id=user_id, channel="whatsapp", result=result)
                responses.append({"user_id": user_id, "bot": result.get("bot")})

    return {"success": True, "results": responses}


async def _maybe_send_whatsapp(recipient: str, message_id: Optional[str], text: str) -> None:
    if not app.state.settings.enable_whatsapp:
        return
    client: Optional[WhatsAppBusinessClient] = getattr(app.state, "whatsapp_client", None)
    if not client:
        return
    await client.send_text_message(recipient, text, message_id=message_id)


async def _maybe_sync_crm(orchestrator_result: Dict[str, Any]) -> None:
    if not app.state.settings.enable_como_crm:
        return
    client: Optional[ComoCRMClient] = getattr(app.state, "crm_client", None)
    if not client:
        return

    payload = orchestrator_result.get("payload", {})
    qualified_data = payload.get("qualified_data")
    if not qualified_data:
        return

    lead_payload = {
        "qualified_data": qualified_data,
        "crm_status": payload.get("crm_status"),
        "kommo_status_id": payload.get("kommo_status_id"),
        "conversation_summary": payload.get("conversation_summary"),
    }
    await client.upsert_lead(lead_payload)


def _log_event(*, user_id: str, channel: str, result: Dict[str, Any]) -> None:
    events: Deque[Dict[str, Any]] = app.state.event_log
    events.appendleft(
        {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "user_id": user_id,
            "channel": channel,
            "bot": result.get("bot"),
            "decision": result.get("decision"),
        }
    )

