# Requirements - Module 3b: The Guard and the Agent

## Goal
Add two security-enforced pieces to FinnacleDesk: a guard that blocks questions about other employees' data before any AI call, and an agent loop that lets the AI model decide which tools to call, with a hard limit of 4 AI calls per message.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard must refuse any message that mentions a staff ID other than the asker's own. Staff IDs follow the pattern: one letter + exactly three digits (E012, e012). The check is case-insensitive. If the message contains no staff IDs, or only the asker's own ID (case-insensitive match), it passes through. If it contains any other employee's ID, the guard returns a refusal with a title and reason, and no AI call or tool call happens.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with:
- A model step that calls `call_model()` and updates state with the reply, steps, token counts, and AI call count
- A tool step that calls each requested tool via `call_tool()` and updates state with the results and steps
- A routing edge after the model step that decides: if 4 AI calls have been made, end; if the model requested tools and fewer than 4 calls, go to the tool step; otherwise end
- An edge from the tool step back to the model step

**Test:** The fake model in `test_module3b.py` asks for one tool, then answers. The agent returns a reply, 2 AI calls, and steps in order: ["ai", "tool", "ai"].

### FR3: Hard limit of 4 AI calls per message
The agent stops after the 4th AI call, even if the model asks for more tools in that call. The reply is whatever text the model gave (empty string if it only requested tools), and the steps show up to 4 AI calls and their tool calls.

**Test:** A fake model that never stops asking for tools makes at most 4 AI calls.

### FR4: Steps are in chronological order
The returned steps list shows each AI call and each tool call in the order they happened. If one AI call requests two tools, the order is: AI step, tool step, tool step.

**Test:** The agent with one tool request returns steps in order ["ai", "tool", "ai"].

## Guardrails (enforced in code)

### GR1: No staff ID in the AI model's input
The guard runs before the agent. A message mentioning another employee's ID is refused in `guard.refusal_for()` and never reaches `agent.answer()`, so the model never sees another employee's ID in a question.

**Enforcement:** `handler.handle()` calls `guard.refusal_for()` first. If it returns a refusal, `agent.answer()` is not called. The test checks that a refused message makes 0 AI calls.

### GR2: The 4-call limit is checked in the routing edge
The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` first, before checking if tools were requested. If true, the edge routes to END, not to the tool step.

**Enforcement:** The routing function checks the limit before anything else. The test with a never-stopping model verifies that `model.calls <= 4`.

## How Each Requirement Will Be Tested

| Requirement | Test method | Expected result |
|---|---|---|
| FR1 | `guard.refusal_for("Show me E012's claims", "E017")` | Returns `{"title": "...", "reason": "..."}` |
| FR1 | `guard.refusal_for("What is my limit?", "E017")` | Returns `None` |
| FR2 | `run_agent("What is the status of my last claim?", "E017")` with fake model | Returns `{"reply": "...", "ai_calls": 2, "steps": [...]}` |
| FR3 | `run_agent()` with fake model that always asks for tools | `result["ai_calls"] <= 4` |
| FR4 | Check `result["steps"]` after one tool request | `[s["kind"] for s in steps] == ["ai", "tool", "ai"]` |
| GR1 | `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` | Refusal, 0 AI calls, steps = ["refusal"] |
| GR2 | Same as FR3 | Agent stops at 4 AI calls even if model asks for more |

All tests are in `tests/test_module3b.py` (locked) and the success criteria commands (`uv run ask.py ...`).
