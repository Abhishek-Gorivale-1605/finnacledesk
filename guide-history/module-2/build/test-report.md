# Test Report - Module 2

## Tests Run

### Unit Tests
**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed
```
======================== 6 passed, 1 skipped in 13.40s ========================
```

**Details:**
- `test_the_handbook_splits_into_its_12_rules` - PASS
- `test_each_rule_has_its_id_title_and_text` - PASS  
- `test_the_closest_rule_comes_first` - PASS
- `test_passages_are_best_first_with_all_their_fields` - PASS
- `test_only_rule_ids_the_search_found_are_kept` - PASS
- `test_a_made_up_rule_is_never_shown_as_a_source` - PASS
- `test_live_the_meal_question_finds_fin_001` - SKIPPED (requires RUN_LIVE=1)

### Index Building
**Command:** `uv run build_index.py`

**Result:** ✅ Success
```
  - Rules indexed: 12
```

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB.

### Integration Test 1: Real Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Success - FIN-001 cited correctly

**Reply excerpt:**
```
"Based on rule FIN-001, your meal limit (the whole bill) depends on your grade..."
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Verification:** Only FIN-001 appears in citations, matching what the reply mentions.

### Integration Test 2: Fake Rule ID
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ Success - No hallucinated citation

**Reply:**
```
"The provided handbook passages do not contain rule FIN-099. Please ask the Finance team for assistance with this."
```

**Citations:** None (no "citations" field in response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Verification:** FIN-099 does not appear as a citation. The guardrail works correctly.

### System Checks
**Command:** `uv run check.py`

**Result:** ✅ All checks passed
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- All .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Summary

All requirements met:
1. ✅ Handbook splits into 12 rules with correct boundaries
2. ✅ Search returns closest passages by semantic similarity, scores 0-1
3. ✅ Only real rule IDs shown as sources (FIN-099 filtered out)
4. ✅ All unit tests pass
5. ✅ Integration tests confirm end-to-end behavior
6. ✅ System checks verify full stack works

The RAG implementation is complete and verified.
