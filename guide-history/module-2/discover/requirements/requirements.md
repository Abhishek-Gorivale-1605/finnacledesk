# Requirements - Module 2: RAG over the handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so answers come from the company's finance handbook instead of Gemini's general knowledge. The finance team must be able to verify every answer, so the desk shows only rule IDs that the search actually found—never hallucinated rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into one passage per rule (12 rules total), each containing:
- `rule_id`: The rule identifier (e.g., FIN-001)
- `title`: The rule's title (e.g., Meals)
- `text`: The rule's content, from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped
- `full_content`: The embedded text, formatted as `"{rule_id} {title}\n\n{text}"`

**How tested:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", proving rules don't overlap.

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant handbook passages, ranked by semantic similarity:
- Use Gemini embeddings (task type RETRIEVAL_QUERY for questions, RETRIEVAL_DOCUMENT for passages)
- Calculate similarity score as `1 - cosine_distance`, clamped to [0, 1]
- Return best matches first
- If no results, return empty list (let `open_collection()` raise error if index missing)

**How tested:** `test_the_closest_rule_comes_first()` uses a fake embedder that points to FIN-003, verifying it appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending score order, all scores in [0, 1], and all required fields present.

### FR3: Filter out hallucinated rule IDs
Only show rule IDs that both (a) the search found AND (b) the reply mentions:
- Extract all rule IDs from the reply using pattern `\b[A-Z]+-\d{3}\b` (case-sensitive)
- Keep only IDs that appear in the search results' passage list
- Return in the order the reply first mentions them (deduplicated)
- No AI call: plain Python string matching

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001 when search found only FIN-001 and FIN-003, expecting only FIN-001 in result. `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler flow with a reply citing real FIN-001 and fake FIN-099, verifying only FIN-001 appears in citations.

## Guardrails

### G1: No invented sources
**Risk:** Gemini might cite rule IDs it invents (e.g., FIN-099) that don't exist in the handbook.  
**Enforcement:** `found_rule_ids()` acts as a filter, keeping only IDs present in `passages` list. Handler uses this filtered list to build citations, so made-up IDs never reach the user.  
**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks FIN-099 doesn't appear as a citation.

### G2: Preserve rule boundaries
**Risk:** One rule's text might swallow the next rule if parsing is wrong, mixing unrelated content.  
**Enforcement:** `split_into_rules()` uses regex to find heading positions, then slices text from end of one heading to start of the next. Each rule gets only its own section.  
**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 text doesn't contain "FIN-003", proving boundaries are correct.

### G3: Score accuracy
**Risk:** Floating-point errors could produce scores outside [0, 1], confusing users or breaking confidence logic.  
**Enforcement:** Calculate score as `max(0.0, min(1.0, 1.0 - distance))`, clamping to valid range.  
**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### G4: No changes to given code
**Risk:** Accidentally modifying working parts could break Module 1 functionality or test infrastructure.  
**Enforcement:** Only implement the three specified functions. Leave `handler.py`, `gemini_client.py`, embedding logic, and test file unchanged.  
**Test:** Manual review of files changed before commit, plus all Module 1 and Module 2 tests passing.

## Success Criteria
1. All tests in `tests/test_module2.py` pass (except skipped live test)
2. `uv run build_index.py` outputs "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
