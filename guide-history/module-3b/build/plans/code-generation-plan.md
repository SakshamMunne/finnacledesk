# Code Generation Plan - Module 3b

## Step 1: Implement the guard in guard.py
- [x] Import `re` for regex pattern matching
- [x] Define a regex pattern that matches one letter followed by exactly three digits, case-insensitive: `r'\b[A-Za-z]\d{3}\b'`
- [x] In `refusal_for()`, use `re.findall()` with `re.IGNORECASE` to extract all staff IDs from the text
- [x] If no IDs found, return None
- [x] If any ID found, check each one (case-insensitive comparison): if any ID != asker_id, return `{"title": "Access restricted", "reason": "You can only view your own information. For questions about other employees, please contact HR or Finance."}`
- [x] Otherwise return None

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `time` for timing tool calls
- [x] Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai` (for Content type hints)

## Step 3: Define the State TypedDict in agent.py
- [x] Create a `State` class that inherits from `TypedDict`
- [x] Add fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `tools` (list)

## Step 4: Implement the model_step function
- [x] Define `async def model_step(state: State) -> State`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the model's Content to the conversation
- [x] Extract text, tool_calls from the result
- [x] Increment `ai_calls` by 1
- [x] Add token counts to the running totals
- [x] Append the AI step to the steps list using `ai_step(state["ai_calls"], result)`
- [x] Store `reply = result["text"]` (overwrite, as the last text is the final answer)
- [x] Return the updated state

## Step 5: Implement the tool_step function
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the last message in conversation (the model's reply with tool calls)
- [x] Extract `tool_calls` from that message's parts
- [x] For each tool call, time the call and call `await call_tool(session, call.name, call.args, asker_id)`
- [x] Catch exceptions and store them as the result
- [x] Append a tool step using `tool_step(call.name, result, seconds)`
- [x] Append `{"name": call.name, "data": result}` to tool_results
- [x] Build the tool reply message using `tool_reply(calls_and_results)` and append it to conversation
- [x] Return the updated state

## Step 6: Implement the routing function
- [x] Define `def should_continue(state: State) -> str`
- [x] First check: if `state["ai_calls"] >= MAX_AI_CALLS`, return "end"
- [x] Get the last message from conversation
- [x] Check if it has any function_call parts
- [x] If yes, return "tools"
- [x] Otherwise return "end"

## Step 7: Build and run the StateGraph
- [x] In `answer()`, get the tools list: `tools = await list_tools(session)`
- [x] Create initial state with the user's message in conversation, empty reply/steps/tool_results, zeros for counts, and the tools list
- [x] Create `StateGraph(State)`
- [x] Add two nodes: `add_node("model", model_step)` and `add_node("tools", tool_step)`
- [x] Set entry point: `set_entry_point("model")`
- [x] Add conditional edge from "model": `add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
- [x] Add edge from "tools" back to "model": `add_edge("tools", "model")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with reply, steps, ai_calls, token counts, and tool_results from final_state

## Step 8: Fix the tool_step to access session and asker_id
- [x] Realize that tool_step needs session and asker_id but StateGraph nodes only get state
- [x] Solution: make tool_step a closure inside answer() that captures session and asker_id
- [x] Or: store session and asker_id in the state (but State typing would need adjustment)
- [x] Choose the closure approach for cleaner typing

## Step 9: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v` and check all tests pass
- [x] If any fail, read the error, understand what's wrong, and fix it

## Step 10: Test with ask.py commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify every line passes
