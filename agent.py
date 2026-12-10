"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str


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
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Define the model step (calls Gemini)
    async def model_step(state: AgentState) -> dict:
        """Call the AI model with the current conversation and tools."""
        result = await call_model(state["conversation"], tools)
        
        # Update state with this AI call's results
        new_ai_calls = state["ai_calls"] + 1
        new_input = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
        new_output = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
        new_total = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
        
        # Build the step record
        step = ai_step(new_ai_calls, result)
        
        # Update conversation with the model's response
        new_conversation = state["conversation"] + [result["content"]]
        
        # Update reply if the model provided text
        new_reply = result["text"] if result["text"] else state["reply"]
        
        return {
            "conversation": new_conversation,
            "ai_calls": new_ai_calls,
            "steps": state["steps"] + [step],
            "input_tokens": new_input,
            "output_tokens": new_output,
            "total_tokens": new_total,
            "reply": new_reply,
        }
    
    # Define the tool step (executes requested tools)
    async def tool_step_func(state: AgentState) -> dict:
        """Execute the tools the model requested."""
        # Get the last message (the model's response with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        # Execute each tool
        calls_and_results = []
        new_steps = []
        new_tool_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                calls_and_results.append((call, result))
                new_tool_results.append({"name": call.name, "data": result})
                step = tool_step(call.name, result, time.time() - start)
            except Exception as e:
                calls_and_results.append((call, e))
                new_tool_results.append({"name": call.name, "data": e})
                step = tool_step(call.name, e, time.time() - start)
            new_steps.append(step)
        
        # Create the tool reply message for Gemini
        tool_response = tool_reply(calls_and_results)
        new_conversation = state["conversation"] + [tool_response]
        
        return {
            "conversation": new_conversation,
            "steps": state["steps"] + new_steps,
            "tool_results": state["tool_results"] + new_tool_results,
        }
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools or end."""
        # Get the last message
        last_message = state["conversation"][-1]
        
        # Check if it has tool calls
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        # Check if we're under the AI call limit
        under_limit = state["ai_calls"] < MAX_AI_CALLS
        
        # Continue to tools only if both conditions are true
        if has_tool_calls and under_limit:
            return "tool_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_func)
    
    # Add edges
    graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state with the user's message
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
