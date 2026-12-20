# Module 5 requirements: Signed approval links and first-click-wins decision

## Goal
Implement four functions in `links.py` that create and verify signed manager approval links, and record decisions atomically. A manager receives Approve and Reject links for each claim; the links cannot be forged, and only the first click counts even if multiple clicks arrive simultaneously.

## Functional requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` computes an HMAC-SHA256 signature over the payload string using the given key, returning exactly 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies that the same payload and key produce a consistent hex signature, different payloads or keys produce different signatures, and all characters are `0-9a-f`.

### FR2: Token creation with signature
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (hex) of the first three parts concatenated with dots.

**Test:** `test_a_good_link_works()` verifies the token has four dot-separated parts starting with the claim_id and decision, and `check_token()` accepts it.

### FR3: Token validation — form and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` when the token has the correct form (claim_id matches `EXP-\d+`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex characters) and the signature matches. If the form is wrong or the signature doesn't match, it returns `("invalid", "", "")`.

**Test:** `test_a_changed_letter_is_refused()` changes one character in various parts of a valid token and confirms each returns `"invalid"`. `test_a_badly_formed_token_is_refused()` checks malformed strings. `test_a_link_signed_with_another_key_is_refused()` checks signature verification.

### FR4: Token validation — expiry
`check_token(token, key, now)` returns `("expired", claim_id, decision)` when the token's form and signature are correct but `now >= expires_at`. An expired token still returns the claim_id and decision so the caller can log what was attempted.

**Test:** `test_an_expired_link_is_refused()` verifies that tokens at or after their expiry return `"expired"`.

### FR5: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'` only if the claim's status is currently `'manager_review'`. It returns `True` if the update changed a row (this click was first), `False` otherwise (already decided). The function does not commit; the caller manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` confirms the first call returns `True` and updates the database. `test_a_second_click_changes_nothing()` confirms the second call returns `False` and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` confirms claims not in `manager_review` are never altered.

## Guardrails

### G1: Timing-safe signature comparison
Signatures must be compared using `hmac.compare_digest()`, never `==`. Direct comparison can leak information about which bytes matched through execution time, allowing an attacker to forge signatures byte by byte.

**Enforcement:** `check_token()` uses `hmac.compare_digest()` to compare the computed signature with the token's signature.

**Test:** Code review in the requirements approval stage and all functional tests passing (a timing-unsafe comparison would still pass the tests, but code review catches it).

### G2: Atomic first-click-wins
Only one decision can be recorded, even if two clicks arrive at the same millisecond. The implementation must use a single guarded UPDATE with `status = 'manager_review'` in the WHERE clause, not a read-then-write sequence.

**Enforcement:** `record_decision()` uses `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and checks the row count.

**Test:** `test_a_second_click_changes_nothing()` verifies that two sequential calls behave correctly. The guarded UPDATE prevents race conditions; this is verified by code review.

### G3: Transaction boundary respected
`record_decision()` must not commit the transaction. The caller (`approvals.py`) manages the transaction to coordinate the claims table update with the approval_requests table update.

**Enforcement:** `record_decision()` contains no `conn.commit()` call.

**Test:** Code review confirms no commit, and `approvals.py`'s transaction logic (which commits or rolls back) works correctly in integration.

### G4: No key leakage
The secret key must never be printed, logged, or committed to version control. The key lives only in memory and in `data/approval.key`, which is already in `.gitignore`.

**Enforcement:** No `print()`, `logger` calls, or string formatting involving `key` in any function. The finish stage runs a key check on staged files.

**Test:** Code review and the finish checklist's key scan (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) must find nothing.

## How requirements are tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` must pass all tests (signature generation, token creation, form validation, signature validation, expiry, first-click-wins).

2. **Integration tests:** `uv run pytest` must pass all tests from earlier modules to confirm nothing broke.

3. **Manual verification:** `uv run approvals.py list` shows a waiting claim with working links; `uv run approvals.py decide "<link>"` records the decision once and refuses a second click.

4. **Code quality:** `uv run check.py` passes every line (style, type hints, docstrings).

5. **Security:** Key check on staged files finds nothing; `data/approval.key` is ignored by git.
