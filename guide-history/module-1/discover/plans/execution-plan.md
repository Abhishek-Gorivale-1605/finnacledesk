# Execution Plan - Module 1: The Gemini Call

## Overview
Implement the body of `call_gemini()` function in `gemini_client.py` to call Google's Gemini API with retry logic and proper token tracking.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of the `call_gemini()` function (currently raises `NotImplementedError`)

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

**Implementation approach:**
1. Add timing: capture start time before first attempt
2. Create Gemini client with API key from environment
3. Wrap the API call with tenacity retry decorator (3 attempts, exponential backoff)
4. Call `client.models.generate_content()` with model, message, and system instruction config
5. Extract reply text from response (handle empty text as empty string)
6. Extract token counts from `response.usage_metadata`
7. Calculate total duration
8. Return dict with reply, usage_metadata, and duration
9. If all retries fail, raise `GeminiAPIError`

## Files That Will NOT Change
- `handler.py` - already correctly calls `call_gemini()` and handles errors
- `main.py` - web server routes, no changes needed
- `ask.py` - CLI tool, works once `call_gemini()` is implemented
- `check.py` - validation script, no changes needed
- `tests/test_module1.py` - locked test file
- `ui/` folder - pre-built chat interface
- `.env` - contains API keys, never modified by code
- `pyproject.toml` - dependencies are already correct

## Tests to Run
1. **Unit tests:** `uv run pytest tests/test_module1.py` - should pass all tests except the `@live` marked one
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - should return a real answer with token counts
3. **System check:** `uv run check.py` - should pass all validation checks
4. **Web route test:** Send POST to `http://127.0.0.1:8000/api/chat` with test message - should return valid response

## What We Will NOT Do
- Do not modify the given files (handler, main, ask, check, UI)
- Do not change the test file `tests/test_module1.py`
- Do not add new dependencies to `pyproject.toml`
- Do not modify the `@traceable` decorator or its parameters
- Do not add configuration files or environment variables beyond what exists
- Do not implement features beyond Module 1 scope (no conversation history, no image handling in this module)

## Scope Boundaries
This module implements only the basic Gemini call with retries. Future modules will add:
- Conversation history handling
- Image/multimodal input support
- Handbook search and citations
- Confidence scoring
