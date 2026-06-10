import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables
load_dotenv()

# Initialize Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase environment variables not set")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

async def upsert_customer(phone_number: str, name: str):
    return supabase.table("customers").upsert({
        "phone_number": phone_number,
        "name": name
    }).execute()

async def get_or_create_active_ticket(customer_phone: str, subject: str = "Support Request"):
    # Find active ticket
    res = supabase.table("tickets").select("id").eq("customer_phone", customer_phone).eq("status", "open").execute()
    if res.data:
        return res.data[0]['id']

    # Create new
    res = supabase.table("tickets").insert({
        "customer_phone": customer_phone,
        "subject": subject,
        "status": "open"
    }).execute()
    return res.data[0]['id']

async def get_customer_phone_by_email(email: str):
    res = supabase.table("customers").select("phone").eq("email", email).execute()
    return res.data[0]['phone'] if res.data and res.data[0]['phone'] else None

async def create_ticket_record(ticket_id: str, message_data: dict):
    return supabase.table("tickets").insert({
        "id": ticket_id,
        "customer_phone": message_data.get('customer_phone') or message_data.get('customer_email'),
        "subject": message_data.get('subject'),
        "status": "open"
    }).execute()

async def add_interaction(ticket_id: int, sender_type: str, content: str, message_type: str):
    return supabase.table("interactions").insert({
        "ticket_id": ticket_id,
        "sender_type": sender_type,
        "content": content,
        "message_type": message_type
    }).execute()
