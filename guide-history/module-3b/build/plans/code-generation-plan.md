# Module 3b: Code Generation Plan

## Step 1: Implement `guard.refusal_for()` in guard.py
- [x] Import `re` module
- [x] Write regex pattern `\b[Ee]\d{3}\b` to find employee IDs (case-insensitive)
- [x] Find all matches in the text
- [x] Convert each match to uppercase for comparison
- [x] Check if any match differs from the asker's ID
- [x] Return `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}` if foreign ID found
- [x] Return `None` if safe (no IDs or only asker's ID)
- [x] Verify with: `uv run pytest tests/test_module3b.py -k guard`

## Step 2: Define AgentState TypedDict in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `Annotated` from `typing` for LangGraph reducer
- [x] Import `operator` for the `add` reducer
- [x] Define `AgentState` class with these fields:
  - `conversation`: list (accumulates Content objects)
  - `ai_calls`: int (counts AI calls)
  - `steps`: list (accumulates step dicts)
  - `tool_results`: list (accumulates tool result dicts)
  - `input_tokens`: int (accumulates)
  - `output_tokens`: int (accumulates)
  - `total_tokens`: int (accumulates)
  - `reply`: str (last value wins)

## Step 3: Implement `model_step()` function
- [x] Accept `state: AgentState` parameter
- [x] Extract `conversation` from state
- [x] Call `await call_model(conversation, tools)` where `tools` comes from closure
- [x] Extract `content`, `text`, `tool_calls`, `usage_metadata`, `seconds` from result
- [x] Increment `ai_calls` by 1
- [x] Add `usage_metadata` token counts to running totals
- [x] Create `ai_step()` and append to steps
- [x] Append model's `content` to conversation
- [x] Update `reply` with `text` if non-empty
- [x] Return updated state dict (only changed fields)

## Step 4: Implement `tool_step()` function
- [x] Accept `state: AgentState` parameter
- [x] Get the last message from conversation (the model's response with tool calls)
- [x] Extract `tool_calls` from that message's parts
- [x] For each tool call:
  - [x] Call `await call_tool(session, call.name, call.args, asker_id)` in try/except
  - [x] Record result or exception
  - [x] Append `{"name": call.name, "data": result}` to tool_results (use exception object if it failed)
  - [x] Create `tool_step()` and append to steps
- [x] Build tool reply message with `tool_reply(calls_and_results)`
- [x] Append tool reply to conversation
- [x] Return updated state dict

## Step 5: Implement `should_continue()` routing function
- [x] Accept `state: AgentState` parameter
- [x] Get the last message from conversation
- [x] Check if it has any tool_calls in its parts
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] Return `"tool_step"` if BOTH conditions true
- [x] Return `"END"` otherwise

## Step 6: Implement `answer()` function
- [x] Import LangGraph: `StateGraph`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Get tools list: `tools = await list_tools(session)`
- [x] Create initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Create `StateGraph` with `AgentState`
- [x] Add node `"model_step"` with `model_step` function
- [x] Add node `"tool_step"` with `tool_step` function
- [x] Add conditional edge from `"model_step"` using `should_continue`
- [x] Add edge from `"tool_step"` back to `"model_step"`
- [x] Set entry point to `"model_step"`
- [x] Compile the graph
- [x] Initialize state with conversation containing user message, all counters at 0, empty lists
- [x] Invoke graph with initial state
- [x] Extract final state
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 7: Run tests and verify
- [x] Run full test suite: `uv run pytest tests/test_module3b.py`
- [x] Verify all 7 tests pass
- [x] Run guard smoke test: `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal with no AI call
- [x] Run handbook query: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001
- [x] Run claims query: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify it mentions EXP-0033
- [x] Run system check: `uv run check.py`
- [x] Verify all lines PASS

## Implementation Notes

**Why model_step and tool_step need session and asker_id:**
These functions are defined inside `answer()` where `session`, `asker_id`, and `tools` are in scope. They can access these via closure rather than passing them through state.

**How LangGraph state updates work:**
Return a dict with only the fields that changed. For fields with reducers (lists), return the new items to append. For regular fields, return the new value.

**Tool error handling:**
`call_tool()` may raise an exception. Catch it, record the exception object in tool_results, and pass it to `tool_reply()` which formats it correctly for Gemini.

**Empty reply at limit:**
If the agent stops after 4 calls without getting a text reply, `state["reply"]` stays empty. The given `handler.py` converts this to "I couldn't answer that here. Please contact the Finance team."
