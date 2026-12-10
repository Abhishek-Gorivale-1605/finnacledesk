# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Changes:**
- Import `csv` from the standard library to read the CSV file
- Create a Pydantic model `GetMyExpenseClaimsInput` with no fields (to validate empty input)
- Add `@mcp.tool()` function `get_my_expense_claims` that:
  - Takes `ctx: Context` parameter only (no user-facing parameters)
  - Reads asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises error if no asker_id present
  - Opens and reads `data/expense_claims.csv`
  - Filters rows where `employee_id == asker_id`
  - Sorts by `expense_date` descending
  - Returns JSON list of claim objects with all 8 CSV columns
- Write a detailed docstring for the AI model describing the tool, fields, and formats

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - all 8 tests must pass
2. **Manual check E017:** `uv run tools_check.py --as E017` - must list only EXP-0033
3. **Manual check E012:** `uv run tools_check.py --as E012` - must list EXP-0031, EXP-0027 in that order
4. **System check:** `uv run check.py` - all checks must pass

## What We Will Not Do

- Change any given files (`mcp_runtime.py`, `tests/test_module3a.py`, data CSVs)
- Add pagination or filtering options
- Validate CSV data beyond matching employee_id
- Add a manager view or cross-employee queries
- Modify the MCP library version
- Add any input parameters to the tool
