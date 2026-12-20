# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement the `decide_claim()` function in `claim_rules.py` that decides whether an expense claim should be approved, refused, or sent to a manager, using three financial rules in pure Python. This function cannot be fooled by receipts containing text that tries to influence the AI, because the decision is made entirely in code based on facts.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function must check if the claim amount is at or below the meal limit for the employee's grade. The limit comes from `rules["meal_limit"]` which maps grade strings ("1", "2", "3") to rupee amounts. If the grade is not in the dictionary, or the amount exceeds the limit, the check fails.

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2500 for grade 3 passes; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2501 goes to manager review.

### FR-2: Check the 30-day deadline (FIN-003)
The function must check if the expense date is at most `rules["max_age_days"]` calendar days before `today`. An expense exactly 30 days old passes; 31 days old is refused. Date comparison must use `datetime.date` objects, not strings.

**Test:** `test_thirty_days_old_passes` verifies Dec 9 minus Nov 9 (30 days) passes; `test_thirty_one_days_old_is_refused_by_fin_003` verifies Nov 8 (31 days) is refused with decided_by "FIN-003".

### FR-3: Detect duplicates (FIN-008)
The function must refuse a claim if any claim in `earlier_claims` has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". Build a set of normalized (vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies a duplicate is refused with decided_by "FIN-008"; `test_same_vendor_on_another_day_is_not_a_duplicate` verifies different dates don't match.

### FR-4: Return the correct decision and decided_by
- **Refused:** If FIN-008 (duplicate) fails, return decision "refused" with decided_by "FIN-008". If FIN-003 (deadline) fails (and not a duplicate), return "refused" with decided_by "FIN-003". Duplicates take priority over deadline failures.
- **Approved:** Only if all three rules pass, return decision "approved" with decided_by "AUTO-001".
- **Manager review:** Anything else (over meal limit, no known grade, unknown decision state) returns "manager_review" with decided_by "".

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies unknown grades go to manager review; `test_a_duplicate_wins_over_the_deadline` verifies FIN-008 takes priority.

### FR-5: Include detailed checks in the result
Return a list `checks` with one dict per rule, in order: FIN-001, FIN-003, FIN-008. Each check has `rule_id`, `name` (a short description), `checked` (a string explaining what was compared), and `passed` (boolean). All three checks run even if one fails, so the result shows the complete evaluation.

**Test:** `test_each_check_says_what_was_compared` verifies every check has a non-empty `checked` string and a boolean `passed` field.

## Guardrails (what must never happen)

**G-1: No external dependencies**  
`decide_claim()` must not call any AI, read any files, access any database, or check the system clock. Everything it needs arrives as function arguments. This makes the function pure, testable, and impossible to fool with crafted input text.  
**Enforced by:** The function signature accepts all inputs as arguments. Tests run with no keys, no network, no file access.

**G-2: Conservative on approval**  
The function must never approve a claim that isn't clearly fine. Over the limit → manager review. Unknown grade → manager review. Any doubt → manager review, never approval.  
**Enforced by:** Explicit checks in the code for each condition. The tests verify edge cases like ₹2501 (one rupee over), empty grade, and unknown states go to manager review.

**G-3: Rule priority is consistent**  
When multiple rules fail, the decision uses a fixed priority: FIN-008 (duplicate) beats FIN-003 (deadline). This ensures the same claim always gets the same decision.  
**Enforced by:** The function checks in order and returns as soon as a refusal rule triggers. Tests verify priority with `test_a_duplicate_wins_over_the_deadline`.

## How Requirements Will Be Tested

| Requirement | Test Method |
|-------------|-------------|
| FR-1 (meal limit) | `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade` |
| FR-2 (deadline) | `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` |
| FR-3 (duplicates) | `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate` |
| FR-4 (decision logic) | `test_a_claim_that_passes_all_three_rules_is_approved`, `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_a_duplicate_wins_over_the_deadline` |
| FR-5 (checks detail) | `test_each_check_says_what_was_compared` |
| G-1 (pure function) | Function signature, all tests run with no external resources |
| G-2 (conservative) | Edge case tests for unknown grade, over-limit amounts |
| G-3 (priority) | `test_a_duplicate_wins_over_the_deadline` |
| Integration | `uv run ask.py` with RC-14 receipt, then file it, should auto-approve |
| All code quality | `uv run check.py` passes |
