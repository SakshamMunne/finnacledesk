# Requirement Verification Questions - Module 2

Before finalizing the requirements, I need clarification on several edge cases and design choices for the three functions.

## Questions

### Q1: How should `split_into_rules()` handle section headings without rule IDs?
The handbook has `##` headings like "Expense rules" and "How to claim" that provide context but don't have rule IDs. Should we:
- **A. Skip them entirely** (Recommended - only process headings matching RULE_ID_PATTERN)
- B. Include them as separate entries with a placeholder ID
- C. Merge their text into the next rule
- D. Other (please describe)

**Why A:** The function should only extract rules matching `RULE_ID_PATTERN`. Section headings are organizational only. The test expects exactly 12 rules.

[Answer]: 

---

### Q2: Where does a rule's text end?
When extracting text for a rule like FIN-001, should it run:
- **A. From the end of its heading to the start of the next `###` heading (or end of file)** (Recommended)
- B. From the end of its heading to any heading (`##` or `###`)
- C. Only the paragraph immediately following the heading
- D. Other (please describe)

**Why A:** Your instructions say "A rule's text runs from the end of its heading to the start of the next heading." Since rules use `###` headings, the next `###` marks the boundary. The test verifies FIN-001 doesn't contain "FIN-003".

[Answer]: 

---

### Q3: How should `split_into_rules()` handle whitespace in rule text?
Should the `text` field:
- **A. Strip leading and trailing whitespace only** (Recommended)
- B. Keep all original whitespace exactly as-is
- C. Normalize all internal whitespace to single spaces
- D. Other (please describe)

**Why A:** Clean text for embedding while preserving paragraph structure. The test checks that "2,500" appears in FIN-001's text, suggesting the content should be readable.

[Answer]: 

---

### Q4: How should `search()` calculate the similarity score?
Given Chroma returns a cosine distance, should the score be:
- **A. `max(0.0, min(1.0, 1 - distance))`** (Recommended - clamps to [0, 1])
- B. `1 - distance` without clamping
- C. `max(0.0, 1 - distance)` (clamps only the lower bound)
- D. Other (please describe)

**Why A:** Your instructions say "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." This handles any numerical edge cases. The test verifies scores are within [0, 1].

[Answer]: 

---

### Q5: How should `found_rule_ids()` handle duplicate mentions?
If Gemini's reply mentions "FIN-001" three times, should we:
- **A. Return FIN-001 once, at its first mention position** (Recommended)
- B. Return FIN-001 three times in the list
- C. Return FIN-001 once, at its last mention position
- D. Other (please describe)

**Why A:** The test for `test_only_rule_ids_the_search_found_are_kept()` shows the reply mentions FIN-001 twice but expects it once in the result: `["FIN-001"]`. Citations should list each source once.

[Answer]: 

---

### Q6: Should `found_rule_ids()` match rule IDs case-sensitively?
If Gemini writes "fin-001" (lowercase), should we:
- **A. Not match it (case-sensitive)** (Recommended - matches the RULE_ID pattern)
- B. Match it (case-insensitive)
- C. Match it and normalize to uppercase
- D. Other (please describe)

**Why A:** The `RULE_ID` pattern is `r"\b[A-Z]+-\d{3}\b"` which explicitly requires uppercase letters. The handbook uses uppercase consistently.

[Answer]: 

---

## Assumptions

Based on the code, tests, and handbook structure:

1. **The handbook has exactly 12 rules**: All follow the pattern `### **RULE-ID Title**` after cleaning. Section headings like `## **Expense rules**` are skipped.

2. **Rule IDs are unique**: Each rule ID appears exactly once as a heading. No duplicate IDs exist in the handbook.

3. **The RULE_ID_PATTERN is complete**: The regex `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` in `build_index.py` correctly captures all 12 rules after the markdown is cleaned by `clean_markdown()`.

4. **Chroma is configured correctly**: The collection uses cosine distance (set by `metadata={"hnsw:space": "cosine"}` in `build_index.py`), so distances will be in the [0, 2] range.

5. **A missing index should error clearly**: The given `open_collection()` already raises `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py" if the index doesn't exist.

6. **TOP_K may return fewer results**: If Chroma finds fewer than 5 passages, return what was found. The test checks `len(passages) <= handbook_search.TOP_K`.

7. **Embedding task types are correct**: Using `RETRIEVAL_DOCUMENT` for indexing and `RETRIEVAL_QUERY` for searching (as implemented in the given functions) provides optimal semantic matching for retrieval use cases.

8. **Rule order is preserved**: `split_into_rules()` returns rules in the order they appear in the handbook, which matches the order they'll be stored in Chroma.

---

Please review these questions and assumptions. I'll wait for your answers, then update the requirements document to explicitly cover all these points before moving to the execution plan.
