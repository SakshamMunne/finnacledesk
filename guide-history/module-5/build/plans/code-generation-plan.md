# Module 5 code generation plan

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Convert payload string to UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return digest as lowercase hex string using `.hexdigest()`
- [x] Verify: should return exactly 64 characters, all in `0-9a-f`

## Step 2: Implement make_token()
- [x] Build the unsigned part: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(unsigned_part, key)` to get the signature
- [x] Return `f"{unsigned_part}.{signature}"`
- [x] Verify: token should have four dot-separated parts

## Step 3: Implement check_token()
- [x] Strip whitespace from token and handle empty/whitespace-only input (return invalid)
- [x] Split token on `.` and verify exactly 4 parts (return invalid if not)
- [x] Extract `claim_id`, `decision`, `expires_at_str`, `provided_signature` from parts
- [x] Validate claim_id matches pattern `EXP-\d+` using regex (return invalid if not)
- [x] Validate decision is `"approve"` or `"reject"` (return invalid if not)
- [x] Validate expires_at_str is all digits (return invalid if not)
- [x] Validate provided_signature is exactly 64 characters and all hex `0-9a-f` (return invalid if not)
- [x] Compute expected signature by calling `sign()` on first three parts
- [x] Compare signatures using `hmac.compare_digest(expected, provided)` — never `==`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expires_at_str to int and check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 4: Implement record_decision()
- [x] Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Get the row count from cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided or not waiting)
- [x] Do NOT call `conn.commit()` — the caller manages the transaction

## Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` — all tests must pass
- [x] Run `uv run pytest` — all earlier module tests must still pass
- [x] Run `uv run approvals.py list` — should show a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve_link>"` — should print "Decision recorded: approved"
- [x] Run the same decide command again — should print "Decision already recorded"
- [x] Run `uv run check.py` — all checks must pass
