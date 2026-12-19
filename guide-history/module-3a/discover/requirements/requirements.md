# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool that returns an employee's expense claims from CSV data. The tool prevents employees from accessing other employees' claims by reading the asker's identity from the system, not from AI model arguments.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` is declared in `finnacle_mcp_server/server.py` using FastMCP's `@mcp.tool()` decorator.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero-Input Interface
The tool accepts no parameters. A Pydantic model with no fields validates the input schema is empty.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms the tool's inputSchema has no properties.

### FR3: Secure Asker Identification
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker_id is present, the tool raises an error containing the word "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` confirms the error response.

### FR4: Claims Filtering
The tool reads `data/expense_claims.csv` and returns only rows where `employee_id` matches the asker_id. If the asker_id has no claims or doesn't exist, return an empty list.

**Test:** 
- `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.
- `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.
- `uv run tools_check.py --as E017` shows EXP-0033 only.

### FR5: Newest First Ordering
Claims are sorted by `submitted_on` date in descending order (newest first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` verifies E012's claims are ordered [EXP-0031, EXP-0027].

### FR6: Complete Field Set
Each returned claim contains all fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Dates are YYYY-MM-DD strings, amounts are numbers as they appear in CSV.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` verifies all eight fields are present and expense_date is "2026-12-07".

### FR7: AI-Readable Description
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

**Test:** Manual review of the docstring in `server.py`.

## Guardrails

### G1: No Cross-Employee Access
An employee can never retrieve another employee's claims. The tool filters by asker_id, which comes from the system (_meta), never from model-generated arguments.

**Enforcement:** The tool has no input parameters (FR2), so the AI model cannot specify an employee_id. The asker_id is read from meta (FR3), which the model cannot manipulate.

**Test:** All tests in test_module3a.py verify isolation: E017 sees only their claim, E012 sees only their claims.

### G2: No stdout Contamination
The tool logs to stderr only. Any print to stdout breaks the MCP protocol.

**Enforcement:** Use `logger.info()` which writes to stderr, never `print()`.

**Test:** `uv run tools_check.py --as E017` completes successfully, proving the MCP connection works.

## Non-Goals (Out of Scope for Module 3a)

- Agent logic to decide when to call this tool (Module 3b)
- Filtering claims by status, date range, or amount
- Aggregation or summary statistics
- Writing or updating claims
- Reading employee details from employees.csv (not needed for this tool)
