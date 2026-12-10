# Module 4: Requirement Verification Questions

## Questions

### Q1: When a claim fails multiple rules, which decided_by value should be returned?

The docstring says to check rules "in this order" and specifies that FIN-008 (duplicate) wins over FIN-003 (deadline). Should we:

A. Return the first rule that fails (stop at the first failure)  
B. Check all three rules but return FIN-008 if it fails, otherwise FIN-003 if it fails, otherwise "" for manager_review  
C. Check all three rules and return whichever failed, prioritizing duplicates over deadline  
D. Other (please describe)

**Recommended:** B. Check all three rules but return FIN-008 if it fails, otherwise FIN-003 if it fails, otherwise "" for manager_review

**Reason:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this priority, and all three checks should appear in the checks list for transparency.

[Answer]: B

---

### Q2: For the duplicate check, should we normalize vendor names by stripping leading/trailing spaces only, or also collapse internal multiple spaces to single spaces?

The docstring example shows "Cafe  Aroma" matching "CAFE AROMA" (two spaces reduced to one). Should we:

A. Strip leading/trailing spaces only: "Cafe  Aroma " becomes "Cafe  Aroma"  
B. Collapse all whitespace: "Cafe  Aroma " becomes "Cafe Aroma" (single space)  
C. Remove all whitespace: "Cafe  Aroma" becomes "CafeAroma"  
D. Other (please describe)

**Recommended:** B. Collapse all whitespace to single spaces and strip, then uppercase for comparison

**Reason:** The example in the docstring explicitly shows two spaces becoming one space when matching.

[Answer]: B,Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

---

### Q3: What should the "checked" field contain for each rule in the checks list?

Each check needs {"rule_id", "name", "checked", "passed"}. Should "checked" be:

A. A short phrase like "amount vs limit" or "expense date vs deadline"  
B. A complete sentence with actual values: "₹2600 against limit of ₹2500 for grade 3"  
C. Just the values being compared: "2600, 2500"  
D. Other (please describe)

**Recommended:** B. A complete sentence with actual values showing what was compared

**Reason:** The test `test_each_check_says_what_was_compared` expects something meaningful, and claim_decision.py's AUTO-001 checks use full sentences with values.

[Answer]: B

---

### Q4: For the checks list, what should be the "name" field for each rule?

Should we:

A. Use the rule ID: "FIN-001", "FIN-003", "FIN-008"  
B. Use descriptive names: "Meal limit check", "Expense age deadline", "Duplicate detection"  
C. Use the full rule names from the handbook: "Daily meal limit by grade", "Expense submission deadline", "Duplicate claim detection"  
D. Other (please describe)

**Recommended:** B. Use short descriptive names that explain what the rule checks

**Reason:** The claim_decision.py AUTO-001 checks use descriptive names like "A meal receipt", making the checks readable for the employee.

[Answer]: B

---

### Q5: When converting expense_date from string to datetime.date for comparison, should we handle invalid date formats?

The claim dict has expense_date as "YYYY-MM-DD" string. Should we:

A. Assume the format is always correct and use datetime.date.fromisoformat() without try/except  
B. Add try/except and send invalid dates to manager_review  
C. Add try/except and refuse invalid dates  
D. Other (please describe)

**Recommended:** A. Assume the format is always correct

**Reason:** The docstring says decide_claim() receives everything it needs as arguments. Date validation is claim_decision.py's responsibility, not ours. Pure functions trust their inputs.

[Answer]: A

---

### Q6: Should we include explanatory comments in the code for learning purposes?

Since this is a classroom module for a student learning about AI safety with money:

A. Add comments explaining why each rule is checked and what could go wrong  
B. Add minimal comments only for complex parts (like the duplicate set construction)  
C. Write self-documenting code with clear variable names, no comments needed  
D. Other (please describe)

**Recommended:** B. Add minimal comments for the duplicate set construction and rule priority logic

**Reason:** The student is learning, but over-commenting can clutter code. Focus comments on the safety-critical pattern (the set-based duplicate check) and the rule ordering requirement.

[Answer]: B

---

### Q7: How is the claim's age worked out? 
[Answer]: "Today (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003."

### Q8: What should each check's description say? 
[Answer]: "What was compared, in plain words, with amounts as whole rupees with commas, for example '₹1,200 against the grade 3 limit of ₹2,500'."

### Q9: What is decided_by when all three rules pass? 
[Answer]: "AUTO-001."

### Q10: When does a claim go to the manager? 
[Answer]: "A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to the manager."

## Assumptions

1. **Date comparison:** The `today` parameter is always a valid `datetime.date` object, and `expense_date` in the claim is always a valid "YYYY-MM-DD" string that can be parsed with `date.fromisoformat()`.

2. **Rules structure:** The `rules` dict will always have both `meal_limit` (a dict mapping grade strings to float amounts) and `max_age_days` (an int). We don't need to handle missing keys.

3. **Earlier claims structure:** Each dict in `earlier_claims` has both "vendor" and "expense_date" keys with string values. Empty list means no earlier claims.

4. **Grade can be empty:** A grade of "" (empty string) in the claim means unknown grade, which should go to manager_review since there's no limit to compare against.

5. **Checks list order:** The checks should appear in the list in the order they are checked: FIN-001, FIN-003, FIN-008.

6. **All rules are always checked:** Even if FIN-001 fails, we still check FIN-003 and FIN-008 so all three checks appear in the checks list for complete transparency.
