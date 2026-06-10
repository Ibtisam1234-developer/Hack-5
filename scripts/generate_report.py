import asyncio
import os
from datetime import datetime, timedelta
from api.db import supabase

async def generate_daily_report():
    print("Generating Daily Sentiment Report...")
    yesterday = (datetime.utcnow() - timedelta(days=1)).isoformat()

    # Query interactions from last 24h
    res = supabase.table("interactions") \
        .select("content, created_at") \
        .gte("created_at", yesterday) \
        .execute()

    interactions = res.data

    # In a real scenario, use a sentiment analysis library here
    # For now, we simulate sentiment reporting
    print(f"Report for {datetime.utcnow().strftime('%Y-%m-%d')}")
    print(f"Total Interactions: {len(interactions)}")
    print("Sentiment: Positive (Simulated)")
    print("Top Topics: API, Billing, Technical")

if __name__ == "__main__":
    asyncio.run(generate_daily_report())
