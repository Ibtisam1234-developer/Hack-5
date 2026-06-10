from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from channels.whatsapp_handler import MetaWhatsAppHandler
from channels.web_form_handler import router as web_form_router
from api.db import upsert_customer, add_interaction, get_or_create_active_ticket
from api.ai_service import generate_ai_response
from channels.gmail_handler import GmailHandler
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(web_form_router)
handler = MetaWhatsAppHandler()
gmail = GmailHandler()

@app.get("/webhooks/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    verified = await handler.verify_webhook(mode, token, challenge)
    if verified:
        return Response(content=verified, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Invalid verification token")

@app.post("/webhooks/whatsapp")
async def handle_whatsapp_webhook(request: Request):
    raw_body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")

    if not await handler.validate_signature(raw_body, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()
    normalized_messages = await handler.process_webhook(payload)

    for msg in normalized_messages:
        # 1. Mark as read
        await handler.mark_as_read(msg['channel_message_id'])

        # 2. Persist to Supabase
        await upsert_customer(msg['customer_phone'], msg['customer_name'])
        ticket_id = await get_or_create_active_ticket(msg['customer_phone'])
        await add_interaction(ticket_id, 'customer', msg['content'], msg['message_type'])

        # 3. Generate AI Response directly
        response_text = await generate_ai_response(msg['customer_name'], msg['content'])

        # 4. Send via WhatsApp
        await handler.send_text_message(msg['customer_phone'], response_text)

        # 5. Add agent interaction
        await add_interaction(ticket_id, 'agent', response_text, 'text')

    return {"status": "ok"}
