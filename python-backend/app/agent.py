import os
from groq import Groq


def generate_recommendation(incident: dict, memories: list[str]) -> tuple[str, str]:
    """Generate a cautious, human-reviewed incident investigation brief."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return (
            "Groq is not configured. Review the incident and recalled evidence manually.",
            "not_configured",
        )

    try:
        client = Groq(api_key=api_key)
        memory_context = (
            "\n".join(f"- {memory}" for memory in memories)
            if memories
            else "No relevant prior incidents were recalled from Hindsight."
        )
        prompt = f"""You are AFTERSHOCK, a cautious incident-response assistant.

Use only the current incident and the recalled memory below. Do not invent a root
cause. Separate observed facts from hypotheses. If a previous action failed or
only temporarily helped, explicitly warn against blindly repeating it. Do not
recommend destructive or unapproved actions. A human engineer must validate all
diagnostic steps and decisions.

CURRENT INCIDENT:
{incident}

RECALLED HINDSIGHT MEMORY:
{memory_context}

Write a concise investigation brief with:
1. Facts currently known.
2. Relevant prior incident evidence.
3. Diagnostic checks to consider next.
4. Previous actions that should not be blindly repeated.
5. Escalation considerations.

State clearly when no relevant prior memory was found."""
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            messages=[
                {"role": "system", "content": "Be precise, cautious, and evidence-led."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        text = response.choices[0].message.content
        return (text or "No recommendation was generated.", "configured")
    except Exception as exc:
        return (
            f"LLM unavailable ({type(exc).__name__}). Inspect recalled memories manually.",
            "error",
        )
