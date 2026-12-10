# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] Convert matches to list and iterate with index to find next heading position
- [x] For each match:
  - [x] Extract `rule_id` from group(1) and `title` from group(2)
  - [x] Find text start position: `match.end()` (after the heading line)
  - [x] Find text end position: start of next heading, or `len(text)` if last rule
  - [x] Slice text from start to end and strip whitespace
  - [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to vectorize the question
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract `distances`, `ids`, and `metadatas` from result (each is a list of lists)
- [x] Build passages list by iterating through the first inner lists:
  - [x] For each index i in range(len(result['ids'][0])):
    - [x] Get distance, rule_id, and metadata at index i
    - [x] Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
    - [x] Build passage dict with rule_id, title, text, source (from metadata), and score
    - [x] Append to passages list
- [x] Return passages list (already in best-first order from Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply: `mentioned_ids = RULE_ID.findall(reply)`
- [x] Create result list and seen set for deduplication
- [x] For each mentioned_id in mentioned_ids:
  - [x] If mentioned_id in valid_ids and mentioned_id not in seen:
    - [x] Add mentioned_id to result list
    - [x] Add mentioned_id to seen set
- [x] Return result list

### Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all tests pass
- [x] Check that the live test is skipped (not run without RUN_LIVE=1)
- [x] Verify test output shows all non-live tests passed

### Step 5: Build the index
- [x] Run `uv run build_index.py` to build the real Chroma index
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with index files

### Step 6: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Verify citations list only contains rule IDs mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (it doesn't exist)

### Step 7: Final validation
- [x] Run `uv run check.py` to verify code quality
- [x] Ensure all checks pass (no errors or warnings)
- [x] Review changed files to confirm only the three functions were modified

## Notes
- Each step will be checked off as it's completed in the same response
- Steps 1-3 are code implementation, steps 4-7 are verification
- If any test fails, debug and fix before moving to next step
