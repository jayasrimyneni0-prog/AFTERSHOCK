import os
import re

from groq import Groq

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


def _normalize_model_text(value: str) -> str:
    """Convert model Markdown/escaped output into readable plain text for the UI."""
    text = value.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\t", "    ")
    text = text.replace("\\*", "*").replace("\\_", "_").replace("\\|", "|")

    cleaned_lines = []
    for raw_line in text.split("\n"):
        line = raw_line.strip()

        if not line:
            cleaned_lines.append("")
            continue

        if re.fullmatch(r"[-*_]{3,}", line):
            cleaned_lines.append("")
            continue
        if re.fullmatch(r"\|?[\s:|+-]+\|?", line) and "-" in line:
            continue

        if "|" in line:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            cells = [cell for cell in cells if cell]
            if cells:
                line = " — ".join(cells)

        line = re.sub(r"^\s{0,3}#{1,6}\s*", "", line)
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"__(.*?)__", r"\1", line)
        line = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", line)
        line = re.sub(r"(?<!_)_([^_]+)_(?!_)", r"\1", line)
        line = line.replace(chr(96), "")
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"\\([*_#|])", r"\1", line)
        cleaned_lines.append(line.rstrip())

    result = "\n".join(cleaned_lines)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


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

Write a concise investigation brief using plain text only:
INVESTIGATION BRIEF — [incident ID]
Service: [service] | Severity: [severity] | Reported: [time]

1. FACTS CURRENTLY KNOWN
- State observations and their source in short bullet points.

2. WHAT IS NOT YET KNOWN
- List hypotheses clearly as unconfirmed.

3. RELEVANT PRIOR INCIDENT EVIDENCE
- List recalled incident IDs, key observations, and previous outcomes.

4. DIAGNOSTIC CHECKS TO CONSIDER NEXT
- List safe, read-only checks first.

5. ACTIONS NOT TO REPEAT BLINDLY
- Explain any prior action that only helped temporarily or failed.

6. ESCALATION CONSIDERATIONS
- State evidence-based triggers for involving the relevant engineering team.

Formatting rules:
- Do not use Markdown, Markdown tables, asterisks, hash headings, inline-code markers, or HTML.
- Use plain text section headings and hyphen bullets only.
- Keep each bullet concise and readable.
- Do not include literal escape sequences such as backslash-n.
- State clearly when no relevant prior memory was found."""
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL),
            messages=[
                {"role": "system", "content": "Be precise, cautious, evidence-led, and format output as plain text only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        generated = response.choices[0].message.content or ""
        return (
            _normalize_model_text(generated) or "No recommendation was generated.",
            "configured",
        )
    except Exception as exc:
        return (
            f"LLM unavailable ({type(exc).__name__}). Inspect recalled memories manually.",
            "error",
        )
