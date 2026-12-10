# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims, filtered by who is authenticated, with zero opportunity for the AI model to access another employee's data.

## Functional Requirements

### FR1: Tool Declaration
The tool is named `get_my_expense_claims` and registered with `@mcp.tool()` in `finnacle_mcp_server/server.py`.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero Input Parameters
The tool accepts no input parameters at all. A Pydantic model with no fields validates the empty input.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes - the tool's input schema has no properties.

### FR3: Asker Identification from System Only
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker is present, the tool raises an error containing the word "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes - calling with no meta returns `isError=True` and message contains "asker".

### FR4: Filter Claims by Employee
The tool reads `data/expense_claims.csv` and returns only rows where `employee_id` matches the asker's ID. If the employee has no claims, return an empty list `[]`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes - E017 sees only EXP-0033. `uv run tools_check.py --as E017` lists only EXP-0033. `test_an_unknown_employee_gets_no_claims` passes - E999 gets `[]`.

### FR5: Sort Newest First by Expense Date
Claims are sorted by `expense_date` descending (most recent expense first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes - E012's claims are `["EXP-0031", "EXP-0027"]` (Dec 2 before Nov 20).

### FR6: Return All CSV Columns as JSON
Each claim is a JSON object with every column from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain in YYYY-MM-DD format. Amounts are integers (no currency symbol). Empty fields (like `decided_by` for pending claims) are empty strings.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes - all 8 fields present, `expense_date` is "2026-12-07".

### FR7: AI Model Description
The tool's docstring describes for the AI model: what the tool returns (a JSON list of the authenticated employee's expense claims, newest first), each field and its format (dates as YYYY-MM-DD, amounts in rupees as integers), and that it takes no input.

**Test:** Manual review of the docstring against this requirement.

### FR8: Logging to Standard Error Only
The tool logs using `logger.info()` or `logger.error()`, never `print()`, because stdout is the MCP protocol channel.

**Test:** Manual review - no `print()` statements in the tool function.

## Guardrails

### G1: Model Cannot Choose Employee
The tool's Pydantic input model has zero fields. The model writes the tool's arguments, so giving it no way to pass an employee ID means it cannot access another employee's data.

**How enforced:** Pydantic model with no fields; test verifies `inputSchema.properties` is empty or absent.

### G2: Asker from System, Never from Model
The asker ID comes from `ctx.request_context.meta`, which `mcp_runtime.py` sets from the authenticated session. The model never sees or writes this value.

**How enforced:** `mcp_runtime.py` (given, unchanged) puts asker_id in meta; tool reads it with `getattr()`. No function parameter for asker_id.

### G3: No Asker = No Data
If `asker_id` is missing from meta, the tool raises an error immediately. It never returns claims without knowing who is asking.

**How enforced:** `if not asker_id: raise ValueError("message with 'asker'")` before reading the CSV.

## Out of Scope
- Pagination (all claims returned)
- Date range filtering
- Status filtering
- Claims for other employees (manager view)
- Writing or updating claims
