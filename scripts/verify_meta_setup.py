import httpx
import os
import sys
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
WABA_ID = os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID")
APP_ID = os.getenv("META_APP_ID")

BASE_URL = "https://graph.facebook.com/v18.0"

async def verify():
    if not ACCESS_TOKEN:
        print("FAIL: WHATSAPP_ACCESS_TOKEN not set in .env")
        return

    async with httpx.AsyncClient() as client:
        # 1. Verify Token
        print("Checking Token...")
        res = await client.get(f"{BASE_URL}/debug_token", params={"input_token": ACCESS_TOKEN, "access_token": ACCESS_TOKEN})
        data = res.json().get('data', {})
        if data.get('is_valid'):
            print(f"PASS: Token valid. App: {data.get('app_name')}")
            print(f"PASS: Expires at: {data.get('expires_at')} (0 means never)")
        else:
            print("FAIL: Token invalid")

        # 2. Check IDs
        for id_name, id_val in [("Phone Number ID", PHONE_NUMBER_ID), ("WABA ID", WABA_ID)]:
            if not id_val:
                print(f"SKIP: {id_name} not set in .env")
                continue

            res = await client.get(f"{BASE_URL}/{id_val}", params={"access_token": ACCESS_TOKEN})
            if res.status_code == 200:
                print(f"PASS: {id_name} ({id_val}) is valid.")
            else:
                print(f"FAIL: {id_name} ({id_val}) invalid: {res.text}")

        # 3. Webhook check
        if APP_ID:
            res = await client.get(f"{BASE_URL}/{APP_ID}/subscriptions", params={"access_token": ACCESS_TOKEN})
            if res.status_code == 200:
                print(f"PASS: Webhook subscriptions found: {res.json()}")
            else:
                print(f"FAIL: Could not check subscriptions: {res.text}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(verify())
