import os
import google.generativeai as genai

# Configuration
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')

async def generate_ai_response(customer_context, message, has_phone=False):
    # If no phone, prompt the AI to ask for it
    phone_prompt = ""
    if not has_phone:
        phone_prompt = "\n\nNote: You do not have the customer's phone number. If the issue is urgent or requires a quick response, politely ask them for their WhatsApp number."

    prompt = f"You are an expert Customer Success Agent for Jasper's Market. \n\nCustomer Context: {customer_context}\n\nUser Message: {message}{phone_prompt}\n\nResponse:"

    # Generate content
    response = model.generate_content(prompt)
    return response.text
