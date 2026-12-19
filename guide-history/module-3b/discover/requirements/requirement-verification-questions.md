# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in a message, should the guard match only the exact pattern of a letter followed by exactly 3 digits (E012, e012), or should it also catch variations like E12 (without leading zero) or E0012 (extra zeros)?

**Options:**
- A. Match only the exact pattern: letter + exactly 3 digits (E012, e012) ✓ Recommended
- B. Match letter + any number of digits (E12, E012, E0012)
- C. Match only uppercase format (E012) and not lowercase (e012)
- D. Other (please describe)

**Why A:** The employee data shows staff IDs follow the E### format exactly, and the test file shows both E012 and e012 as examples. Matching the exact pattern keeps the guard simple and avoids false positives from unrelated text like "e1" or "section 3".

[Answer]:A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Compare E012's claims with E013's claims"), what should the guard do?

**Options:**
- A. Refuse if any of the IDs is not the asker's ✓ Recommended
- B. Refuse only if all IDs are different from the asker's
- C. Allow it if the asker's own ID is mentioned among others
- D. Other (please describe)

**Why A:** The module's context says "a question about another employee's claims is refused before any AI call". If even one other employee's ID appears, the message is about someone else's claims and should be refused, regardless of whether the asker's own ID is also there.

[Answer]:A

---

## Question 3: LangGraph state structure
What fields should the agent's state TypedDict hold?

**Options:**
- A. conversation (list of Content), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list) ✓ Recommended
- B. Only the conversation and reply; compute everything else at the end
- C. Add a "stop_reason" field to track why the agent stopped
- D. Other (please describe)

**Why A:** The agent must return reply, steps in order, ai_calls count, token counts and tool_results. Keeping these in state as the agent runs makes it easy to append each step and sum tokens after each AI call, ensuring the steps list stays in the correct order.

[Answer]:A

---

## Question 4: Tool call error handling
If a tool call fails (for example the MCP server returns an error), what should the agent do?

**Options:**
- A. Let the model see the error in the tool's response and decide what to answer ✓ Recommended
- B. Stop immediately and return an error message
- C. Skip the failed tool and ask the model to continue without it
- D. Other (please describe)

**Why A:** `model_tools.tool_step()` already handles errors and shows them in the step's detail. If the tool fails (for example "asker_id is missing"), the model can read that in the tool response and tell the user something went wrong, which is more graceful than stopping abruptly.

[Answer]:A

---

## Question 5: Routing edge logic
After an AI call, the edge must decide whether to call tools, answer, or stop at the limit. What is the correct order of checks?

**Options:**
- A. First check if ai_calls >= 4 (stop), then check if tool_calls exist (route to tools), else end ✓ Recommended
- B. First check if tool_calls exist (route to tools), then check if ai_calls >= 4 (stop), else end
- C. Check both at the same time: stop if ai_calls >= 4 OR no tool_calls
- D. Other (please describe)

**Why A:** The agent must stop after 4 AI calls, even if the model asks for more tools in the 4th call. So the limit is checked first. If under the limit and the model asked for tools, route to the tool step. Otherwise the model gave a text answer and the agent ends.

[Answer]:A

---

## Question 6: Steps list ordering
The requirement says "the steps in the order they happened: each AI call and each tool call". If one AI call asks for two tools, what is the correct order?

**Options:**
- A. AI step, tool step, tool step (each tool gets its own step) ✓ Recommended
- B. AI step, one combined tool step for all tools called in that turn
- C. AI step, tool step, AI step, tool step (interleave AI and tools)
- D. Other (please describe)

**Why A:** Each tool call is a separate operation with its own result and time, so each gets its own step. The AI makes one call, then the desk calls each requested tool, then the AI makes the next call. The steps list shows: AI call 1, tool A, tool B (if two were requested), AI call 2.

[Answer]:A

---

## Assumptions

1. **Staff ID format:** Staff IDs are always one uppercase letter followed by exactly three digits (E012). People may type them in lowercase (e012), so the guard must be case-insensitive.

2. **Refusal wording:** The refusal message should be clear and plain, explaining in friendly terms why the request cannot be fulfilled, without technical jargon.

3. **LangGraph version:** The pinned version is `langgraph==1.2.16`. This version uses `StateGraph` with explicit `add_node()`, `add_edge()`, and conditional edges via functions, not the newer `add_conditional_edges()` with string returns.

4. **Token counting:** The usage metadata from `call_model()` returns `input_tokens`, `output_tokens`, and `total_tokens`. These are summed across all AI calls in one message.

5. **Tool results structure:** Each tool result in the returned list is `{"name": tool_name, "data": result_data}`, where `result_data` is what the tool returned (a list of claims, a list of handbook passages, or an error).

6. **Starting the conversation:** The first message in the conversation is `types.Content(role="user", parts=[types.Part(text=text)])` as shown in the agent.py docstring.
