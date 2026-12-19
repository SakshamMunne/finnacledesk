# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What changes:** Replace the `NotImplementedError` in `decide_claim()` with the full implementation of the three rules.

**Why:** This is the only file that needs changes. The function is currently a stub that raises an error. We'll fill it with:
- Date conversion from string to `datetime.date` for the expense_date
- FIN-001: Check if claim amount is within or at the meal limit for the employee's grade
- FIN-003: Check if expense date is within the max_age_days deadline
- FIN-008: Check for duplicates using a set of normalized (vendor, date) pairs
- Decision logic that returns refused for duplicates or late claims, approved for passing all rules, manager_review for anything unclear
- Detailed checks list showing what each rule compared

## Tests to Run

### 1. `uv run pytest tests/test_module4.py`
**What it tests:** All 11 tests for `decide_claim()` logic:
- Meal limits (at limit, over limit, by grade, unknown grade)
- Deadline (30 days pass, 31 days refuse)
- Duplicates (same vendor and date, different dates OK)
- Decision priorities and check details

**Expected result:** 11 passed

### 2. `uv run pytest`
**What it tests:** All tests from earlier modules plus Module 4.

**Expected result:** All tests pass (Module 1, 2, 3a, 3b, and 4)

### 3. Manual test with receipt RC-14
**Commands:**
```
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```

**Expected result:** "Approved automatically (AUTO-001)" message showing the claim passed all rules and desk guardrails.

### 4. `uv run check.py`
**What it tests:** Code quality checks (style, imports, type hints).

**Expected result:** Every line PASS

## What We Will NOT Do

- Change any other files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, `tests/test_module4.py` are given and locked)
- Add AI calls, file reads, database queries, or clock access inside `decide_claim()`
- Handle edge cases beyond what the tests require (like invalid date formats or missing fields)
- Add extra validation or guardrails (those belong in `claim_decision.py` which already handles them)
- Create additional test files (the locked tests are sufficient; we could add more but it's not required)

## Implementation Order

1. Parse the expense_date string to a `datetime.date` object
2. Build the duplicate detection set from earlier_claims (normalize vendors)
3. Implement FIN-001 (meal limit check)
4. Implement FIN-003 (deadline check)
5. Implement FIN-008 (duplicate check)
6. Implement decision logic (refused for FIN-008 or FIN-003, approved for all pass, manager_review otherwise)
7. Build and return the checks list with details
8. Run tests and verify
