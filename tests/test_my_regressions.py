"""Lab 8 Part E: turn YOUR Week-7 failures into regression tests.

Write at least three tests. Each one must:
  - have a name that says what went wrong, e.g. test_empty_sources_does_not_crash_ui
  - FAIL on the old code (check by temporarily undoing your fix), and PASS after the fix.
Use the fixtures `service`, `settings` from conftest.py, or build a TestClient like tests/test_security.py.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from assistant_core.models import Message
from ui.api_client import AssistantClient

APP_FILE = str(Path(__file__).resolve().parents[1] / "ui" / "app.py")


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer


def test_retake_number_as_word(service):
    """BUG-7: 'two retakes' was ignored and the total was too low."""
    r = service.handle(Message(text="tuition for 18 credits and two retakes"))
    assert "8,100,000" not in r.answer
    assert "9,450,000" in r.answer


def test_student_affairs_room_matches_handbook(service):
    """Week-7 Obs #3: offices.csv listed Student Affairs as A.102 instead of I.102 (S26#3)."""
    r = service.handle(Message(text="Where is Student Affairs?"))
    assert "I.102" in r.answer
    assert "A.102" not in r.answer


def test_feedback_buttons_hide_immediately_after_rating(monkeypatch):
    """Week-7 Obs #3: clicking thumbs-up/down left rating buttons visible until the next turn."""
    recorded: list[tuple[str, int]] = []
    monkeypatch.setattr(AssistantClient, "healthy", lambda self: True)
    monkeypatch.setattr(
        AssistantClient,
        "send_feedback",
        lambda self, request_id, rating, comment=None: recorded.append((request_id, rating)) or True,
    )

    at = AppTest.from_file(APP_FILE)
    at.session_state["messages"] = [
        {"role": "assistant", "content": "Welcome"},
        {"role": "assistant", "content": "Room I.102", "request_id": "req-1"},
    ]
    at.run()

    assert any(b.key == "down1" for b in at.button)
    at.button(key="down1").click().run()

    assert recorded == [("req-1", -1)]
    assert not any(b.key in {"up1", "down1"} for b in at.button)
    assert any("Thanks — we will look at this answer." in t.value for t in at.toast)


def test_initial_screen_shows_ai_guidance_and_starter_questions(monkeypatch):
    """Week-7 Obs #1 & #2: initial main view must disclose AI, warn one question at a time, and show starters."""
    monkeypatch.setattr(AssistantClient, "healthy", lambda self: True)

    at = AppTest.from_file(APP_FILE).run()

    main_captions = [c.value.lower() for c in at.main.caption]
    assert any("ai assistant" in c and "one question at a time" in c for c in main_captions)

    starter_keys = {b.key for b in at.main.button if b.key and b.key.startswith("starter_")}
    assert len(starter_keys) == 4
