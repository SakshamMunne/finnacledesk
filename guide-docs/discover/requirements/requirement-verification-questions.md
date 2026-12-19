# Requirement Verification Questions: Module 4

## Questions

### 1. Date comparison format
**Question:** The claim's `expense_date` arrives as a string "YYYY-MM-DD". Should I convert it to a `datetime.date` object inside `decide_claim()` for comparison with `today`?

**Options:**
- A. Yes, convert the string to `datetime.date` inside `decide_claim()` (recommended)
- B. Expect the caller to send expense_date as a date object
- C. Compare as strings (not recommended per the rules)
- D. Other (please describe)

**Why A is recommended:** The docstring says expense_date is "YYYY-MM-DD", which means a string. The rule says compare dates as dates, so we convert inside the function. This keeps the function self-contained.

[Answer]:A

---

### 2. Vendor normalization details
**Question:** When normalizing vendors to compare them (ignoring capitals and extra spaces), should "Cafe  Aroma" become "cafe aroma" (lowercase, single spaces)?

**Options:**
- A. Yes, lowercase with single spaces between words (recommended)
- B. Uppercase with single spaces
- C. Just remove extra spaces, keep original case
- D. Other (please describe)

**Why A is recommended:** Lowercase is a standard normalization. Single spaces handles "Cafe  Aroma" matching "CAFE AROMA". Strip leading/trailing spaces too.

[Answer]:A

---

### 3. Check order in the result
**Question:** Should the checks list in the result always have FIN-001, FIN-003, FIN-008 in that order, even if a rule fails early?

**Options:**
- A. Yes, always run all three checks and return them in order (recommended)
- B. Stop checking after the first failure
- C. Other (please describe)

**Why A is recommended:** The test `test_each_check_says_what_was_compared` iterates over all checks. Also, showing all checks helps the employee understand what was evaluated, even if one failed.

[Answer]:A

---

### 4. Exact age calculation for deadline
**Question:** For the 30-day deadline, if today is Dec 9 and expense is Nov 9, is that exactly 30 days old and should it pass?

**Options:**
- A. Yes, (today - expense_date).days <= 30 passes (recommended)
- B. Must be strictly less than 30 days
- C. Other (please describe)

**Why A is recommended:** The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" which means <= 30 days is good.

[Answer]:A

---

### 5. Empty or unknown grade handling
**Question:** If the employee's grade is an empty string "" or not found in the meal_limit dictionary, what should happen?

**Options:**
- A. Go to "manager_review" with decided_by "" (recommended)
- B. Refuse the claim
- C. Use a default limit
- D. Other (please describe)

**Why A is recommended:** The rule says "anything not clearly fine" goes to manager review. No known limit means we can't approve automatically. The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]:A

---

### 6. Result when all checks pass
**Question:** When all three rules pass (meal limit OK, within deadline, not duplicate), what should `decided_by` be?

**Options:**
- A. "AUTO-001" (recommended)
- B. "FIN-001" (the last rule that passed)
- C. "" (empty string)
- D. Other (please describe)

**Why A is recommended:** The test `test_a_claim_that_passes_all_three_rules_is_approved` expects `decided_by` to be "AUTO-001". This matches the docstring which says approved with AUTO-001.

[Answer]:A

---

## Assumptions

1. **Date format is consistent:** The `expense_date` string is always valid "YYYY-MM-DD" format. We won't handle parse errors.

2. **Earlier claims format:** Each claim in `earlier_claims` has "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

3. **Amount is a number:** The `amount` in the claim is already a float or int, not a string.

4. **Rules structure is consistent:** The `rules` dict always has the structure shown in the tests: `{"meal_limit": {grade: amount, ...}, "max_age_days": int}`.

5. **Duplicate check is case-insensitive and space-insensitive only:** We normalize only capitals and spaces. We don't handle typos, abbreviations, or different spellings of the same vendor.

6. **Checks must have specific fields:** Each check dict needs `rule_id`, `name`, `checked` (a string explaining what was compared), and `passed` (boolean).
