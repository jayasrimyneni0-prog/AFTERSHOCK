import os
from groq import Groq

def generate_recommendation(incident: dict, memories: list[str]) -> tuple[str, str]:
    key = os.getenv('GROQ_API_KEY', '').strip()
    if not key:
        return 'Groq is not configured. Review the incident and recalled evidence manually.', 'not_configured'
    try:
        client = Groq(api_key=key)
        context = '\\n'.join('- ' + m for m in memories) if memories else 'No prior incidents were recalled.'
        prompt = f'''You are AFTERSHOCK, a cautious incident-response assistant. Use only the current incident and recalled memory. Separate known facts from hypotheses. Do not invent root causes. Warn against blindly repeating fixes that failed or only temporarily helped. Never recommend destructive or unapproved actions. A human operator validates every action.\n\nCURRENT INCIDENT:\n{incident}\n\nRECALLED MEMORY:\n{context}\n\nProvide: known facts; relevant past incidents; diagnostic checks; actions not to repeat without new evidence; escalation considerations.'''
        response = client.chat.completions.create(model=os.getenv('GROQ_MODEL', 'llama-3.3-70b-versatile'), messages=[{'role':'user','content':prompt}], temperature=0.2)
        return response.choices[0].message.content or 'No recommendation generated.', 'configured'
    except Exception as exc:
        return f'LLM unavailable ({type(exc).__name__}). Inspect recalled memories manually.', 'error'
