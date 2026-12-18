# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The system must provide verifiable sources by showing only rule IDs that were actually retrieved, preventing hallucinated references like FIN-099.

## Functional Requirements

### FR1: Extract handbook rules as searchable passages
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of 12 rule dicts. Each rule has:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule name (e.g., "Meals")
- `text`: The rule's body content, starting immediately after its heading and ending immediately before the next rule heading (or at end of file if no next heading). Leading/trailing whitespace and excessive blank lines are removed while preserving content and meaning.
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**How it works:** The function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Section headings without valid rule IDs (like `## Expense rules`) are skipped entirely—only headings matching the pattern create passages.

**Test:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules with valid IDs are extracted. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003" (proving it stops at the next heading).

### FR2: Retrieve semantically similar passages
`search(question)` in `handbook_search.py` returns the TOP_K (5) most relevant handbook passages for the question, ranked in best-match-first order. Each passage dict contains:
- `rule_id`, `title`, `text`, `source`: From the passage metadata in Chroma
- `score`: Similarity from 0 to 1, calculated as `max(0.0, min(1.0, 1.0 - cosine_distance))`

**How it works:** The function calls `embed_question(question)` to get the question vector, then `open_collection()` to access the Chroma index (which raises a clear `FileNotFoundError` if the index is missing). It queries for TOP_K results using cosine distance, then calculates and clamps the similarity score for each result.

**Test:** `test_the_closest_rule_comes_first()` verifies the passage with the closest embedding ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, within [0, 1], and all required fields are present.

### FR3: Filter citations to verified rule IDs only
`found_rule_ids(reply, passages)` in `handbook_search.py` returns rule IDs that appear in both the reply AND the passages, in the order they first appear in the reply. Each ID appears only once. This is plain Python with no AI call, preventing hallucinated IDs from becoming citations.

**How it works:** The function uses the `RULE_ID` regex (`r"\b[A-Z]+-\d{3}\b"`) to extract candidate IDs from the reply with exact, case-sensitive matching. It builds a set of valid IDs from passages, then returns matching IDs in reply order, with each ID appearing once regardless of how many times it appears in the reply.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099 and FIN-001" with passages=[FIN-001, FIN-003] returns ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies through the full handler that FIN-099 doesn't appear in citations.

## Guardrails

**GR1: Skip sections without valid rule IDs**  
Only headings matching `RULE_ID_PATTERN` become passages. Section headings like `## Expense rules` provide context but are not searchable rules. Enforcement: `split_into_rules()` only processes matches from `RULE_ID_PATTERN.finditer()`. Test: Exactly 12 rules are extracted.

**GR2: Prevent rules from swallowing subsequent rules**  
Each rule's text must end immediately before the next rule heading, never including it. Enforcement: Text extraction stops at the position where the next rule heading starts. Test: FIN-001's text must not contain "FIN-003".

**GR3: Keep scores in valid [0, 1] range**  
Similarity scores must never fall outside [0, 1], even if Chroma returns unexpected distance values. Enforcement: Use `max(0.0, min(1.0, 1.0 - distance))` for every score. Test: All scores pass `0.0 <= s <= 1.0`.

**GR4: Return each rule ID only once in citation order**  
If a reply mentions the same rule multiple times, it appears once in the result, at its first mention. Enforcement: Use a set to track seen IDs, only add each ID on its first occurrence. Test: Reply with "FIN-001...FIN-001" returns `["FIN-001"]`.

**GR5: Block hallucinated rule IDs from citations**  
Made-up rule IDs must never appear as sources. Only IDs present in both the reply AND the retrieved passages can be returned. Enforcement: `found_rule_ids()` acts as a strict allowlist—match reply IDs against passage IDs using exact, case-sensitive comparison. Test: Asking about FIN-099 produces no citation for it.

**GR6: Error clearly on missing index**  
A missing index must raise an informative error, not silently return empty results. Enforcement: The given `open_collection()` already raises `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py". Preserve this behavior. Test: Implicitly verified—tests would fail if the error was swallowed.

## How Requirements Will Be Tested

| Requirement | Test | Success Criterion |
|-------------|------|-------------------|
| FR1: Extract rules | Unit test with saved handbook | 12 rules extracted; FIN-001 stops at FIN-003 |
| FR2: Search passages | Unit test with fake embedder | Closest passage ranks first; scores descending and in [0,1] |
| FR3: Filter IDs | Unit + integration tests | FIN-099 excluded; end-to-end shows no FIN-099 citation |
| GR1: Skip non-rules | Unit test | Exactly 12 rules extracted, section headings ignored |
| GR2: Text boundaries | Unit test | FIN-001 text doesn't contain "FIN-003" |
| GR3: Score clamping | Unit test | All scores satisfy `0.0 <= s <= 1.0` |
| GR4: Unique IDs | Unit test | Duplicate mentions return single ID |
| GR5: No hallucinations | Integration test | `ask.py` about FIN-099 shows no citation |
| GR6: Clear errors | Integration test | Missing index raises informative error |
| All | `uv run build_index.py` | Output ends with "Rules indexed: 12" |
| All | `uv run ask.py "What is my meal limit?"` | Cites FIN-001 only |
| All | `uv run check.py` | All checks pass |

## Implementation Constraints

1. **Do not modify given code**: Leave `handler.py`, `main.py`, `ui/`, `tests/test_module2.py`, and all given helper functions unchanged.
2. **Only implement three functions**: `split_into_rules()` in `build_index.py`, `search()` and `found_rule_ids()` in `handbook_search.py`.
3. **Use given helpers exactly**: Call `embed_question()` and `open_collection()` as-is; don't reimplement their logic.
4. **Preserve error handling**: Let `open_collection()` raise its `FileNotFoundError` for missing index.
5. **Keep dependencies pinned**: `chromadb` stays at version 1.5.9.
6. **No API keys in code**: Keys remain in `.env`; never log or print them.
