import time
import json
import asyncio
from channels.gmail_handler import GmailHandler
from api.kafka_producer import send_to_kafka

async def poll_gmail():
    gmail = GmailHandler()
    gmail.authenticate()  # This will prompt browser auth on first run

    print("Gmail worker started. Polling every 60 seconds...")
    while True:
        try:
            emails = gmail.fetch_unread_messages()
            for email in emails:
                # Normalize email to the same format as WhatsApp
                payload = {
                    'channel': 'gmail',
                    'channel_message_id': email['id'],
                    'customer_phone': email['sender'],  # Using sender email as identifier
                    'customer_name': email['sender'],
                    'content': email['content'],
                    'message_type': 'text'
                }

                # Push to Kafka
                await send_to_kafka('fte.tickets.incoming', payload)
                print(f"Published email to Kafka: {email['subject']}")
        except Exception as e:
            print(f"Error polling Gmail: {e}")

        await asyncio.sleep(60)

if __name__ == "__main__":
    asyncio.run(poll_gmail())
