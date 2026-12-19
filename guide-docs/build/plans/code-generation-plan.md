# Code Generation Plan: Module 4

## File: `claim_rules.py`

### Step 1: Import datetime.date if not already imported
- [x] Check if `datetime.date` is imported (it is, from the existing import line)
- [x] No action needed, the import already exists

### Step 2: Parse and prepare input data
- [x] Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object using `date.fromisoformat()`
- [x] Extract values: `employee_grade`, `claim_amount`, `claim_vendor`, `expense_date_obj`
- [x] Extract rule parameters: `meal_limits` dict and `max_age_days` from `rules`

### Step 3: Build the duplicate detection set
- [x] Create an empty set `earlier_pairs`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize the vendor (lowercase, strip, collapse multiple spaces to single space)
- [x] Parse the earlier expense_date to a `datetime.date` object
- [x] Add tuple `(normalized_vendor, date_obj)` to the set
- [x] This set is built once before any checks

### Step 4: Implement FIN-001 meal limit check
- [x] Get the meal limit for the employee's grade from `meal_limits.get(employee_grade)`
- [x] If grade not found, limit is `None`
- [x] Check passes if limit exists and `claim_amount <= limit`
- [x] Build check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal expense within grade limit"
  - `checked`: String showing the amount, grade, and limit (or "no limit" if grade unknown)
  - `passed`: boolean result

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date_obj).days`
- [x] Check passes if `age_days <= max_age_days`
- [x] Build check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Expense within deadline"
  - `checked`: String showing the expense date, today, and age in days vs limit
  - `passed`: boolean result

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor the same way (lowercase, strip, collapse spaces)
- [x] Create lookup pair: `(normalized_claim_vendor, expense_date_obj)`
- [x] Check passes if the pair is NOT in `earlier_pairs` set
- [x] Build check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate claim"
  - `checked`: String showing the vendor and date being checked
  - `passed`: boolean result

### Step 7: Determine the decision and decided_by
- [x] If FIN-008 check failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 check failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Else (FIN-001 failed or any other issue): `decision = "manager_review"`, `decided_by = ""`

### Step 8: Build and return the result
- [x] Create checks list with the three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] Return dict with keys: `decision`, `decided_by`, `checks`

### Step 9: Run tests
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run manual RC-14 receipt test and verify auto-approval
- [x] Run `uv run check.py` and verify all checks pass

## Helper Function (Optional)

Create a helper function `_normalize_vendor(vendor: str) -> str` to avoid repeating normalization logic:
- [x] Strip leading/trailing whitespace
- [x] Convert to lowercase
- [x] Collapse multiple spaces to single space using `" ".join(vendor.split())`
- [x] Use this in both duplicate set building and duplicate checking
