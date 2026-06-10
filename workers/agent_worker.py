import asyncio
import json
import os
import google.generativeai as genai
from channels.whatsapp_handler import MetaWhatsAppHandler
from channels.gmail_handler import GmailHandler
from api.db import add_interaction, get_or_create_active_ticket

# Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Clients
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')
whatsapp = MetaWhatsAppHandler()
gmail = GmailHandler()
gmail.authenticate()

async def generate_ai_response(customer_context, message):
    prompt = f"You are an expert Customer Success Agent for Jasper's Market. \n\nCustomer Context: {customer_context}\n\nUser Message: {message}\n\nResponse:"
    response = model.generate_content(prompt)
    return response.text

# This script is no longer needed if the backend handles it,
# but if you need a worker, it must be refactored to NOT use Kafka
# to avoid the connection error.
# For now, I will leave it empty as the backend does the work.
print("Agent worker logic has been integrated into the backend. This worker is not required.")
