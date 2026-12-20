"""Async adapter for the official Hindsight Python client.

The official client exposes async methods with an 'a' prefix:
aretain, arecall, and aclose. Create the memory bank in Hindsight Cloud
before running the service; the bank ID is configured in .env.
"""
import os
from hindsight_client import Hindsight

_client = None

def get_client() -> Hindsight:
    global _client
    if _client is None:
        base_url = os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.ai").strip()
        api_key = os.getenv("HINDSIGHT_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("Set HINDSIGHT_API_KEY in python-backend/.env")
        _client = Hindsight(base_url=base_url, api_key=api_key, timeout=30.0)
    return _client

def bank_id() -> str:
    return os.getenv("HINDSIGHT_BANK_ID", "aftershock-demo").strip()

async def retain_incident(content: str):
    return await get_client().aretain(bank_id=bank_id(), content=content, retain_async=False)

async def recall_incidents(query: str, limit: int = 5) -> list[str]:
    response = await get_client().arecall(bank_id=bank_id(), query=query, budget="mid", max_tokens=4096)
    results = getattr(response, "results", []) or []
    memories = []
    for item in results[:limit]:
        text = getattr(item, "text", None)
        if text:
            memories.append(str(text))
    return memories
