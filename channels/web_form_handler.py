from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime
from typing import Optional
import uuid
from api.db import create_ticket_record, add_interaction, get_customer_phone_by_email
from api.ai_service import generate_ai_response
from channels.gmail_handler import GmailHandler
from channels.whatsapp_handler import MetaWhatsAppHandler

router = APIRouter(prefix="/support", tags=["support-form"])
gmail_handler = GmailHandler()
whatsapp_handler = MetaWhatsAppHandler()

class SupportFormSubmission(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    subject: str
    category: str
    message: str
    priority: Optional[str] = 'medium'
    attachments: Optional[list[str]] = []

class SupportFormResponse(BaseModel):
    ticket_id: str
    message: str
    estimated_response_time: str

@router.post("/submit", response_model=SupportFormResponse)
async def submit_support_form(submission: SupportFormSubmission):
    ticket_id = str(uuid.uuid4())

    message_data = {
        'customer_email': submission.email,
        'customer_name': submission.name,
        'customer_phone': submission.phone,
        'subject': submission.subject,
        'content': submission.message
    }

    # 1. Store initial ticket
    await create_ticket_record(ticket_id, message_data)

    # 2. Add customer message interaction
    await add_interaction(ticket_id, 'customer', submission.message, 'text')

    # 3. Smart Channel Switching
    # Use submitted phone if available, otherwise check database
    phone = submission.phone or await get_customer_phone_by_email(submission.email)
    has_phone = phone is not None

    # 4. Generate AI Response
    response_text = await generate_ai_response(submission.name, submission.message, has_phone=has_phone)

    # 5. Send via appropriate channel
    if has_phone:
        # Reply via WhatsApp
        await whatsapp_handler.send_text_message(phone, response_text)
    else:
        # Reply via Email
        gmail_handler.send_email(submission.email, f"Re: {submission.subject}", response_text)

    # 6. Add agent interaction
    await add_interaction(ticket_id, 'agent', response_text, 'text')

    return SupportFormResponse(
        ticket_id=ticket_id,
        message="Thank you! Our AI assistant has responded." + (" We sent it to your WhatsApp." if has_phone else " We sent it to your email."),
        estimated_response_time="Instant"
    )
