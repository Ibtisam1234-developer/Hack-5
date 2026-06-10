import httpx
import os
import json
import sys
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("META_APP_ID")
ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("WHATSAPP_WEBHOOK_VERIFY_TOKEN")
NGROK_API_URL = "http://localhost:4040/api/tunnels"

async def register_webhook():
    # 1. Get ngrok URL
    async with httpx.AsyncClient() as client:
        try:
            res = await client.get(NGROK_API_URL)
            tunnels = res.json()['tunnels']
            # Find the HTTPS tunnel
            ngrok_url = next(t['public_url'] for t in tunnels if t['proto'] == 'https')
        except Exception as e:
            print("Error: Could not get ngrok URL. Ensure ngrok is running.")
            sys.exit(1)

        print(f"Ngrok URL: {ngrok_url}")

        # 2. Register Webhook
        url = f"https://graph.facebook.com/v18.0/{APP_ID}/subscriptions"
        params = {
            "object": "whatsapp_business_account",
            "callback_url": f"{ngrok_url}/webhooks/whatsapp",
            "verify_token": VERIFY_TOKEN,
            "fields": "messages,message_deliveries,message_reads",
            "access_token": ACCESS_TOKEN
        }

        print("Registering webhook with Meta...")
        res = await client.post(url, params=params)
        res.raise_for_status()
        print("Webhook registered successfully.")

if __name__ == "__main__":
    import asyncio
    asyncio.run(register_webhook())
