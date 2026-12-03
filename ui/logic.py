"""UI logic without Streamlit, so it can be unit-tested."""
from __future__ import annotations

from ui.api_client import ChatResult

WELCOME = (
    "Hi! I'm an AI study assistant for **tuition fees**, **campus offices**, and **student handbook rules**. "
    "Please ask **one question at a time** (combining multiple topics may skip part of your question), "
    "or tap one of the quick examples below."
)
EXAMPLES = ["Can I register my thesis with 118 credits?", "Tuition for 18 credits and 2 retake",
            "Where is the library?", "I lost my student card"]


def validate_input(text: str) -> str | None:
    """Return an error message for bad input, or None if it is fine."""
    t = text.strip()
    if not t:
        return "Please type a question."
    if len(t) > 2000:
        return "Your question is too long (max 2000 characters)."
    return None


def format_sources(sources: list[dict]) -> str:
    """'Sources: H26#5.3 — 5.3 Thesis registration' or '' if none."""
    if not isinstance(sources, (list, tuple)) or not sources:
        return ""
    formatted: list[str] = []
    for item in sources:
        if not isinstance(item, dict):
            continue
        raw_id = item.get("id")
        raw_title = item.get("title")
        if raw_id is None or raw_title is None:
            continue
        src_id = str(raw_id).strip()
        src_title = str(raw_title).strip()
        if not src_id or not src_title:
            continue
        formatted.append(f"{src_id} — {src_title}")
    if not formatted:
        return ""
    return "Sources: " + "; ".join(formatted)


def status_note(result: ChatResult) -> str | None:
    """A short note shown under the answer, explaining special situations."""
    if result.escalate:
        return "I could not find this in the official documents. A staff member can help: Training Office, room I.101."
    if result.degraded:
        return "Shown directly from the source document (the AI helper was unavailable)."
    return None
