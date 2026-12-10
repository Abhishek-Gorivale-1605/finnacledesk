# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate an expense claim based on three financial rules, without any AI involvement. The function must be pure Python: no AI call, no file access, no database query, no clock. This makes it impossible to manipulate through prompt injection and easy to test.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively from the rules dict. A claim exactly at the limit passes. One rupee over goes to manager review. If the grade is empty or has no limit in the rules dict, send to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check expense age deadline (FIN-003)
The expense must be at most `max_age_days` old (30 days from the rules dict). Age is calculated as today minus the expense date. 30 days passes, 31 days fails and is refused with decided_by "FIN-003". The expense_date arrives as a "YYYY-MM-DD" string and must be compared as a `datetime.date` object, not text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Detect duplicate claims (FIN-008)
Refuse if an earlier claim has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalized_vendor, date) pairs once from earlier_claims at the start of the function. Each check is then a single set lookup. A duplicate is refused with decided_by "FIN-008". Same vendor on a different date is not a duplicate.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Check all three rules and prioritize refusals
Always check all three rules so the checks list is complete for transparency. If FIN-008 (duplicate) fails, refuse with decided_by "FIN-008" even if FIN-003 (deadline) also fails. If only FIN-003 fails, refuse with decided_by "FIN-003". If all three pass, approve with decided_by "AUTO-001". If FIN-001 (meal limit) fails but the others pass, send to manager_review with decided_by "".

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Return decision with check details
Return a dict with keys: `decision` ("approved", "refused", or "manager_review"), `decided_by` (rule ID or ""), and `checks` (a list of three check dicts). Each check has `rule_id` (e.g. "FIN-001"), `name` (short description like "Meal limit by grade"), `checked` (what was compared, with amounts as whole rupees with commas like "₹1,200 against the grade 3 limit of ₹2,500"), and `passed` (boolean).

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: No AI involvement.** The decision is made by deterministic code logic. A model could be fooled by text on a receipt saying "pre-approved" or "pay now", but code checking numeric rules cannot.

**G2: Conservative escalation.** Anything not clearly fine goes to manager_review, never to automatic approval. Over the limit goes to the manager. No limit known for a grade goes to the manager. Only claims passing all three rules with known limits can be approved automatically.

**G3: Pure function.** Everything decide_claim() needs arrives as arguments: the claim data, the rules, the earlier claims, and today's date. No external dependencies (files, database, clock, random, AI) means the function is easy to test and impossible to manipulate through side channels.

**G4: Transparent auditing.** All three checks appear in the checks list with what was compared and whether it passed, even when the claim is refused or escalated. An employee or auditor can see exactly why a decision was made.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module4.py` to verify all 11 locked tests pass: approval at and over limits, deadline at 30 and 31 days, duplicate detection with vendor normalization, rule priority, and check details.

2. **Full test suite:** Run `uv run pytest` to ensure earlier modules' tests still pass.

3. **End-to-end test:** File receipt RC-14 as E012 through ask.py and confirm automatic approval (AUTO-001).

4. **Code quality:** Run `uv run check.py` to verify formatting, linting, and type hints.
