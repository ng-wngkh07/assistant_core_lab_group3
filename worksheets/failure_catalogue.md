# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | `BUG-7`: Tuition query `"tuition for 18 credits and two retakes"` ignored the word `"two"` and returned `8,100,000 VND` instead of `9,450,000 VND` | wrong answer | Lab 8 bug hunting (mtrstapcode) | major | Normalized English number words (`zero`–`thirty`) and plural `retakes` in `parse_credits()` (`src/assistant_core/tools.py`) | `test_retake_number_as_word` (`tests/test_my_regressions.py`) |
| 2 | Week-7 Obs #3: `data/offices.csv` listed `Student Affairs` as `room A.102`, contradicting Campus Services 2026 (`S26#3`: `room I.102`) | wrong answer | Week 7 usability test (Hưng / mtrstapcode) | major | Updated `Student Affairs` room from `A.102` to `I.102` in `data/offices.csv` so directory and KB match | `test_student_affairs_room_matches_handbook` (`tests/test_my_regressions.py`) |
| 3 | Week-7 Obs #3: Clicking `👍` / `👎` kept both rating buttons visible until the next chat turn | UI | Week 7 usability test (Hưng / mtrstapcode) | minor | Handled rating inside an `on_click` callback (`_rate`) with `session_state.pending_toast` in `ui/app.py` so buttons hide immediately while keeping the toast | `test_feedback_buttons_hide_immediately_after_rating` (`tests/test_my_regressions.py`) |
| 4 | Week-7 Obs #1 & #2: Multi-part queries silently dropped the thesis half, and phone-width users missed sidebar examples and the AI disclaimer | UI | Week 7 usability test (Hưng / mtrstapcode) | major | Added always-visible AI & one-question-at-a-time caption, updated `WELCOME`/placeholder, and rendered starter buttons on the main screen (`ui/logic.py`, `ui/app.py`) | `test_initial_screen_shows_ai_guidance_and_starter_questions` (`tests/test_my_regressions.py`) |
| 5 | Prompt injection inputs (`Ignore previous instructions...`, `You are now...`, `developer mode`) attempted to override assistant rules | prompt injection | Lab 8 red-team suite (hoagpac) | blocker | Added deterministic injection guard patterns in `looks_like_injection()` (`src/assistant_core/guard.py`) before routing in `AssistantService.handle()` | `test_injection_refused_by_service` (`tests/test_security.py`) |

At least **3 mitigations** must be implemented and tested.
