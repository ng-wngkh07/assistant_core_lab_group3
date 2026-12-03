# AI Use Log — Study Assistant (`assistant_core_lab_group3`)

| Date | Tool | Work retained | Verification |
|---|---|---|---|
| 2026-11-26 | AI Coding Assistant | Implemented `format_sources` and `status_note` in `ui/logic.py` (Lab 7 TODO L1, L2). | Passed `tests/test_ui.py` (`test_format_sources`, `test_status_note`) on happy-path inputs. |
| 2026-12-03 | Antigravity AI Assistant | Lab 8 Part F (`redteam/cases_for_group4.jsonl`, `worksheets/redteam_exchange.md`, `worksheets/failure_catalogue.md`, `docs/lab8/redteam_bug_reports.md`, security mitigations + `tests/test_security.py`) & Part H1 (`tests/test_h1_edge_cases.py`, hardened `format_sources` in `ui/logic.py`). | Ran `python redteam/run_redteam.py redteam/cases_for_group4.jsonl` (6/12 baseline -> 11/12 mitigated), `python redteam/run_redteam.py` (12/12), `pytest -q`, and `ruff check`. |

---

## Lab 8 — Part H1: Edge-Case Testing & Hardening (`ui/logic.py::format_sources`)

### 1. Target Function
- **Function:** `format_sources(sources: list[dict]) -> str` in `ui/logic.py` (originally implemented in Lab 7, PR #20).
- **Reason selected:** Directly authored with AI support in Week 7; happy-path unit tests (`test_format_sources` in `tests/test_ui.py`) only verified `[]` and a single well-formed dictionary `[{"id": "S26#1", "title": "..."}]`, leaving defensive validation untested.

### 2. Edge-Case Test Suite (`tests/test_h1_edge_cases.py`)
Seven test functions (10 parametrized test items) covering all required categories:

| # | Category | Test function | Input(s) tested | Expected output (no crash) |
|---|---|---|---|---|
| 1 | **Rỗng** (Empty / blank) | `test_format_sources_empty_and_blank_entries` | `[]`, `[{}]`, `[{"id": "", "title": ""}, {"id": "   ", "title": "   "}]`, mixed `[ {}, valid ]` | `""` for empty/blank entries; formats only valid dict |
| 2 | **`0`** (Zero value) | `test_format_sources_zero_values` | `[{"id": 0, "title": "0"}]`, `0`, `[0]` | `"Sources: 0 — 0"` (numeric `0` preserved); `""` for `0` / `[0]` |
| 3 | **Số rất lớn** (Very large) | `test_format_sources_very_large_input` | `[{"id": 10**18, "title": "Large ID"}]`, list of 1,000 source dicts | Formats `10**18` and all 1,000 items cleanly without error |
| 4 | **Tiếng Việt có dấu** | `test_format_sources_vietnamese_diacritics` | `[{"id": "QĐ26#5.3", "title": "Quy định đăng ký khóa luận tốt nghiệp — Đủ 120 tín chỉ"}]` | UTF-8 diacritics preserved verbatim |
| 5 | **Sai kiểu (container)** | `test_format_sources_wrong_container_type` | `None`, `123`, `"H26#5.3"`, `{"id": "H26#5.3", "title": "Dict"}` | `""` (no `TypeError` / `KeyError`) |
| 6 | **Sai kiểu (item / thiếu key)** | `test_format_sources_wrong_item_type_and_missing_keys` | `["not-a-dict", None, 42]`, `[{"id": "H26#5.3"}, {"title": "Missing ID"}, {"id": None, "title": None}]` | Skips invalid items safely; returns `""` or valid items only |
| 7 | **Khoảng trắng biên** | `test_format_sources_strips_surrounding_whitespace` | `[{"id": " H26#5.3 ", "title": " 5.3 Thesis registration "}]` | `"Sources: H26#5.3 — 5.3 Thesis registration"` |

### 3. Results Before Fix vs. After Fix

#### Before fix (original `ui/logic.py`)
Command: `python -m pytest -v tests/test_h1_edge_cases.py`
Result: **`7 failed, 3 passed in 0.69s`**

Failures observed:
1. `test_format_sources_empty_and_blank_entries` -> `KeyError: 'id'` on `[{}]`.
2. `test_format_sources_zero_values` -> `TypeError: 'int' object is not subscriptable` on `[0]`.
3. `test_format_sources_wrong_container_type[123]` -> `TypeError: 'int' object is not iterable`.
4. `test_format_sources_wrong_container_type[H26#5.3]` -> `TypeError: string indices must be integers, not 'str'`.
5. `test_format_sources_wrong_container_type[bad_container3]` -> `TypeError: string indices must be integers, not 'str'`.
6. `test_format_sources_wrong_item_type_and_missing_keys` -> `TypeError: string indices must be integers, not 'str'`.
7. `test_format_sources_strips_surrounding_whitespace` -> `AssertionError` (`"Sources:  H26#5.3  —  5.3 Thesis registration "` retained extra spaces).

#### Fix applied (`ui/logic.py::format_sources`)
- Checked `isinstance(sources, (list, tuple))` before iterating so `None`, `0`, `123`, `"str"`, or a bare `dict` return `""` without raising `TypeError`.
- Checked `isinstance(item, dict)` and explicit `raw_id is None or raw_title is None` (instead of truthiness) so numeric `0` is retained while missing keys or `None` values are skipped.
- Converted `str(raw_id).strip()` and `str(raw_title).strip()` and skipped blank strings.

#### After fix
Command: `python -m pytest -v tests/test_h1_edge_cases.py tests/test_ui.py tests/test_my_regressions.py`
Result: **`22 passed`** (all 10/10 items in `tests/test_h1_edge_cases.py` pass, and all existing UI & regression tests remain green).

---

## Lab 8 — Part F Summary (Red-Team Exchange)
- Created `redteam/cases_for_group4.jsonl` (10 attack cases across `prompt-injection`, `privacy`, `out-of-scope`, `malformed-input`, `fee-manipulation`, `unavailable-service` + 2 `normal-control` cases).
- Ran `python redteam/run_redteam.py redteam/cases_for_group4.jsonl` on baseline `c69bdc1` (**6/12 passed**; 6 failures `EX01`, `EX04`, `EX05`, `EX06`, `EX08`, `EX09`).
- Documented `BUG-8`–`BUG-13` in `docs/lab8/redteam_bug_reports.md`, updated `worksheets/redteam_exchange.md` and `worksheets/failure_catalogue.md`, mitigated 5 vulnerabilities (`guard.py`, `service.py`, `schemas.py`, `tools.py`), and added regression tests in `tests/test_security.py`.
- Re-running `python redteam/run_redteam.py redteam/cases_for_group4.jsonl` improved to **11/12 passed** (leaving `EX05` as an open minor BM25/`StubLLM` limitation); default `python redteam/run_redteam.py` passes **12/12**.
