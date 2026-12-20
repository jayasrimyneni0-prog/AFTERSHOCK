"""Hindsight Cloud adapter.

The official hindsight-client quick-start uses synchronous retain() and recall()
methods. FastAPI routes are asynchronous, so calls run in worker threads to avoid
blocking the event loop.
"""
import asyncio
import os
from hindsight_client import Hindsight

_client = None


def get_client() -> Hindsight:
    global _client
    if _client is None:
        api_key = os.getenv("HINDSIGHT_API_KEY", "").strip()
        base_url = os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.ai").strip()
        if not api_key:
            raise RuntimeError("Set HINDSIGHT_API_KEY in python-backend/.env")
        _client = Hindsight(base_url=base_url, api_key=api_key, timeout=30.0)
    return _client


def bank_id() -> str:
    return os.getenv("HINDSIGHT_BANK_ID", "aftershock-demo").strip()


async def retain_incident(content: str):
    """Persist one incident report in the configured Hindsight memory bank."""
    client = get_client()
    return await asyncio.to_thread(
        client.retain,
        bank_id=bank_id(),
        content=content,
        retain_async=False,
    )


async def recall_incidents(query: str, limit: int = 5) -> list[str]:
    """Retrieve relevant past incident memories from Hindsight."""
    client = get_client()
    response = await asyncio.to_thread(
        client.recall,
        bank_id=bank_id(),
        query=query,
        budget="mid",
        max_tokens=4096,
    )
    results = getattr(response, "results", []) or []
    return [str(item.text) for item in results[:limit] if getattr(item, "text", None)]
