# Requirement Verification Questions - Module 3a

## Question 1: Error handling for missing asker_id
When a request comes in with no asker_id in _meta, what message should the error contain?

A. "asker_id is required"
B. "No asker identified in request"
C. "Missing asker information"
D. Other (please describe)

**Recommended: B** - Clear and descriptive for debugging.

[Answer]:B

---

## Question 2: Return format for unknown employee
When the asker_id is provided but doesn't exist in employees.csv (like E999), should the tool:

A. Return an empty list []
B. Raise an error "Unknown employee"
C. Return None
D. Other (please describe)

**Recommended: A** - The tests show `claims_for("E999") == []`, so an unknown employee gets zero claims, not an error.

[Answer]:A

---

## Question 3: Date field format in returned JSON
The expense_claims.csv has dates like "2026-12-07". Should the tool return them:

A. As strings in YYYY-MM-DD format (matching the CSV)
B. As ISO 8601 strings with time
C. As Unix timestamps
D. Other (please describe)

**Recommended: A** - The test checks `claim["expense_date"] == "2026-12-07"`, and the rules say "dates as YYYY-MM-DD".

[Answer]:A

---

## Question 4: Sorting order
The rules say "newest first". Which date field should determine the order?

A. expense_date (when the expense occurred)
B. submitted_on (when the claim was submitted)
C. Either, they should be close
D. Other (please describe)

**Recommended: B** - Claims are typically tracked by submission date for processing. The test checks the order by claim_id, which follows submitted_on order in the CSV.

[Answer]:B

---

## Question 5: Logging approach
When the tool is called, what should be logged to stderr?

A. Just "get_my_expense_claims called by {asker_id}"
B. "get_my_expense_claims called by {asker_id}, returned {count} claims"
C. No logging at all
D. Other (please describe)

**Recommended: A** - Follow the pattern of search_handbook, which logs the call with the asker. The count can be added if useful, but keep it minimal.

[Answer]:A

---

## Question 6: CSV file location
The CSV files are in `data/expense_claims.csv`. Should the tool:

A. Use a hardcoded relative path from the server file
B. Use Path(__file__).parent.parent / "data" / "expense_claims.csv"
C. Read from an environment variable
D. Other (please describe)

**Recommended: B** - Robust relative path that works regardless of where the server is started from.

[Answer]:B

---

## Assumptions

1. **CSV structure is stable**: The expense_claims.csv will always have the headers shown in the given file (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

2. **No data transformation needed**: Amount stays as-is from CSV (no currency conversion), dates stay as YYYY-MM-DD strings, all fields returned as-is.

3. **All claims returned**: No filtering by status or date range - return all claims for the employee, regardless of whether they're pending, approved, or rejected.

4. **Standard CSV format**: The CSV is well-formed with consistent quoting and no special edge cases requiring custom parsing.

5. **Empty decided_by is acceptable**: Some claims have empty decided_by field (like EXP-0033), and this should be returned as an empty string, not null.

6. **No caching**: Each call reads the CSV fresh (acceptable for a learning module with small data).
