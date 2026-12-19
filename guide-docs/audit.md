# Module 4 Audit Trail

## Start, 2026-12-19T15:09:15Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (new module), read the given files to understand the contract and tests.
**Decision:** Starting Module 4 Requirements stage.


## Requirements, 2026-12-19T15:14:17Z
**Student said:** "approve and continue"
**Done:** Questions approved with recommended options.
**Decision:** Writing requirements.md now.


## Execution Plan, 2026-12-19T15:16:06Z
**Student said:** "approve to continue"
**Done:** Requirements approved.
**Decision:** Writing execution plan now.


## Code Generation Plan, 2026-12-19T15:17:25Z
**Student said:** "approve to continue"
**Done:** Execution plan approved.
**Decision:** Writing code generation plan now.


## Code and Test Run, 2026-12-19T15:18:24Z
**Student said:** "aprrove and continue"
**Done:** Code generation plan approved.
**Decision:** Writing code now, will tick checkboxes as each step completes.


## Finish, 2026-12-19T15:25:01Z
**Student said:** "Approve and continue"
**Done:** Code and tests complete, all checks passed.
**Decision:** Writing Finish entry in audit.md, updating guide-state.md, then staging files for commit.


---

## Module 4: Finish Summary

### What Was Built

Implemented `decide_claim()` in `claim_rules.py` with three financial rules that decide whether an expense claim is approved, refused, or sent to a manager:

**FIN-001 (Meal Limit):** Checks if the claim amount is within the meal limit for the employee's grade (Grade 1: ₹1,500, Grade 2: ₹2,000, Grade 3: ₹2,500). Unknown grades or amounts over the limit go to manager review.

**FIN-003 (Deadline):** Checks if the expense is at most 30 days old. Claims 31+ days old are refused with decided_by "FIN-003".

**FIN-008 (Duplicates):** Detects if an earlier claim has the same vendor and date. Vendors are normalized (lowercase, stripped, single spaces) and stored in a set for O(1) lookup. Duplicates are refused with decided_by "FIN-008" and take priority over deadline refusals.

### Design Choices

**Pure function:** No AI calls, no file reads, no database access, no system clock. Everything arrives as arguments, making the function testable and impossible to fool with crafted input.

**Conservative on approval:** Anything unclear (over limit, unknown grade, any unexpected state) goes to manager review, never to automatic approval. Only claims that clearly pass all three rules are approved.

**Detailed checks:** Each rule returns a check dict with rule_id, name, what was compared (the actual values and logic), and whether it passed. This transparency helps employees understand the decision.

**Efficient duplicate detection:** The set of (vendor, date) pairs is built once from earlier_claims. Each duplicate check is then a single O(1) lookup, regardless of how many earlier claims exist.

### Test Results

**Module 4 tests:** 11/11 passed in 0.03s
- `test_a_claim_that_passes_all_three_rules_is_approved`: approved with AUTO-001
- `test_exactly_at_the_meal_limit_passes`: ₹2,500 for grade 3 passes
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: ₹2,501 → manager review
- `test_the_limit_depends_on_the_grade`: different grades have different limits
- `test_no_known_limit_for_the_grade_goes_to_the_manager`: empty grade → manager review
- `test_thirty_days_old_passes`: 30 days passes
- `test_thirty_one_days_old_is_refused_by_fin_003`: 31 days refused
- `test_a_duplicate_is_refused_by_fin_008`: same vendor + date refused
- `test_same_vendor_on_another_day_is_not_a_duplicate`: different date OK
- `test_a_duplicate_wins_over_the_deadline`: FIN-008 priority over FIN-003
- `test_each_check_says_what_was_compared`: all checks have detailed `checked` strings

**All tests:** 43/43 passed in 33.29s (all earlier modules still working)

**Manual RC-14 test:** Approved automatically (AUTO-001)
- Receipt: UDUPI CORNER, 2026-12-08, ₹1,800
- FIN-001: ₹1,800 within grade 3 limit of ₹2,500 ✓
- FIN-003: 1 day old, within 30-day deadline ✓
- FIN-008: Not a duplicate ✓
- AUTO-001 guardrails: meal category, no order text, within ₹2,000 auto-approval limit ✓

**Code quality:** 8/8 checks passed in check.py

### Files Changed

- `claim_rules.py`: Implemented `decide_claim()` function (was a NotImplementedError stub, now 90+ lines of decision logic)

### Files Created (Documentation)

- `guide-docs/guide-state.md`: Tracks current stage and progress
- `guide-docs/audit.md`: Complete audit trail with timestamps
- `guide-docs/discover/requirements/requirement-verification-questions.md`: 6 questions and 6 assumptions
- `guide-docs/discover/requirements/requirements.md`: 5 functional requirements, 3 guardrails, test mapping
- `guide-docs/discover/plans/execution-plan.md`: Files to change, tests to run, what not to do
- `guide-docs/build/plans/code-generation-plan.md`: 9 steps with checkboxes (all ticked)

### Why This Matters

An AI model can be fooled. We found a receipt with text saying "pre-approved" and "pay now" printed on it. If the decision were made by an AI reading the receipt, it might approve the claim just because the receipt says so.

By making the decision in pure Python code that only looks at facts (amount, date, vendor, grade), we can't be fooled. The AI reads the receipt to get those facts, but the approval decision happens in code that can't be talked into anything.

This separation is how you make AI systems safe to trust with money: AI for perception (reading receipts, understanding questions), code for decisions (rules, limits, refusals).


## Finish (continued), 2026-12-19T15:28:29Z
**Student said:** "i have added the answer"
**Done:** Student filled in all question answers (all chose option A, the recommended options). Re-staged the questions file.
**Decision:** Ready for commit. Waiting for student's commit message.
