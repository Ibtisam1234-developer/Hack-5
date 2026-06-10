#!/bin/bash
# Start ngrok in background
ngrok http 8000 > /dev/null &
echo "Waiting for ngrok to initialize..."
sleep 5

# Register the webhook
python scripts/setup_webhook.py

# Run the server
uvicorn api.main:app --reload
