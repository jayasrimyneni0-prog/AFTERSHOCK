"""Hindsight adapter. Verify SDK signatures against your installed version."""
import os
from hindsight_client import Hindsight

_client = None

def get_client():
    global _client
    if _client is None:
        url = os.getenv('HINDSIGHT_API_URL', '').strip()
        key = os.getenv('HINDSIGHT_API_KEY', '').strip()
        if not url or not key:
            raise RuntimeError('Set HINDSIGHT_API_URL and HINDSIGHT_API_KEY in .env')
        _client = Hindsight(base_url=url, api_key=key)
    return _client

def bank_id():
    return os.getenv('HINDSIGHT_BANK_ID', 'aftershock-demo')

async def retain_incident(content: str):
    return await get_client().retain(bank_id=bank_id(), content=content)

async def recall_incidents(query: str, limit: int = 5) -> list[str]:
    result = await get_client().recall(bank_id=bank_id(), query=query, top_k=limit)
    if result is None:
        return []
    items = getattr(result, 'results', result)
    if isinstance(items, dict):
        items = items.get('results', [])
    if not isinstance(items, (list, tuple)):
        items = [items]
    output = []
    for item in items:
        if isinstance(item, str): output.append(item)
        elif isinstance(item, dict): output.append(str(item.get('text') or item.get('content') or item))
        else: output.append(str(getattr(item, 'text', None) or getattr(item, 'content', None) or item))
    return output
