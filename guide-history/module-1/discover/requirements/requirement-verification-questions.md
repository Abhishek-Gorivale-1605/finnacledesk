# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry on all exception types, or only specific ones (like network errors, 503 Service Unavailable)?

**Options:**
- A. Retry on all exceptions (RuntimeError, ValueError, network errors, etc.)
- B. Retry only on specific exceptions that indicate temporary issues (like 503, timeout, connection errors)
- C. Retry on all exceptions except authentication errors (401, 403)
- D. Other (please describe)

**Recommended:** A - The test file uses RuntimeError as an example, and production Gemini errors could be various types. Retrying all exceptions is simpler and matches the test expectations.

[Answer]: A, Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

## Question 2: Empty response handling
If Gemini returns a successful response but with empty text, should we:

**Options:**
- A. Return an empty string in the "reply" field (as the docstring suggests)
- B. Treat it as an error and retry
- C. Return a default message like "No response generated"
- D. Other (please describe)

**Recommended:** A - The docstring explicitly says `reply: the answer's text ("" if there is none)`, so we should return empty string and let the handler decide what to show the user.

[Answer]: A, Return the empty string as it is.

## Question 3: Duration measurement with retries
When calculating the "duration" field, should we:

**Options:**
- A. Include the total time for all attempts (including waits between retries)
- B. Only measure the time of the successful call
- C. Sum only the actual API call times, excluding retry wait periods
- D. Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries", so we should time from the start of the first attempt to the end of the successful one, including all waits.

[Answer]: A, Yes: the total time, including the retries and waits, as the docstring says.

## Question 4: Logging during retries
Should we log each retry attempt, or only log the final success/failure?

**Options:**
- A. Log each retry attempt with details (attempt number, error)
- B. Only log when all retries are exhausted (final failure)
- C. Log only successful calls
- D. Other (please describe)

**Recommended:** A - For debugging and monitoring in production, it's helpful to see when retries happen. The logger is already configured in the file.

[Answer]: No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

## Question 5: What does the error say after the last attempt? [Answer]: "A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings."

## Question 6: Which names do the token counts use? 
[Answer]: "Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata."

## Question 7: What if usage_metadata is missing from the response? [Answer]: "Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names."

## Assumptions
1. The `genai.Client` and `generate_content` API match the structure shown in the rules and test file
2. The response object has a `.text` attribute for the reply and `.usage_metadata` with the token count fields
3. Tenacity decorators work with the `@traceable` decorator (they should stack correctly)
4. The API key in `.env` is valid and the GEMINI_API_KEY environment variable is set
5. The model name `gemini-3.5-flash-lite` is correct and available
