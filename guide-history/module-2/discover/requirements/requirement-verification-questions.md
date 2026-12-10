# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting rule text, should we include any whitespace at the start or end of the text section?

**A.** Strip all leading and trailing whitespace (cleanest)  
**B.** Keep original whitespace exactly as it appears  
**C.** Strip leading whitespace only  
**D.** Other (please describe)

**Recommended:** A - Strip all leading and trailing whitespace  
**Reason:** Cleaner for embedding and display, and the tests expect "2,500" to be in the text without worrying about extra newlines.

[Answer]: A

---

## Question 2: Score clamping
If Chroma returns a cosine distance outside [0, 1] (possible with floating-point rounding), how should we handle the score calculation (score = 1 - distance)?

**A.** Clamp the final score to [0, 1] using max(0, min(1, score))  
**B.** Trust Chroma's distance is always valid, no clamping  
**C.** Raise an error if distance is outside [0, 1]  
**D.** Other (please describe)

**Recommended:** A - Clamp the final score to [0, 1]  
**Reason:** Safe against floating-point edge cases, and the requirement says "kept between 0 and 1".

[Answer]: 1 minus the cosine distance, kept between 0 and 1.

---

## Question 3: Empty search results
If Chroma returns fewer than TOP_K results (or zero results), should `search()` return an empty list or raise an error?

**A.** Return whatever Chroma gives (possibly empty list or fewer than TOP_K)  
**B.** Raise an error if no results found  
**C.** Always pad to TOP_K results with dummy entries  
**D.** Other (please describe)

**Recommended:** A - Return whatever Chroma gives  
**Reason:** The test checks `len(passages) <= handbook_search.TOP_K`, so returning fewer is acceptable.

[Answer]: Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

---

## Question 4: Rule ID extraction order
When finding rule IDs in the reply, if the same ID appears multiple times, should it appear once in the result (at first mention) or multiple times?

**A.** Each ID appears once, at its first mention in the reply  
**B.** Each ID appears every time it's mentioned  
**C.** Each ID appears once, at its last mention  
**D.** Other (please describe)

**Recommended:** A - Each ID appears once, at first mention  
**Reason:** The requirement says "in the order the reply first names them", which implies deduplication at first occurrence.

[Answer]: A, Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 5: Case sensitivity for rule IDs
When searching for rule IDs in the reply, should we match case-insensitively (e.g., "fin-001" matches "FIN-001")?

**A.** Case-insensitive matching (fin-001 and FIN-001 both match)  
**B.** Case-sensitive matching (only exact case FIN-001 matches)  
**C.** Other (please describe)

**Recommended:** B - Case-sensitive matching  
**Reason:** The pattern is `\b[A-Z]+-\d{3}\b` (capitals only), and all handbook rules use uppercase. Gemini typically preserves the case it sees in the context.

[Answer]: B

---

## Assumptions

1. **The handbook format is stable:** Rules always start with `### **RULE-ID Title**` and the RULE_ID_PATTERN will match them.

2. **Chroma distance is cosine:** The collection metadata specifies `"hnsw:space": "cosine"`, so the distance returned is cosine distance in [0, 2], and we convert to similarity as `1 - distance`.

3. **No empty rule text:** Every rule in the handbook has at least some text between its heading and the next heading (or end of document).

4. **Rule IDs are unique:** No two rules share the same ID in the handbook.

5. **The test's fake embedder behavior is representative:** The tests use a fake embedder that returns specific vectors, and real embeddings from Gemini will behave similarly (cosine distance metric).

6. **TOP_K is sufficient:** Returning 5 passages (TOP_K=5) is enough context for Gemini to answer most finance questions.
