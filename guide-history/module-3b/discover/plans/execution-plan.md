# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern: letter + exactly 3 digits, case-insensitive)
- If no IDs found, return None
- If any ID (case-insensitive) doesn't match the asker_id, return `{"title": "...", "reason": "..."}`
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph.graph.StateGraph` and `TypedDict` from `typing`
- Define a `State` TypedDict with fields: conversation (list), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), and tools (list)
- Create three functions:
  - `model_step(state)`: calls `call_model()`, appends the AI step, updates token counts and ai_calls
  - `tool_step(state)`: calls each tool via `call_tool()`, appends tool steps, updates tool_results
  - `should_continue(state)`: routing function that checks ai_calls >= 4 first, then tool_calls
- Build a StateGraph, add the two steps, add edges, compile it
- Run the graph with the initial state and return the final state's reply/steps/counts/tool_results

## Tests to Write
No new tests: all tests are in the locked `tests/test_module3b.py`. I will verify with:
- `uv run pytest tests/test_module3b.py` (all must pass)
- The four `uv run ask.py ...` commands from success criteria
- `uv run check.py` (every line must pass)

## What I Will Not Do
- Add conversation memory across messages (not in this module)
- Add a mechanism to ask the user follow-up questions (not in this module)
- Add a YAML allow-list of permitted questions (not in this module)
- Change any given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`
- Change `pyproject.toml` or any other config
