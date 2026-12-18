# Execution Plan: Module 2 - RAG over the handbook

## Overview

This module implements three functions that enable retrieval-augmented generation (RAG) for FinnacleDesk. The desk will search the handbook, give relevant passages to Gemini, and show only verified sources.

## Files to Add or Change

### Files to change (in order)

1. **`build_index.py`** - Implement `split_into_rules(text)` function
   - Parse handbook markdown using the given `RULE_ID_PATTERN`
   - Extract 12 rules with rule_id, title, text, and full_content
   - Skip section headings without rule IDs

2. **`handbook_search.py`** - Implement `search(question)` function
   - Call `embed_question()` to convert question to vector
   - Call `open_collection()` to access Chroma index
   - Query for TOP_K passages and calculate similarity scores
   - Return passages with metadata and clamped scores

3. **`handbook_search.py`** - Implement `found_rule_ids(reply, passages)` function
   - Extract rule IDs from reply using `RULE_ID` regex
   - Filter to only IDs present in passages
   - Return unique IDs in first-mention order

### Files NOT to change

- `handler.py` - Given, handles the full RAG flow
- `gemini_client.py` - Given, calls Gemini API
- `main.py` - Given, runs the web server
- `ui/` directory - Given, provides the web interface
- `tests/test_module2.py` - Locked, provides test suite
- All other helper functions in `build_index.py` and `handbook_search.py`

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` cover all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - Verifies 12 rules extracted
- `test_each_rule_has_its_id_title_and_text()` - Checks FIN-001 boundaries
- `test_the_closest_rule_comes_first()` - Verifies search ranking
- `test_passages_are_best_first_with_all_their_fields()` - Checks score validity
- `test_only_rule_ids_the_search_found_are_kept()` - Tests ID filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - Integration test for hallucinations
- `test_live_the_meal_question_finds_fin_001()` - Live test (runs only with RUN_LIVE=1)

## What We Will NOT Do

This module has one deliverable: the three functions. We will NOT:
- Add new test files (the locked tests are sufficient)
- Modify the given helper functions or handler logic
- Change the UI or add new features
- Alter the download, cleaning, or embedding logic in `build_index.py`
- Add logging, metrics, or observability beyond what exists
- Optimize Chroma configuration or query parameters
- Add caching or performance improvements

## Implementation Order

1. **Phase 1: Split the handbook** (`split_into_rules()`)
   - Use `RULE_ID_PATTERN.finditer()` to find all rule headings
   - For each match, extract rule_id and title from regex groups
   - Calculate text boundaries (from end of heading to start of next heading)
   - Clean whitespace and build full_content string
   - Return list of rule dicts

2. **Phase 2: Search passages** (`search()`)
   - Embed the question using `embed_question()`
   - Open collection using `open_collection()`
   - Query Chroma for TOP_K results with the question embedding
   - For each result, extract metadata and calculate score
   - Return list of passage dicts in best-match-first order

3. **Phase 3: Filter citations** (`found_rule_ids()`)
   - Use `RULE_ID.findall()` to extract all candidate IDs from reply
   - Build set of valid IDs from passages
   - Iterate through candidate IDs, keeping first occurrence of each valid ID
   - Return list preserving first-mention order

4. **Phase 4: Verification**
   - Run `uv run pytest tests/test_module2.py` (all tests pass)
   - Run `uv run build_index.py` (ends with "Rules indexed: 12")
   - Test with `uv run ask.py "What is my meal limit?" --as E012` (cites FIN-001)
   - Test with `uv run ask.py "What does rule FIN-099 say?" --as E012` (no FIN-099 citation)
   - Run `uv run check.py` (all checks pass)

## Success Criteria

All five success criteria from the requirements must pass:
1. ✅ `uv run pytest tests/test_module2.py` - All tests pass
2. ✅ `uv run build_index.py` - Ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` - No FIN-099 citation
5. ✅ `uv run check.py` - All checks pass
