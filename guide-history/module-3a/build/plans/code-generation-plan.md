# Code Generation Plan - Module 3a

## Step 1: Import csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other standard library imports

## Step 2: Create the input validation model
- [x] Add `GetMyExpenseClaimsInput` Pydantic model after `SearchHandbookInput`
- [x] Model has no fields (empty class body or just `pass`)
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the tool takes no input."

## Step 3: Write the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model covering:
  - What it returns: JSON list of the authenticated employee's expense claims
  - Sort order: newest first by expense date
  - That it takes no input
  - Each field and format: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (integer rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD)

## Step 4: Get and validate the asker
- [x] Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add log line: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if asker_id is None or empty
- [x] If missing, raise `ValueError("No asker_id in request metadata")`

## Step 5: Read and filter the CSV
- [x] Open `data/expense_claims.csv` with csv.DictReader
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

## Step 6: Sort by expense_date descending
- [x] Sort the list using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts the most recent expense date first

## Step 7: Return JSON
- [x] Convert the sorted list to JSON with `json.dumps(claims, ensure_ascii=False)`
- [x] Return the JSON string

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031, EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass
