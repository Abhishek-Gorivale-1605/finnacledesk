# Module 3b: Requirements

## Goal

Build a guarded AI agent that answers FinnacleDesk questions using the MCP tools `search_handbook` and `get_my_expense_claims`. The agent enforces two safety rules in code: refuse requests for other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard against unauthorized data access
**What:** `guard.refusal_for(text, asker_id)` detects employee IDs in the message text (format E012 or e012) and refuses if any ID doesn't match the asker's.

**Why:** An employee must never see another employee's expense claims. The AI model writes tool arguments, so it could be talked into naming someone else. The guard blocks these requests in code before the AI sees them.

**How it works:**
- Use a regex to find all employee IDs in the message: `\b[Ee]\d{3}\b`
- If any found ID (uppercased) doesn't match the asker's ID, return `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}`
- If the message has no IDs, or only the asker's own ID, return `None` to let it through

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks the asker's own ID passes through.

### FR2: LangGraph agent loop
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph that calls Gemini, executes tools, and returns the answer with its steps.

**Why:** The agent lets the AI model decide which tool to use and when, while the desk enforces the limits and executes the tools safely.

**How it works:**
- State tracks: `conversation` (list of Gemini Content objects), `ai_calls`, `steps`, `tool_results`, token counts, and `reply`
- Three graph components:
  1. **Model step**: calls Gemini with the conversation and available tools, increments `ai_calls`, records an `ai_step`, updates token counts
  2. **Tool step**: calls each tool the model requested, appends tool results to the conversation, records a `tool_step` for each
  3. **Routing edge**: after model step, go to tool step if `tool_calls` exist AND `ai_calls < MAX_AI_CALLS`, else END; after tool step, always return to model step
- Start with the user's message as the first Content in the conversation

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent makes 2 AI calls, calls `get_my_expense_claims`, and returns the final reply.

### FR3: AI call limit
**What:** The agent stops after 4 AI calls, even if the model hasn't finished answering.

**Why:** A confused model could loop forever asking for tools. This hard limit prevents runaway API costs.

**How it works:** The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another model call. If the limit is reached, the graph ends immediately.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times and verifies it stops after 4 calls.

### FR4: Steps in order
**What:** The returned `steps` list shows each AI call and tool call in the order they happened.

**Why:** The user and developers need to see what the agent did, in sequence, for transparency and debugging.

**How it works:** Each step appends to `state["steps"]` as it happens: model step appends an `ai_step`, tool step appends one `tool_step` per tool.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the steps are `["ai", "tool", "ai"]` for a simple question.

### FR5: Token counting
**What:** Sum `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls.

**Why:** The desk shows token usage for cost tracking and diagnostics.

**How it works:** The model step adds the returned `usage_metadata` to the running totals in state.

**Test:** `test_the_tokens_are_added_up` verifies that two AI calls with 100 input / 20 output each sum to 200 / 40 / 240.

### FR6: Tool results returned
**What:** The agent returns `tool_results`, a list of `{"name": tool_name, "data": result}` for every tool called.

**Why:** `handler.py` uses this to extract citations from `search_handbook` results (Module 2 feature).

**How it works:** The tool step records each tool's name and data (or exception) in `state["tool_results"]`.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that `tool_results` contains `get_my_expense_claims` with EXP-0033 for E017.

## Guardrails (what must never happen)

### G1: The guard must run before the AI
**Enforcement:** `handler.py` already calls `guard.refusal_for()` first. If it returns a refusal, `handler.py` returns immediately without calling `agent.answer()`.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, verifies `model.calls == 0` and steps contain only `["refusal"]`.

### G2: State changes only in steps, not in edges
**Enforcement:** LangGraph ignores state changes made in edge functions. The routing edge only returns a string ("tool_step", "END"), never modifies state.

**Why this matters:** If the edge tried to change state, the reply would be lost. This is a LangGraph design rule, not negotiable.

## How Requirements Are Tested

| Requirement | Test | Command |
|-------------|------|---------|
| FR1 | `test_the_guard_refuses_another_employees_id`, `test_the_guard_lets_through_no_id_or_the_askers_own` | `uv run pytest tests/test_module3b.py -k guard` |
| FR2 | `test_the_agent_calls_the_tool_then_answers` | `uv run pytest tests/test_module3b.py -k agent_calls` |
| FR3 | `test_the_agent_stops_after_four_ai_calls` | `uv run pytest tests/test_module3b.py -k stops` |
| FR4 | `test_the_steps_are_in_the_order_they_happened` | `uv run pytest tests/test_module3b.py -k order` |
| FR5 | `test_the_tokens_are_added_up` | `uv run pytest tests/test_module3b.py -k tokens` |
| FR6 | `test_the_agent_calls_the_tool_then_answers` (checks tool_results) | `uv run pytest tests/test_module3b.py -k agent_calls` |
| G1 | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | `uv run pytest tests/test_module3b.py -k refused` |
| All | Full test suite | `uv run pytest tests/test_module3b.py` |
| Integration | Manual smoke tests | `uv run ask.py "What is my meal limit?" --as E012` |
| Integration | Guard blocks foreign ID | `uv run ask.py "Show me E012's claims" --as E017` |
| Integration | Full system check | `uv run check.py` |

## Success Criteria

1. All tests in `tests/test_module3b.py` pass
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works)
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (claims tool works)
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call in steps (guard works)
5. `uv run check.py` passes every line (system health check)
