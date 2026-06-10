import os
import hmac
import hashlib
import json
import httpx
from datetime import datetime
from fastapi import HTTPException

class MetaWhatsAppHandler:
    def __init__(self):
        self.base_url = "https://graph.facebook.com/v18.0"
        self.access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.app_secret = os.getenv("META_APP_SECRET")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.webhook_verify_token = os.getenv("WHATSAPP_WEBHOOK_VERIFY_TOKEN")

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    async def verify_webhook(self, mode: str, token: str, challenge: str) -> str | None:
        if mode == "subscribe" and token == self.webhook_verify_token:
            return challenge
        return None

    async def validate_signature(self, raw_body: bytes, signature: str) -> bool:
        if not signature:
            return False

        signature = signature.replace("sha256=", "")
        expected_signature = hmac.new(
            self.app_secret.encode(),
            raw_body,
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_signature, signature)

    async def process_webhook(self, payload: dict) -> list[dict]:
        messages = []
        try:
            entry = payload.get('entry', [{}])[0]
            changes = entry.get('changes', [{}])[0]
            value = changes.get('value', {})

            # Skip status updates
            if 'messages' not in value:
                return []

            for message in value['messages']:
                contact = value.get('contacts', [{}])[0]

                normalized = {
                    'channel': 'whatsapp',
                    'channel_message_id': message['id'],
                    'customer_phone': message['from'],
                    'customer_name': contact.get('profile', {}).get('name', 'Unknown'),
                    'content': message.get('text', {}).get('body', '[Non-text message]'),
                    'message_type': message['type'],
                    'received_at': datetime.utcnow().isoformat(),
                    'waba_id': value['metadata']['phone_number_id'],
                    'metadata': value
                }
                messages.append(normalized)
        except (KeyError, IndexError) as e:
            print(f"Error parsing webhook: {e}")

        return messages

    async def _make_request(self, method: str, endpoint: str, json_data: dict = None) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{self.base_url}/{endpoint}"
            response = await client.request(
                method,
                url,
                headers=self.headers,
                json=json_data
            )
            if response.status_code >= 400:
                print(f"Meta API Error: {response.status_code} - {response.text}")
                response.raise_for_status()
            return response.json()

    async def send_text_message(self, to_phone: str, body: str) -> dict:
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to_phone,
            "type": "text",
            "text": { "preview_url": False, "body": body }
        }
        return await self._make_request("POST", f"{self.phone_number_id}/messages", data)

    async def send_template_message(self, to_phone: str, template_name: str,
                                    lang_code: str = "en_US", components: list = None) -> dict:
        data = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "template",
            "template": {
                "name": template_name,
                "language": { "code": lang_code },
                "components": components or []
            }
        }
        return await self._make_request("POST", f"{self.phone_number_id}/messages", data)

    async def mark_as_read(self, message_id: str) -> bool:
        data = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        await self._make_request("POST", f"{self.phone_number_id}/messages", data)
        return True

    def format_response_for_whatsapp(self, text: str, max_len: int = 1000) -> list[str]:
        # Simple splitting logic at sentence boundaries
        if len(text) <= max_len:
            return [text]

        parts = []
        while len(text) > max_len:
            # Try to break at a period
            split_idx = text.rfind('.', 0, max_len)
            if split_idx == -1:
                split_idx = max_len
            parts.append(text[:split_idx+1].strip())
            text = text[split_idx+1:].strip()
        parts.append(text)

        # Add (1/N) suffix
        n = len(parts)
        return [f"{p} ({i+1}/{n})" for i, p in enumerate(parts)]
