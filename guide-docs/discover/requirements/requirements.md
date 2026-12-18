# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini API and return the answer with accurate token usage data. The function must handle transient failures by retrying up to 3 times with exponential backoff, ensuring reliable service and accurate cost tracking for LangSmith.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function creates a Gemini client using the API key from the `.env` file and calls `generate_content()` with the provided message text, system instruction, and the configured model name.

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` verifies that the question and instruction are passed correctly to the API.

### FR2: Return the reply text
The function returns the text from Gemini's response in a dictionary with key `reply`. If Gemini returns an empty string, return that empty string without modification.

**Test:** The locked test `test_it_returns_the_answer` checks that `result["reply"]` contains the text from Gemini.

### FR3: Return real token counts from the response
The function reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata` and returns them in a dictionary with keys `input_tokens`, `output_tokens`, and `total_tokens`. These counts must come directly from the API response, never estimated or invented, because LangSmith uses them to calculate costs.

**Test:** The locked test `test_it_returns_the_real_token_counts` verifies the token counts match what the API returned.

### FR4: Return call duration including retries
The function measures the total time from the first attempt to the successful completion, including any retry waits, and returns it in seconds as `duration`.

**Test:** The locked test `test_it_reports_how_long_the_call_took` checks that `result["duration"]` is a number >= 0.

### FR5: Retry failed calls up to 3 attempts
If a call fails with any exception, the function retries with exponential backoff (waiting 1 second after the first failure, then 2, then 4). It makes at most 3 attempts total. If all 3 fail, it raises `GeminiAPIError` with a short message.

**Test:** The locked test `test_a_failure_is_retried` verifies that one failure is retried and succeeds on attempt 2. The test `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising `GeminiAPIError`.

## Guardrails

### G1: API key never leaves the environment
The API key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. It must never be printed to logs, written to files, or included in error messages.

**How enforced:** No logging or string formatting of the key. The key variable is used only as an argument to `genai.Client()`.

**Test:** Manual review of the code and the key check command at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Token counts are never fabricated
The token counts returned to the caller come directly from `response.usage_metadata`. If this data is missing or malformed, the function raises `GeminiAPIError` rather than returning zeros or estimates, because inaccurate counts would corrupt LangSmith's cost tracking.

**How enforced:** Read counts from the response object, and if `usage_metadata` is None or lacks required attributes, raise an exception.

**Test:** The locked test `test_it_returns_the_real_token_counts` checks that counts match the API response exactly. Manual code review confirms no hardcoded or default values.

### G3: LangSmith tracing remains intact
The existing `@traceable` decorator above `call_gemini()` must stay unchanged so LangSmith can record each call with its model, tokens, and cost.

**How enforced:** No modification to the decorator or its parameters.

**Test:** Visual inspection that the `@traceable` line in `gemini_client.py` matches the original. The `uv run check.py` command includes a LangSmith configuration check.
