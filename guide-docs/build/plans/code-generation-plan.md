# Code Generation Plan - Module 1 (CORRECTED)

## Implementation Steps

### Step 1: Set up timing and create inner retry function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Record `start_time = time.time()`
- [x] Define an inner function inside `call_gemini()` body that will make the API call and be decorated with `@retry`

**Why inner function:** We can only change the body of `call_gemini()`, not add module-level functions. An inner function lets us use the retry decorator while keeping the timer outside to measure total duration including all retries and waits.

### Step 2: Decorate the inner function with retry logic
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the inner function definition
- [x] The inner function takes no parameters (it will access `message_text` and `system_instruction` from the outer scope)
- [x] Inside the inner function: create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Tenacity will retry this function up to 3 times with exponential backoff if any exception is raised. After 3 failures, it raises `RetryError`.

### Step 3: Call the inner function with error handling
- [x] Wrap the inner function call in try/except
- [x] Catch `RetryError` specifically (from tenacity)
- [x] Convert to `GeminiAPIError("Gemini API failed after 3 attempts")`
- [x] Store the response object from the successful call

**Why:** Tenacity raises `RetryError` when all attempts fail. We convert it to the expected `GeminiAPIError` type.

### Step 4: Extract the reply text
- [x] Get reply text with `reply = response.text`

**Why:** Direct access to the text attribute. If it's empty, we return the empty string as-is per requirements.

### Step 5: Extract token counts directly from usage_metadata
- [x] Read `input_tokens = response.usage_metadata.prompt_token_count`
- [x] Read `output_tokens = response.usage_metadata.candidates_token_count`
- [x] Read `total_tokens = response.usage_metadata.total_token_count`

**Why:** Direct mapping from API response to our dict keys. No validation, no defaults, no estimation - just read the values as the API provides them.

### Step 6: Calculate duration and return result
- [x] Calculate `duration = time.time() - start_time`
- [x] Return dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

**Why:** This matches the structure that `handler.py` expects and the tests verify. Duration includes all retry attempts and exponential backoff waits.

## Key Constraints

1. **Only change the body of `call_gemini()`** - no new module-level functions, no import changes, no decorator changes
2. **Timer outside retry logic** - captures total time including all attempts and waits
3. **Retry config:** `stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)`
4. **Token counts:** direct read from `response.usage_metadata` attributes, no validation or defaults
5. **Exception handling:** catch `RetryError`, convert to `GeminiAPIError`

## Verification

After implementation:
1. Run `uv run pytest tests/test_module1.py` - all tests except the live one should pass
2. Verify the `@traceable` decorator line remains unchanged
3. Check no API key is printed or logged in the code
4. Confirm only the function body changed, nothing else in the file
