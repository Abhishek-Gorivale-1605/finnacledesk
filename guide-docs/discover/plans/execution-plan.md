# Execution Plan - Module 2

## Overview
Implement three functions to enable RAG (retrieval-augmented generation) over the finance handbook. The functions split the handbook into searchable chunks, find relevant passages, and filter out hallucinated rule IDs.

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Parse the cleaned handbook markdown into a list of rule dictionaries.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., `### **FIN-001 Meals**`)
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, slice text from end of its heading to start of next heading (or end of document)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this approach:** Regex gives us exact heading positions, and slicing between them ensures clean boundaries. This is simpler than line-by-line parsing and matches what the test expects.

### 2. `handbook_search.py` - `search()` function
**What:** Return the TOP_K closest handbook passages to a question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract distances, ids, and metadatas from the query result
- For each result, build a dict with rule_id, title, text, source (from metadata) and score (1 - distance, clamped to [0, 1])
- Return the list (Chroma already returns best-first order)

**Why this approach:** Chroma's `.query()` method does the heavy lifting (cosine similarity search). We just convert its output format to our passage format and calculate the score.

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Filter the reply's rule IDs to only those the search found.

**How:**
- Extract the set of rule_ids from passages list
- Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in reply
- Iterate through the found IDs, keeping only those in the passages set
- Track seen IDs to deduplicate (keep first mention only)
- Return the filtered, deduplicated list in order

**Why this approach:** Plain Python string matching with a set lookup is fast and clear. No AI needed—just filter what Gemini said against what we actually found.

## Tests to Write
No new test files needed. The locked `tests/test_module2.py` covers all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - validates FR1
- `test_each_rule_has_its_id_title_and_text()` - validates FR1 boundaries
- `test_the_closest_rule_comes_first()` - validates FR2 ordering
- `test_passages_are_best_first_with_all_their_fields()` - validates FR2 scores
- `test_only_rule_ids_the_search_found_are_kept()` - validates FR3
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates FR3 end-to-end

## What We Will Not Do
- **Not changing** any given functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, or `handle()`
- **Not changing** the locked test file `tests/test_module2.py`
- **Not adding** conversation history support (Module 1 ignores it; still the case here)
- **Not changing** the UI, server, or any Module 1 code
- **Not adjusting** the TOP_K constant (stays at 5)
- **Not implementing** the live test (marked `@pytest.mark.live`, runs only with RUN_LIVE=1)

## Implementation Order
1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` to verify
5. Run `uv run build_index.py` to build the real index
6. Test with `ask.py` for the success criteria
7. Run `uv run check.py` for final validation
