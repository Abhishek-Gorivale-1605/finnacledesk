# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing and retry decorator
- [x] Import time module (already imported)
- [x] Add `@retry` decorator with tenacity parameters above the function implementation
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - exponential backoff: 1s, 2s, 4s
- [x] Capture start time with `time.time()` at the beginning of the function

### Step 2: Create Gemini client
- [x] Create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Store in a variable for reuse

### Step 3: Call Gemini API
- [x] Create config object with `types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=` the config object created above
- [x] Store response in a variable

### Step 4: Extract response text
- [x] Get text from `response.text`
- [x] Handle case where text might be missing (use `getattr(response, 'text', '')` or similar)
- [x] Store as `reply` variable

### Step 5: Extract token counts
- [x] Access `response.usage_metadata`
- [x] Read `prompt_token_count` and store as `input_tokens`
- [x] Read `candidates_token_count` and store as `output_tokens`
- [x] Read `total_token_count` and store as `total_tokens`
- [x] Create `usage_metadata` dict with these three values

### Step 6: Calculate duration
- [x] Capture end time with `time.time()`
- [x] Calculate duration as `end_time - start_time`
- [x] Store as `duration` variable

### Step 7: Return result
- [x] Return dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": usage_metadata` (the dict with input/output/total tokens)
  - `"duration": duration`

### Step 8: Handle failures
- [x] The retry decorator automatically handles retries on exceptions
- [x] After 3 failed attempts, tenacity will raise the last exception
- [x] Catch all exceptions and re-raise as `GeminiAPIError("Brief error message")`

### Step 9: Add logging (optional but recommended)
- [x] Log info when call succeeds (tokens, duration)
- [x] Log warning on each retry attempt
- [x] The logger is already set up at module level

## Technical Notes

**Why we use a retry decorator instead of a loop:**
Tenacity's `@retry` decorator is cleaner than writing our own retry loop. It automatically handles:
- Counting attempts
- Calculating wait times with exponential backoff
- Re-raising exceptions after max attempts

**Why we measure time outside the decorated function:**
We need to include retry wait times in the duration. If we start timing inside the decorated function, each retry resets the timer. So we start timing before the first attempt.

**Why we wrap exceptions in GeminiAPIError:**
The handler expects this specific exception type to show users a friendly message. Any other exception would show as an unexpected error.

**Token count field mapping:**
Gemini's API uses: `prompt_token_count`, `candidates_token_count`, `total_token_count`
Our handler expects: `input_tokens`, `output_tokens`, `total_tokens`
We translate these names when building the return dict.
