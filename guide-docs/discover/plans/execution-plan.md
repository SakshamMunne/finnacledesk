# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only application code deliverable for Module 1. The function currently raises `NotImplementedError`.

**What stays the same:** The imports, `MODEL_NAME`, `GeminiAPIError` class, logger setup, and the `@traceable` decorator line above the function.

**Implementation approach:**
- Create a helper function `_make_api_call()` that creates the Gemini client and calls `generate_content()`
- Decorate the helper with `@retry` from tenacity to handle retries with exponential backoff
- In `call_gemini()`, measure the start time, call the helper (which may retry), measure the end time
- Extract the reply text and token counts from the response
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, the tenacity retry will raise the last exception, which we catch and convert to `GeminiAPIError`

## Tests to Run

### 1. Locked test suite: `uv run pytest tests/test_module1.py`
Tests the function with a fake Gemini client that simulates success, failures, and retries. All tests must pass except the `@pytest.mark.live` test which is skipped without `RUN_LIVE=1`.

### 2. Live test via CLI: `uv run ask.py "What is FinnacleDesk?" --as E012`
Tests the real Gemini API call through the full stack (handler → gemini_client). Must print a JSON response with a reply and usage showing non-zero token counts.

### 3. Full system check: `uv run check.py`
Runs 7 checks including environment settings, endpoints, Gemini API, LangSmith tracing, and handler function. All must pass.

### 4. Chat endpoint test (manual or automated)
Call `POST /api/chat` with a test message to verify the full request/response flow through the web server. This confirms the integration with `handler.py` works correctly.

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged.
- **No conversation history handling:** Module 1 processes only the current message. History is for Module 3.
- **No image handling:** Module 1 is text-only. `handler.py` already rejects images.
- **No custom logging of API responses:** We use the existing logger only for critical issues, not for logging every response.
- **No configuration options:** Retry parameters (3 attempts, exponential backoff) are hardcoded as specified.
- **No extra test file:** The locked tests are comprehensive for this module's scope. We'll add tests only if edge cases arise during implementation.
