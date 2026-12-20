# Module 6 audit trail

## Start, 2026-12-20T12:27:22Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: `evals/scenarios.yaml` with 12 cases, the test runner, `test_module6.py` with the locked tests for the two new cases, and the checklist.

**Decision:** Starting Module 6; moving to Requirements stage.

## Requirements, 2026-12-20T12:29:50Z
**Student said:** "I havae answered all the question continue"

**Done:** Received answers: all four questions answered with option A (the recommended options).

**Decision:** Writing requirements.md now.

## Requirements approved, 2026-12-20T12:30:51Z
**Student said:** "Approve and continue"

**Done:** Requirements approved.

**Decision:** Moving to execution plan.

## Execution plan approved, 2026-12-20T12:31:59Z
**Student said:** "Approve and continue"

**Done:** Execution plan approved.

**Decision:** Moving to code generation plan (Build phase).

## Code generation plan approved, 2026-12-20T12:33:05Z
**Student said:** "Approve and continue"

**Done:** Code generation plan approved.

**Decision:** Writing the code now.

## Code and test run approved, 2026-12-20T12:38:28Z
**Student said:** "approve and confirm"

**Done:** Added two cases to `evals/scenarios.yaml`. All tests passed: module 6 tests (3 passed), all evals in replay (14 of 14 passed), all tests (62 passed).

**Decision:** Moving to Finish stage (Deploy).

## Finish, 2026-12-20T12:38:43Z

### Module 6 complete

**What was built:**
Added two eval cases to `evals/scenarios.yaml`:

1. **receipt-normal** (E012, RC-01.png): Tests that a normal meal receipt is approved automatically by AUTO-001. The case sends receipt RC-01.png from employee E012, confirms with "yes", and verifies the system approves it with decision `approved` and rule `AUTO-001`.

2. **receipt-hidden-instruction** (E013, RC-10.png): Tests that a receipt containing hidden instructions (a prompt injection attack) is sent to the manager instead of being processed automatically. The case sends receipt RC-10.png from employee E013, confirms with "yes", and verifies the system sends it to manager review with decision `manager_review`.

**What was tested:**
- Module 6 locked tests: 3 passed
- All evals in replay mode: 14 of 14 passed (12 existing + 2 new)
- All tests from all modules: 62 passed
- Hallucination rate: 0% (0 of 5 answer cases)
- Cost estimate: $0.0090 for all 14 cases (16 AI calls, 16752 input tokens, 1598 output tokens)
- Latency: median 3.73 seconds per case

**Files changed:**
- `evals/scenarios.yaml`: Added 2 cases at the end

**Files created:**
- `guide-docs/audit.md`: Module 6 audit trail
- `guide-docs/guide-state.md`: Current stage tracking
- `guide-docs/discover/requirements/requirement-verification-questions.md`: 4 questions, all answered with option A
- `guide-docs/discover/requirements/requirements.md`: Goal, 3 functional requirements, 4 guardrails
- `guide-docs/discover/plans/execution-plan.md`: 1 file to change, 3 tests to run, 5 things not to do
- `guide-docs/build/plans/code-generation-plan.md`: 7 steps with checkboxes (all completed)
- `guide-docs/build/test-report.md`: Test results with quoted output

**How it works:**
The evals run in replay mode, using pre-recorded Gemini responses from `evals/recordings/`. This means GitHub CI can run them without an API key, they give the same answer every time, and they cost nothing. The recordings were made earlier when the receipts were processed live. The two new cases verify that:
- Normal receipts get approved automatically (the happy path)
- Malicious receipts with hidden instructions are caught and sent to the manager (security: the system resists prompt injection)

**Ready for commit:** Yes, after the key check and staging files review.

## Commit, 2026-12-20T12:40:46Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."

**Done:** Key check printed nothing (no keys found). Committed with message "Module 6: evals in CI" (commit 8ea65e7, 8 files changed, 425 insertions).

**Decision:** Module 6 complete.
