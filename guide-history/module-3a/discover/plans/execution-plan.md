# Execution Plan - Module 3a: Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**What goes in:**
- Import `csv` and `Path` from pathlib
- Empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Tool function decorated with `@mcp.tool()`
- Docstring describing return format for the AI model
- Read asker_id from meta with error handling
- Read and parse `data/expense_claims.csv`
- Filter claims by asker_id
- Sort by submitted_on descending
- Return as JSON string
- Log the call to stderr

**Order:** After `search_handbook` function, before the module 3a comment that's already there.

## Files Not to Change

- `mcp_runtime.py` - Already passes asker_id in meta correctly
- `tests/test_module3a.py` - Locked test file
- `data/expense_claims.csv` - Given data file
- `data/employees.csv` - Not needed for this tool
- `pyproject.toml` - Dependencies already correct
- `handler.py` - Module 3b will integrate the tool

## Tests to Write

No new test files. The locked `tests/test_module3a.py` provides complete coverage:
- Tool existence
- Zero-input validation
- Asker identification and error handling
- Claims filtering by employee
- Sorting order
- Field completeness
- Unknown employee handling

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should show EXP-0033 only
3. `uv run tools_check.py --as E012` - Should show EXP-0031, EXP-0027 in that order
4. `uv run check.py` - Full project validation

## What We Will Not Do

- Build agent logic to decide when to call the tool (Module 3b)
- Add filtering by status, date range, or amount
- Add claim summary or aggregation functions
- Modify the CSV data files
- Add caching or optimization (data is small, fresh read is fine)
- Change the existing search_handbook tool
