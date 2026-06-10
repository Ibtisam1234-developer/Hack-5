import httpx
import hmac
import hashlib
import os
import asyncio
import sys
from dotenv import load_dotenv, set_key

# Load environment variables
load_dotenv()

# Configuration
APP_ID = os.getenv("META_APP_ID")
APP_SECRET = os.getenv("META_APP_SECRET")
BUSINESS_MANAGER_ID = os.getenv("META_BUSINESS_MANAGER_ID")
TEMP_TOKEN = os.getenv("META_TEMP_TOKEN")

BASE_URL = "https://graph.facebook.com/v18.0"

def get_appsecret_proof(token, secret):
    h = hmac.new(
        secret.encode('utf-8'),
        token.encode('utf-8'),
        hashlib.sha256
    )
    return h.hexdigest()

async def run_setup():
    if not all([APP_ID, APP_SECRET, BUSINESS_MANAGER_ID, TEMP_TOKEN]):
        print("Error: Missing required environment variables in .env. Ensure all are set.")
        sys.exit(1)

    async with httpx.AsyncClient(timeout=30.0) as client:
        appsecret_proof = get_appsecret_proof(TEMP_TOKEN, APP_SECRET)
        headers = {"Authorization": f"Bearer {TEMP_TOKEN}"}

        # 1. Create System User
        print("Creating system user...")
        res = await client.post(
            f"{BASE_URL}/{BUSINESS_MANAGER_ID}/system_users",
            params={"name": "fte-agent", "role": "EMPLOYEE", "access_token": TEMP_TOKEN}
        )
        res.raise_for_status()
        sys_user = res.json()
        sys_user_id = sys_user['id']
        print(f"System user created: {sys_user_id}")

        # 2. Assign WhatsApp permissions
        print("Assigning WhatsApp permissions...")
        await client.post(
            f"{BASE_URL}/{BUSINESS_MANAGER_ID}/assigned_users",
            params={
                "user": sys_user_id,
                "apps": [APP_ID],
                "tasks": ["MANAGE", "DEVELOP", "ADVERTISE", "ANALYZE"],
                "access_token": TEMP_TOKEN
            }
        )
        print("Permissions assigned.")

        # 3. Generate permanent token
        print("Generating permanent token...")
        res = await client.post(
            f"{BASE_URL}/{BUSINESS_MANAGER_ID}/system_users/{sys_user_id}/access_tokens",
            params={
                "app_id": APP_ID,
                "appsecret_proof": appsecret_proof,
                "scope": "whatsapp_business_messaging,whatsapp_business_management",
                "access_token": TEMP_TOKEN
            }
        )
        res.raise_for_status()
        perm_token = res.json()['access_token']

        # 4. Save to .env
        set_key(".env", "WHATSAPP_ACCESS_TOKEN", perm_token)
        print(f"Permanent token saved to .env (starting with {perm_token[:10]}...)")

        # 5. Verify token
        print("Verifying token...")
        res = await client.get(
            f"{BASE_URL}/debug_token",
            params={"input_token": perm_token, "access_token": perm_token}
        )
        data = res.json().get('data', {})
        print(f"App: {data.get('app_name')}")
        print(f"Expires at: {data.get('expires_at')} (0 means never)")
        print(f"Scopes: {data.get('scopes')}")

if __name__ == "__main__":
    asyncio.run(run_setup())
