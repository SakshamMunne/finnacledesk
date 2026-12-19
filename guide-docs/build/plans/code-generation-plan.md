# Code Generation Plan - Module 3a: Expense Claims Tool

## Steps

### Step 1: Add imports to server.py
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports
- [x] Keep imports alphabetically grouped (standard library, then third-party)

### Step 2: Create the empty input model
- [x] After `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with `pass` only
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the model cannot name an employee."

### Step 3: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] No parameters beyond `ctx` (zero inputs for the model)

### Step 4: Write the tool's docstring
- [x] First line: "Returns the expense claims of the employee who is asking."
- [x] Input section: "Input: none. The tool identifies the asker from the system."
- [x] Returns section: List the JSON format with all 8 fields
- [x] Describe field formats: dates as YYYY-MM-DD, amounts in rupees (integers)
- [x] State: "Claims are ordered newest first by submission date."

### Step 5: Implement asker identification
- [x] Get asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If not asker_id: `raise ValueError("No asker identified in request")`
- [x] Log with logger.info: f"get_my_expense_claims called by {asker_id}"

### Step 6: Read and parse the CSV file
- [x] Build path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open with encoding: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Read with csv.DictReader: `reader = csv.DictReader(f)`
- [x] Load all rows: `all_claims = list(reader)`

### Step 7: Filter claims by asker_id
- [x] Filter: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`

### Step 8: Sort by submitted_on descending
- [x] Parse submitted_on as date string and sort: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

### Step 9: Return as JSON
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`
- [x] This matches the pattern from search_handbook

### Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031, EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass
