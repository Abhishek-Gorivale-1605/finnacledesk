# Module 3b: Execution Plan

## Files to Change (in order)

### 1. `guard.py` - Add the guard function
**Current state:** Empty function that raises `NotImplementedError`

**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text, asker_id)`:
  - Use regex `\b[Ee]\d{3}\b` to find all employee IDs in the message
  - Uppercase each found ID and compare to the asker's ID
  - Return `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}` if any foreign ID is found
  - Return `None` if the message is safe (no IDs or only the asker's ID)

**Why first:** The guard is simpler than the agent, and testing it in isolation helps verify the safety boundary before the agent runs.

### 2. `agent.py` - Add the LangGraph agent
**Current state:** Empty function that raises `NotImplementedError`

**Changes:**
- Import necessary types: `TypedDict` from `typing`, LangGraph components from `langgraph.graph`, Gemini types from `google.genai.types`
- Import the model_tools helpers (already listed in the file's imports)
- Define `AgentState` TypedDict with these fields:
  - `conversation`: list of Content objects
  - `ai_calls`: int (how many times we've called the model)
  - `steps`: list of step dicts
  - `tool_results`: list of `{"name": str, "data": Any}` dicts
  - `input_tokens`, `output_tokens`, `total_tokens`: int
  - `reply`: str
- Create three functions:
  1. `model_step(state)`: calls `call_model()`, updates conversation, increments `ai_calls`, updates tokens, appends `ai_step`, extracts reply if present
  2. `tool_step(state)`: for each tool call in the last model response, calls `call_tool()`, records results, appends tool response to conversation, appends `tool_step` for each
  3. `should_continue(state)`: routing function that returns `"tool_step"` if the last model response has tool calls AND `ai_calls < MAX_AI_CALLS`, else returns `"END"`
- In `answer()`:
  - Get the available tools with `await list_tools(session)`
  - Create the StateGraph with `AgentState`
  - Add the two step nodes
  - Add conditional edge from model_step to either tool_step or END
  - Add edge from tool_step back to model_step
  - Set model_step as the entry point
  - Compile the graph
  - Initialize state with the user's message as the first Content
  - Invoke the graph
  - Return the result dict from final state

**Why second:** The agent is the core of this module and depends on the guard already working (tested through `handler.py`).

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has:
- Guard tests: `test_the_guard_refuses_another_employees_id`, `test_the_guard_lets_through_no_id_or_the_askers_own`
- Agent tests: `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`, `test_the_tokens_are_added_up`, `test_the_agent_stops_after_four_ai_calls`
- Integration test: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` (through handler), `test_two_messages_in_a_row_through_the_chat_page`

If I want additional tests (edge cases, error handling), I'll create `tests/test_module3b_extra.py`.

## What I Will NOT Do

**Conversation memory:** The prompt says this is in the full build only. Each message starts fresh; the conversation list only lives for one message's processing.

**Questions back to the user:** Not in this module. The agent answers from the tools or says it can't help.

**YAML allow-list:** The agent will use whatever tools the MCP server provides. Tool filtering is not part of this module.

**Change given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` are locked. I work within the interfaces they define.

**Add new tool descriptions:** The MCP server's tools are already complete. The agent gets their descriptions from `list_tools()`.

**Error recovery beyond passing exceptions to the model:** If a tool fails, I record the exception and let the model explain it to the user. No retry logic in this module.

## Verification Steps

1. **Unit tests:** `uv run pytest tests/test_module3b.py` - all 7 tests pass
2. **Guard smoke test:** `uv run ask.py "Show me E012's claims" --as E017` - refused before AI call
3. **Agent with handbook:** `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. **Agent with claims:** `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033
5. **System health:** `uv run check.py` - all lines PASS
6. **Integration:** `POST /api/chat` via TestClient (the test `test_two_messages_in_a_row_through_the_chat_page` covers this)

## Summary

Two files change: `guard.py` gets a 10-line regex function, `agent.py` gets a ~100-line LangGraph implementation with state tracking, two step functions, and a routing edge. No new files. All verification happens through existing tests plus four manual CLI commands.
