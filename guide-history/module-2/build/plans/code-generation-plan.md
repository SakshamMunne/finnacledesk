# Code Generation Plan: Module 2 - RAG over the handbook

This plan details the implementation steps for the three functions. Each step has a checkbox that will be ticked as the work is completed.

## Function 1: split_into_rules() in build_index.py

**Purpose:** Parse the cleaned handbook markdown and extract one passage per rule.

### Steps:

- [x] **Step 1.1:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings in the handbook
  - This gives us match objects with `.start()` position, `.group(1)` for rule_id, and `.group(2)` for title
  - The pattern is already defined: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`

- [x] **Step 1.2:** Create a list to store match information (position, rule_id, title)
  - Extract position using `match.end()` to know where the rule text starts (after the heading)
  - Store each match as a tuple: (text_start_position, rule_id, title)

- [x] **Step 1.3:** For each rule, determine where its text ends
  - Text runs from the end of current heading to the start of next heading
  - For the last rule, text runs to the end of the handbook
  - Calculate: `text_end_position = next_heading_start if exists else len(text)`

- [x] **Step 1.4:** Extract and clean the text for each rule
  - Slice: `raw_text = text[text_start:text_end]`
  - Clean: `cleaned_text = raw_text.strip()` to remove leading/trailing whitespace
  - This preserves internal formatting while removing excess blank lines at boundaries

- [x] **Step 1.5:** Build the full_content string for embedding
  - Format: `full_content = f"{rule_id} {title}\n\n{cleaned_text}"`
  - This matches the format expected by the embedding and search functions

- [x] **Step 1.6:** Construct and return the list of rule dictionaries
  - Each dict has four keys: `rule_id`, `title`, `text`, `full_content`
  - Return in handbook order (the order matches were found)
  - Should return exactly 12 rules for the given handbook

## Function 2: search() in handbook_search.py

**Purpose:** Find the TOP_K most semantically similar passages to the question.

### Steps:

- [x] **Step 2.1:** Embed the question using the given helper
  - Call: `question_embedding = embed_question(question)`
  - This returns a list of floats representing the question as a vector
  - Uses RETRIEVAL_QUERY task type (passages used RETRIEVAL_DOCUMENT)

- [x] **Step 2.2:** Open the Chroma collection using the given helper
  - Call: `collection = open_collection()`
  - This raises FileNotFoundError if index is missing (preserve this behavior)
  - Returns the collection configured with cosine distance metric

- [x] **Step 2.3:** Query Chroma for the TOP_K closest passages
  - Call: `results = collection.query(query_embeddings=[question_embedding], n_results=TOP_K)`
  - Chroma returns a dict with keys: `ids`, `distances`, `metadatas`, `documents`
  - Each is a list of lists (we query with one embedding, so use index [0])

- [x] **Step 2.4:** Build passage dictionaries from the results
  - For each result at index i:
    - Extract: `rule_id = results['ids'][0][i]`
    - Extract: `distance = results['distances'][0][i]`
    - Extract: `metadata = results['metadatas'][0][i]` (has title, text, source)
    - Calculate: `score = max(0.0, min(1.0, 1.0 - distance))` (clamped to [0, 1])

- [x] **Step 2.5:** Construct and return the list of passage dictionaries
  - Each dict has: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
  - Return in best-match-first order (Chroma already orders by distance ascending)
  - Should return up to TOP_K passages (may be fewer if handbook has fewer rules)

## Function 3: found_rule_ids() in handbook_search.py

**Purpose:** Extract rule IDs from the reply that were actually found by the search.

### Steps:

- [x] **Step 3.1:** Extract all rule ID mentions from the reply
  - Use: `candidate_ids = RULE_ID.findall(reply)`
  - The pattern `r"\b[A-Z]+-\d{3}\b"` matches rule IDs like "FIN-001"
  - This gives us all IDs mentioned, in the order they appear, including duplicates

- [x] **Step 3.2:** Build a set of valid rule IDs from passages
  - Create: `valid_ids = {p['rule_id'] for p in passages}`
  - This is the allowlist: only these IDs can appear in the result
  - Any ID not in this set (like FIN-099) will be filtered out

- [x] **Step 3.3:** Filter and deduplicate the candidate IDs
  - Create an empty result list and a set to track seen IDs
  - For each candidate_id in order:
    - If candidate_id is in valid_ids AND not yet seen:
      - Add to result list
      - Mark as seen
  - This preserves first-mention order and removes duplicates

- [x] **Step 3.4:** Return the filtered list of rule IDs
  - Return the result list containing only valid IDs, each appearing once
  - Order is preserved from first mention in the reply
  - Empty list is valid if reply mentions no valid rule IDs

## Verification Steps (after all functions are implemented)

- [x] **V1:** Run unit tests: `uv run pytest tests/test_module2.py`
  - All tests should pass (live test skipped without RUN_LIVE=1)
  - Check the summary line shows all passed

- [x] **V2:** Build the index: `uv run build_index.py`
  - Should complete without errors
  - Final output must include: "Rules indexed: 12"

- [x] **V3:** Test meal limit question: `uv run ask.py "What is my meal limit?" --as E012`
  - Should cite FIN-001
  - Citations list should only show rules mentioned in the reply

- [x] **V4:** Test hallucination prevention: `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Should NOT show FIN-099 as a citation
  - May show other rules if Gemini mentions real rules when explaining FIN-099 doesn't exist

- [x] **V5:** Run code quality checks: `uv run check.py`
  - All checks must pass (linting, type checking, etc.)

## Notes

- Do not modify any code outside the three function bodies
- Preserve all existing imports, constants, and helper functions
- The given code already handles errors (missing index, API failures)
- Tests use a fake embedder and throwaway collection, so they don't need API keys
