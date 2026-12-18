# Requirement Verification Questions - Module 1

## Question 1: Empty response handling
When Gemini returns a response but with no text (empty string), should we:

**A. Return an empty string as the reply** ✓ Recommended  
The docstring says `reply: the answer's text ("" if there is none)`, so return exactly what we get.

B. Raise GeminiAPIError  
Treat empty responses as failures and retry.

C. Return a default message like "No response"  
Replace empty strings with something meaningful.

D. Other (please describe)

**Why A:** The docstring explicitly handles this case, and the handler can decide what to show the user.

[Answer]:
A. Return an empty string as the reply. If Gemini returns no text, return exactly an empty string without retrying.
---

## Question 2: Duration measurement
Should the duration include:

**A. Only the successful call time** ✓ Recommended  
Time just the final successful request.

B. Total time including all retry waits  
Sum up the time from first attempt to final success, including the exponential backoff waits.

C. Other (please describe)

**Why B:** The docstring says "the seconds the call took, including any retries", so we should measure from the start of the first attempt to the end of the successful one, capturing the full user-visible latency.

Actually, re-reading: **B is correct** per the docstring.

[Answer]:
B. Total time including all retry attempts and waiting periods. Start the timer before the first attempt.
---

## Question 3: Which exceptions should trigger a retry?
When a call to Gemini fails, should we retry on:

**A. All exceptions** ✓ Recommended  
Catch any exception and retry, since network issues, API errors, or rate limits can all be transient.

B. Only specific exceptions (e.g., network errors)  
Retry only known transient failures.

C. Other (please describe)

**Why A:** The module's goal is reliability, and the tests show RuntimeError with "503 The model is overloaded" as an example, but other transient issues exist. After 3 attempts, we raise GeminiAPIError anyway.

[Answer]:
A. Retry any exception from the Gemini call. Make at most 3 attempts in total, waiting 1 second and then 2 seconds between attempts.
---

## Question 4: Token count missing from response
If `usage_metadata` is None or missing expected fields, should we:

**A. Return zeros for the token counts**  
Default to `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`.

**B. Raise GeminiAPIError** ✓ Recommended  
This is an unexpected API contract violation; treat as an error.

C. Other (please describe)

**Why B:** The requirement says "never estimate or invent them: LangSmith's cost comes from these numbers." Missing token data means we can't report accurate costs, which violates the requirement.

[Answer]:
Do not handle missing usage_metadata or token fields specially. Read the token counts directly from Gemini's usage_metadata. Never estimate or invent token counts.
---

## Question 5: Final exception message in GeminiAPIError
When all 3 attempts fail, the error message should:

**A. Include details from the last exception**  
E.g., "Gemini API failed after 3 attempts: 503 The model is overloaded"

**B. Use a generic message** ✓ Recommended  
E.g., "Gemini API failed after 3 attempts"

C. Other (please describe)

**Why B:** The rule says "raise GeminiAPIError with a short message", and handler.py shows the user a friendly generic message anyway. We can log the details but keep the exception message simple.

[Answer]:
B. Use a short generic message such as 'Failed to reach Gemini after 3 attempts'. Do not log API keys or settings.
---

## Assumptions

1. **Tenacity decorator usage:** We'll use tenacity's `@retry` decorator on a helper function that makes the actual API call, since the duration measurement needs to wrap all retry attempts.

2. **API key validation:** We assume `os.getenv("GEMINI_API_KEY")` returns a valid key from `.env`. If it's None or empty, the genai.Client will fail, and we'll retry and eventually raise GeminiAPIError.

3. **Response structure:** We assume Gemini's response object has `.text` for the reply and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` attributes as shown in the test's FakeClient.

4. **Model name:** We use the given `MODEL_NAME = "gemini-3.5-flash-lite"` without change.
