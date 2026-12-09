# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to reliably communicate with Google's Gemini AI model, handling temporary failures through automatic retries and accurately reporting token usage for cost tracking.

## Functional Requirements

### FR1: Send message to Gemini with system instruction
The function must call Gemini's API with:
- The user's message text as content
- A system instruction that sets Gemini's behavior
- The correct model name (`gemini-3.5-flash-lite`)

**How tested:** Test `test_it_sends_the_question_and_the_instruction` verifies the message and config are passed correctly.

### FR2: Return Gemini's response text
The function must extract and return Gemini's reply text. If Gemini returns no text, return an empty string (not null, not an error).

**How tested:** Test `test_it_returns_the_answer` checks the reply field contains Gemini's text.

### FR3: Extract real token counts from response
The function must read three token counts from Gemini's `usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

These counts determine the cost shown to users and sent to LangSmith. Never estimate or calculate them.

**How tested:** Test `test_it_returns_the_real_token_counts` verifies the exact counts match what Gemini's response contains.

### FR4: Measure call duration including retries
The function must time the entire operation from start to finish, including all retry attempts and wait periods between them.

**How tested:** Test `test_it_reports_how_long_the_call_took` checks a numeric duration is returned.

### FR5: Retry on failures with exponential backoff
When Gemini's API call fails (any exception), automatically retry:
- Maximum 3 attempts total (not 3 retries after the first attempt)
- Wait time increases between attempts: 1 second, then 2 seconds, then 4 seconds (exponential backoff)
- If all 3 attempts fail, raise `GeminiAPIError` with a brief message

**How tested:** Test `test_a_failure_is_retried` checks a single failure is retried, and `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

## Guardrails

### G1: API key security
The API key must only be read from the `GEMINI_API_KEY` environment variable (loaded from `.env`). The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Returned in function results

**Enforcement:** Code reads key with `os.getenv("GEMINI_API_KEY")` only. No print, log, or write statements involve the key variable.

**How tested:** Manual inspection during code review. Finish stage runs key-leak check on staged files.

### G2: Preserve LangSmith integration
The `@traceable` decorator above the function must remain unchanged. This decorator sends call data to LangSmith for observability.

**Enforcement:** Code does not modify or remove the decorator line.

**How tested:** Visual inspection confirms decorator is present and unchanged in the final code.

### G3: Never fabricate token counts
Token counts must only come from Gemini's response metadata. The function must not calculate, estimate, or hard-code any token values.

**Enforcement:** Token counts are extracted only from `response.usage_metadata` fields. No arithmetic creates token values.

**How tested:** Test `test_it_returns_the_real_token_counts` uses a fake Gemini with specific counts and verifies they pass through exactly.

## Success Criteria
1. All tests in `tests/test_module1.py` pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a real answer with positive token counts
3. `uv run check.py` reports all checks PASS
