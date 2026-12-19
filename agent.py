"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state during one message."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tools: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Get available tools
    tools = await list_tools(session)
    
    # Build the graph steps as closures to capture session and asker_id
    async def model_step(state: State) -> State:
        """Call the model and update state with the reply, tokens, and steps."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Append the model's Content to conversation
        conversation = state["conversation"] + [result["content"]]
        
        # Increment AI calls
        ai_calls = state["ai_calls"] + 1
        
        # Update token counts
        input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
        output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
        total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
        
        # Append the AI step
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        # Store the reply (the last text becomes the final answer)
        reply = result["text"]
        
        return {
            **state,
            "conversation": conversation,
            "reply": reply,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
    
    async def tool_step_impl(state: State) -> State:
        """Call each requested tool and update state with results and steps."""
        # Get the last message (the model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        steps = state["steps"].copy()
        tool_results = state["tool_results"].copy()
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Record the tool call and result
            calls_and_results.append((call, result))
            
            # Append the tool step
            steps.append(tool_step(call.name, result, seconds))
            
            # Append to tool_results
            tool_results.append({"name": call.name, "data": result})
        
        # Build the tool reply message and append to conversation
        tool_message = tool_reply(calls_and_results)
        conversation = state["conversation"] + [tool_message]
        
        return {
            **state,
            "conversation": conversation,
            "steps": steps,
            "tool_results": tool_results,
        }
    
    def should_continue(state: State) -> str:
        """Route to tools, or end. Check the 4-call limit first."""
        # First check: have we reached the limit?
        if state["ai_calls"] >= MAX_AI_CALLS:
            return "end"
        
        # Check if the last message has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tools"
        else:
            return "end"
    
    # Build the StateGraph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_impl)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": tools,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
