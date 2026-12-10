# Module 3b: Requirement Verification Questions

## Assumptions I'm Making

1. **Staff ID pattern**: Employee IDs follow the format E followed by 3 digits (like E012), and users might type them in lowercase (e012).
2. **Case sensitivity**: The guard checks both uppercase and lowercase variations of staff IDs.
3. **LangGraph state structure**: The state will track the conversation (list of Gemini Content objects), AI call count, steps, tokens, and tool results.
4. **Tool execution**: Tools run sequentially, not in parallel, since each might depend on what the model learns.
5. **Empty reply**: If the agent stops at the 4-call limit without getting an answer from the model, the reply is empty.
6. **Model decision**: The routing edge checks if the model asked for tools AND we haven't hit MAX_AI_CALLS yet.

---

## Question 1: Guard refusal message wording

When the guard detects a request for another employee's claims, what should the refusal title and reason say?

**Options:**
- **A) [Recommended]** Title: "Access restricted", Reason: "You can only view your own expense claims and information."
- B) Title: "Unauthorized request", Reason: "Cannot access another employee's data."
- C) Title: "Privacy violation", Reason: "The system cannot show another employee's claims."
- D) Other (please describe)

**Why I recommend this:** It's clear, polite, and explains the boundary without being technical. The tests only check that title and reason exist, not their exact wording.

[Answer]: A

---

## Question 2: What if the message contains multiple employee IDs?

If a message mentions "Compare E012 and E017's claims", should the guard refuse?

**Options:**
- **A) [Recommended]** Refuse if ANY staff ID in the message is not the asker's own ID.
- B) Refuse only if ALL staff IDs in the message are not the asker's.
- C) Refuse only if exactly one foreign ID is mentioned.
- D) Other (please describe)

**Why I recommend this:** Safest approach: even one foreign ID is a privacy concern. If someone asks "Compare my claims (E017) with E012's", that still tries to access E012's data.

[Answer]: A

---

## Question 3: LangGraph state structure

What fields should the state TypedDict contain?

**Options:**
- **A) [Recommended]** `conversation` (list of Content), `ai_calls` (int), `steps` (list), `tool_results` (list), `input_tokens`, `output_tokens`, `total_tokens`, `reply` (str)
- B) Only `conversation`, `ai_calls`, and `steps` — calculate the rest at the end
- C) Add a `should_continue` boolean flag to control the routing
- D) Other (please describe)

**Why I recommend this:** These fields match what `answer()` must return, and tracking them in state makes the final result straightforward to assemble.

[Answer]: A

---

## Question 4: When tools are called in parallel

If the model asks for multiple tools in one turn (e.g., both search_handbook and get_my_expense_claims), should we:

**Options:**
- **A) [Recommended]** Call them one by one in the order the model listed them, so each tool_step records separately.
- B) Call them in parallel with asyncio.gather for speed.
- C) The tests show the model only asks for one tool at a time, so handle only single tool calls.
- D) Other (please describe)

**Why I recommend this:** Option A keeps the steps in a clear sequence. The tests expect steps like ["ai", "tool", "ai"], and calling tools one by one makes that natural.

[Answer]: A

---

## Question 5: What happens when a tool call fails?

If `call_tool()` raises an exception, should the agent:

**Options:**
- **A) [Recommended]** Catch the exception, record it in the tool result as an error, pass it back to the model, and let the model decide what to say.
- B) Stop immediately and return an error to the user.
- C) Skip the failed tool and continue with the next one.
- D) Other (please describe)

**Why I recommend this:** The model can explain the problem to the user in natural language. The given `tool_step()` already handles exceptions, and `tool_reply()` accepts errors.

[Answer]: A

---

## Question 6: Routing edge logic

The edge should send the work to the tool step if:

**Options:**
- **A) [Recommended]** The model's last response has tool_calls AND ai_calls < MAX_AI_CALLS
- B) The model's last response has tool_calls (no call limit check in the edge)
- C) The model's last response has tool_calls OR ai_calls < MAX_AI_CALLS
- D) Other (please describe)

**Why I recommend this:** Both conditions must be true. If we hit the limit, we stop even if the model asked for tools. The tests check that the agent stops after 4 AI calls.

[Answer]: The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model.

---

## Question 6:Should the agent remember earlier messages? 
[Answer]: "No, not in this module. Memory is in the full build only."


## Question 7:What does the agent's state keep?
[Answer]: "The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order."


## Question 8 :What happens at 4 AI calls? 
[Answer]: "Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."