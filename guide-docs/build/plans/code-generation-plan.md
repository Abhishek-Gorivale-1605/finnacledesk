# Module 4: Code Generation Plan

## Steps

### Step 1: Build the duplicate detection set
- [x] Extract vendor and expense_date from each dict in `earlier_claims`
- [x] Normalize each vendor: `" ".join(vendor.split()).upper()` (collapse whitespace, uppercase)
- [x] Create a set of `(normalized_vendor, expense_date)` tuples
- [x] Add a brief comment explaining why we normalize (for the student's learning)

### Step 2: Check FIN-001 (meal limit by grade)
- [x] Get the grade from the claim dict
- [x] Look up the limit for that grade in `rules["meal_limit"]` (returns None if grade not found)
- [x] Compare `claim["amount"]` against the limit
- [x] Determine if the check passed: amount <= limit (and limit exists)
- [x] Build the check dict with rule_id "FIN-001", name "Meal limit by grade", checked string showing amount vs limit with rupee formatting, and passed boolean

### Step 3: Check FIN-003 (deadline)
- [x] Parse `claim["expense_date"]` to a date object using `date.fromisoformat()`
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare age against `rules["max_age_days"]`
- [x] Determine if the check passed: age <= max_age_days
- [x] Build the check dict with rule_id "FIN-003", name "Expense submission deadline", checked string showing age vs deadline, and passed boolean

### Step 4: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor the same way as in Step 1
- [x] Create a tuple: `(normalized_vendor, claim["expense_date"])`
- [x] Look up the tuple in the duplicate set (fast O(1) lookup)
- [x] Determine if the check passed: tuple not in set
- [x] Build the check dict with rule_id "FIN-008", name "Duplicate claim detection", checked string describing the vendor and date, and passed boolean

### Step 5: Build the checks list
- [x] Combine the three check dicts into a list in order: FIN-001, FIN-003, FIN-008
- [x] This ensures transparency: all checks are shown even if some fail

### Step 6: Determine decision and decided_by
- [x] Check if FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else check if FIN-003 failed (deadline): decision = "refused", decided_by = "FIN-003"
- [x] Else check if FIN-001 failed (meal limit): decision = "manager_review", decided_by = ""
- [x] Else all three passed: decision = "approved", decided_by = "AUTO-001"
- [x] Add a brief comment explaining the priority order (duplicates and late claims are refused, limit issues go to manager)

### Step 7: Return the result dict
- [x] Return dict with keys: decision, decided_by, checks
- [x] Verify the structure matches the docstring contract

### Step 8: Helper function for rupee formatting
- [x] Create a small helper function `_rupees(amount)` to format amounts as "₹1,200" or "₹2,500"
- [x] Use this in the checked strings for consistent formatting
- [x] Check if amount is a whole number to avoid unnecessary decimals

## Verification After Implementation

After writing the code, before stopping:
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [x] Run `uv run pytest` and verify no regressions (earlier modules still pass)
- [x] Run `uv run check.py` and verify no linting or formatting issues
- [x] Quote the actual test output in the stop message
