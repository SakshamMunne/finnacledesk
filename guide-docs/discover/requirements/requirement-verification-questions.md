# Module 5: Requirements verification questions

## Question 1: Claim ID pattern validation
When checking token form, should `check_token()` validate that claim_id matches the exact pattern `EXP-` followed by digits (e.g., `EXP-0035`), or should it accept any claim_id string as long as the token has four dot-separated parts?

**Options:**
A. Validate the exact pattern `EXP-\d+` (match the test's example and approvals.py's pattern)  
B. Accept any non-empty string for claim_id  
C. Only check that claim_id is present (non-empty) but don't enforce a pattern  
D. Other (please describe)

**Recommended:** A — The test file and `approvals.py` both show claim IDs follow the `EXP-\d+` pattern. Validating this catches malformed tokens early.

[Answer]:A

---

## Question 2: Token expiry boundary
The docstring says "expired" when "now is at or after the expiry". Should the token be considered expired when `now == expires_at`?

**Options:**
A. Yes, expired when `now >= expires_at` (matches the docstring "at or after")  
B. No, expired only when `now > expires_at` (allow use at the exact expiry second)  
C. Other (please describe)

**Recommended:** A — The docstring explicitly says "at or after", and the test checks both boundaries.

[Answer]:A

---

## Question 3: Empty or whitespace-only tokens
When `check_token()` receives an empty string or whitespace-only string, should it return `("invalid", "", "")` immediately?

**Options:**
A. Yes, treat empty/whitespace as invalid before parsing  
B. Let the parsing fail naturally (split on "." will not produce four parts)  
C. Other (please describe)

**Recommended:** A — Fail fast for obviously invalid input; this is clearer and matches the test's expectation.

[Answer]:A

---

## Question 4: Signature length validation
Should `check_token()` explicitly check that the signature part is exactly 64 hexadecimal characters before computing the expected signature?

**Options:**
A. Yes, check length is 64 and all characters are `0-9a-f` before signature comparison  
B. Only check that all characters are hex; length will be validated by signature mismatch  
C. Skip validation; just compare signatures (mismatch will catch invalid lengths)  
D. Other (please describe)

**Recommended:** A — The docstring specifies "64 hex characters", and explicit validation makes the code clearer about what it expects.

[Answer]:A

---

## Question 5: record_decision error handling
If the UPDATE in `record_decision()` succeeds but affects 0 rows (claim not in `manager_review` status), should the function return False immediately, or should it re-raise any database errors?

**Options:**
A. Return False when rowcount is 0; let any database exceptions propagate  
B. Catch and log database errors, then return False  
C. Other (please describe)

**Recommended:** A — The function's contract is simple: return True if first click, False otherwise. Let the caller (`approvals.py`) handle exceptions since it manages the transaction.

[Answer]:A

---

## Assumptions

1. **Key format:** The secret key passed to `sign()`, `make_token()`, and `check_token()` is always 32 bytes (256 bits), as created by `approvals.py`.

2. **Decision values:** The `decision` parameter in `make_token()` and returned by `check_token()` will only ever be `"approve"` or `"reject"` (enforced by the token pattern and `approvals.py`).

3. **Expiry format:** The `expires_at` parameter is always a positive integer representing seconds since the Unix epoch (1970-01-01 UTC).

4. **Database connection:** The `conn` parameter in `record_decision()` is always an open, valid SQLite connection with foreign keys enabled and a transaction already started (managed by `approvals.py`).

5. **Status transition:** A claim in `manager_review` status can only be changed to `approved` or `rejected` by the manager; no other status transitions happen through `record_decision()`.

---

**Please fill in [Answer]: for each question above, then I'll write the requirements document.**
