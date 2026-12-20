# Module 5 execution plan

## Files to change

### 1. `links.py` — implement the four functions
- `sign(payload, key)`: compute HMAC-SHA256 and return as 64-character hex string
- `make_token(claim_id, decision, expires_at, key)`: build the four-part token with signature
- `check_token(token, key, now)`: validate form, verify signature with timing-safe comparison, check expiry
- `record_decision(conn, claim_id, new_status)`: guarded UPDATE with row count check

**Order:** Implement in sequence (sign → make_token → check_token → record_decision) since each builds on the previous or is tested independently.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module5.py` after implementing all four functions — the locked tests verify every requirement.

2. **Regression tests:** `uv run pytest` to confirm earlier modules still work.

3. **Integration test:** `uv run approvals.py list` to see a waiting claim with links, then `uv run approvals.py decide "<link>"` twice to verify first-click-wins behavior.

4. **Code quality:** `uv run check.py` to verify style, type hints, and docstrings.

## What we will not do

- We will not change any file other than `links.py` (the given files `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked).

- We will not add logging or print statements that could leak the secret key.

- We will not add extra tests to `tests/test_module5.py` (it is locked); any additional tests would go in a new file, but none are needed for this module's requirements.

- We will not modify the database schema or add new tables (the existing claims and approval_requests tables have everything needed).

- We will not change how `approvals.py` manages transactions or the secret key (it already handles these correctly).
