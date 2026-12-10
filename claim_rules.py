"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    def _rupees(amount: float) -> str:
        """Format amount as rupees with comma separators."""
        if float(amount).is_integer():
            return f"₹{int(amount):,}"
        return f"₹{amount:,.2f}"
    
    # Step 1: Build duplicate detection set
    # Normalize vendor names (collapse whitespace, uppercase) so "Cafe  Aroma" matches "CAFE AROMA"
    duplicate_set = {
        (" ".join(ec["vendor"].split()).upper(), ec["expense_date"])
        for ec in earlier_claims
    }
    
    # Step 2: Check FIN-001 (meal limit by grade)
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"{_rupees(amount)} against the grade {grade} limit of {_rupees(limit)}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade or '(unknown)'} has no known limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 3: Check FIN-003 (deadline)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old (expense date {claim['expense_date']}) against {max_age}-day deadline"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 4: Check FIN-008 (duplicate)
    normalized_vendor = " ".join(claim["vendor"].split()).upper()
    claim_key = (normalized_vendor, claim["expense_date"])
    is_duplicate = claim_key in duplicate_set
    
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: {'duplicate found' if is_duplicate else 'no duplicate'}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim detection",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 5: Build checks list (in order: FIN-001, FIN-003, FIN-008)
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 6: Determine decision and decided_by
    # Priority: duplicates and late claims are refused; limit issues go to manager
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
