# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-19T10:46:04Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code and structure. Created guide-docs folders and state file.
**Decision:** Starting Module 3a, moving to Requirements stage.

## Requirements, 2026-12-19T11:01:36Z
**Student said:** "I've answered all the questions. Please continue"
**Done:** Wrote requirements.md with 7 functional requirements and 2 guardrails.
**Decision:** Requirements approved, proceeding to Execution Plan.

## Execution Plan, 2026-12-19T11:11:48Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote execution-plan.md specifying changes to server.py only.
**Decision:** Execution plan ready for approval.

## Code Generation Plan, 2026-12-19T11:16:36Z
**Student said:** "Approve ands continue"
**Done:** Wrote code-generation-plan.md with 10 steps and checkboxes.
**Decision:** Code generation plan ready for approval.

## Code and Test Run, 2026-12-19T11:19:55Z
**Student said:** "approve"
**Done:** Implemented get_my_expense_claims tool in server.py with all 8 fields, zero inputs, asker from meta, CSV reading, filtering, and sorting. All tests pass: pytest (7 passed), tools_check for E017 and E012, and check.py (8/8).
**Decision:** Code and test run complete, ready for Finish stage.

## Finish, 2026-12-19T11:21:17Z
**Student said:** "approve and continue"
**Done:** Module 3a complete. Added secure expense claims tool to MCP server. Tool reads asker from system meta (never from model), returns only that employee's claims, sorted newest first. All 7 tests pass, tools_check confirms isolation, check.py 8/8 passed.
**Decision:** Module 3a finished successfully.
