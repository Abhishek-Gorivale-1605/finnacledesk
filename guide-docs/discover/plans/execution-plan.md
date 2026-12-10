# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Why:** This is the only deliverable for Module 4. The function signature, docstring, and imports are already in place.

**Changes:**
- Build a set of normalized (vendor, date) pairs from `earlier_claims` for fast duplicate lookups
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age in days and compare against max_age_days
- Check FIN-008: look up (normalized vendor, expense date) in the duplicate set
- Build a checks list with three entries, each showing what was compared
- Determine decision and decided_by based on which rules passed/failed
- Return the result dict

## Tests to Run

### Unit tests for decide_claim()
Run `uv run pytest tests/test_module4.py` to verify:
- Approval at exactly the meal limit
- Manager review for one rupee over the limit
- Different limits for different grades
- Manager review when grade has no known limit
- 30-day deadline passes, 31-day fails and is refused
- Duplicate detection with vendor normalization (capitals, extra spaces)
- Same vendor on different date is not a duplicate
- Duplicate takes priority over deadline failure
- All three rules pass gives approval with AUTO-001
- Each check shows what was compared

### Full test suite
Run `uv run pytest` to ensure no regressions in earlier modules (Modules 1-3b).

### End-to-end test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` (read and confirm receipt)
2. `uv run ask.py "Yes, file it" --as E012` (file the claim)
3. Verify response contains "Approved automatically (AUTO-001)"

### Code quality
Run `uv run check.py` to verify code formatting, linting, and type hints.

## What We Will Not Do

- **No new files:** The module changes only `claim_rules.py`. The test file `tests/test_module4.py` is locked.
- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` are given and work as-is.
- **No extra features:** No logging, no additional validation beyond the three rules, no fancy error messages. The docstring defines the contract completely.
- **No database or file access in decide_claim():** All data arrives as arguments. The function is pure and testable in isolation.

## Implementation Notes

**Vendor normalization:** Convert to uppercase and collapse multiple spaces to single spaces with `" ".join(vendor.split()).upper()`. This handles the docstring example: "Cafe  Aroma " becomes "CAFE AROMA".

**Date comparison:** Parse `claim["expense_date"]` with `date.fromisoformat()` and compare date objects, never strings. Age is `(today - expense_date).days`.

**Check format:** Each check dict has `rule_id`, `name` (short description), `checked` (what was compared with actual values formatted as rupees with commas), and `passed` (boolean).

**Rule priority for refusals:** Check all three, but if multiple fail, return FIN-008 (duplicate) over FIN-003 (deadline) over "" (manager review for limit issues).
