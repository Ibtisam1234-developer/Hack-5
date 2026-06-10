from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from channels.whatsapp_handler import MetaWhatsAppHandler
from channels.web_form_handler import router as web_form_router
from api.db import upsert_customer, add_interaction, get_or_create_active_ticket
from api.ai_service import generate_ai_response
from channels.gmail_handler import GmailHandler
import os
import logging

# ─────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("main")

# ─────────────────────────────────────────────
# Startup env-var guard
# ─────────────────────────────────────────────
REQUIRED_ENV_VARS = [
    "WHATSAPP_ACCESS_TOKEN",
    "WHATSAPP_PHONE_NUMBER_ID",
    "WHATSAPP_VERIFY_TOKEN",
]

missing = [v for v in REQUIRED_ENV_VARS if not os.getenv(v)]
if missing:
    raise RuntimeError(
        f"Missing required environment variables: {', '.join(missing)}\n"
        "Make sure they are set in your Docker/Kubernetes env, not just .env"
    )

# ─────────────────────────────────────────────
# App
# ─────────────────────────────────────────────
app = FastAPI(title="CRM Digital FTE Factory")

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


# ─────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok"}


# ─────────────────────────────────────────────
# WhatsApp webhook verification (GET)
# ─────────────────────────────────────────────
@app.get("/webhooks/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    logger.debug(f"Webhook verify attempt → mode={mode} token={token}")

    verified = await handler.verify_webhook(mode, token, challenge)
    if verified:
        logger.info("Webhook verified successfully")
        return Response(content=verified, media_type="text/plain")

    logger.warning("Webhook verification failed — token mismatch")
    raise HTTPException(status_code=403, detail="Invalid verification token")


# ─────────────────────────────────────────────
# WhatsApp webhook (POST)
# ─────────────────────────────────────────────
@app.post("/webhooks/whatsapp")
async def handle_whatsapp_webhook(request: Request):
    raw_body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")

    # ── Signature validation ──────────────────
    if not await handler.validate_signature(raw_body, signature):
        logger.warning("Invalid signature on incoming webhook")
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()
    logger.debug(f"Raw payload received: {payload}")

    # ── Normalize messages ────────────────────
    try:
        normalized_messages = await handler.process_webhook(payload)
    except Exception as e:
        logger.error(f"process_webhook failed: {e}", exc_info=True)
        # Return 200 so Meta doesn't keep retrying a bad payload
        return {"status": "error", "detail": "Failed to parse webhook payload"}

    logger.debug(f"Normalized {len(normalized_messages)} message(s): {normalized_messages}")

    if not normalized_messages:
        # Status updates, delivery receipts, etc. — just ack them
        logger.debug("No actionable messages in payload (status update?)")
        return {"status": "ok"}

    # ── Process each message ──────────────────
    for msg in normalized_messages:
        phone   = msg.get("customer_phone")
        name    = msg.get("customer_name", "Customer")
        content = msg.get("content", "")
        msg_id  = msg.get("channel_message_id")
        msg_type = msg.get("message_type", "text")

        logger.info(f"Processing message from {phone} ({name}): {content!r}")

        # 1. Mark as read (non-critical — don't abort if this fails)
        try:
            await handler.mark_as_read(msg_id)
            logger.debug(f"Marked message {msg_id} as read")
        except Exception as e:
            logger.warning(f"mark_as_read failed (non-critical): {e}")

        # 2. Persist customer + ticket to Supabase
        try:
            await upsert_customer(phone, name)
            ticket_id = await get_or_create_active_ticket(phone)
            await add_interaction(ticket_id, "customer", content, msg_type)
            logger.debug(f"Persisted to DB — ticket_id={ticket_id}")
        except Exception as e:
            logger.error(f"DB persistence failed for {phone}: {e}", exc_info=True)
            continue  # Skip this message; don't send a broken AI reply

        # 3. Generate AI response
        try:
            response_text = await generate_ai_response(name, content)
            logger.debug(f"AI response for {phone}: {response_text!r}")
        except Exception as e:
            logger.error(f"generate_ai_response failed for {phone}: {e}", exc_info=True)
            response_text = (
                "Sorry, I'm having trouble processing your request right now. "
                "A team member will get back to you shortly."
            )

        # 4. Send WhatsApp reply
        # NOTE: Free-form text only works within the 24-hour customer service window.
        # If you get error 131047 / 131026, the window has expired — use a template instead.
        try:
            send_result = await handler.send_text_message(phone, response_text)
            logger.info(f"Message sent to {phone} — result: {send_result}")
        except Exception as e:
            logger.error(f"send_text_message failed for {phone}: {e}", exc_info=True)
            continue  # Still log the agent interaction below if possible

        # 5. Log agent reply in DB
        try:
            await add_interaction(ticket_id, "agent", response_text, "text")
            logger.debug(f"Agent interaction logged for ticket {ticket_id}")
        except Exception as e:
            logger.warning(f"Failed to log agent interaction (non-critical): {e}")

    return {"status": "ok"}