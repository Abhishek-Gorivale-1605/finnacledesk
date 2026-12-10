# Audit Trail - Module 2

## Start, 2026-12-09T16:18:36Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, Module 1 history and the checklist.
**Decision:** Starting Module 2. Next: Requirements stage with questions.

## Start approved, 2026-12-09T16:22:11Z
**Student said:** "approved"
**Done:** Start stage complete.
**Decision:** Moving to Requirements stage.

## Requirements questions answered, 2026-12-09T16:31:52Z
**Student said:** "done"
**Done:** Questions answered: strip whitespace, clamp scores, return empty list if no results, deduplicate IDs at first mention, case-sensitive matching.
**Decision:** Writing requirements document.

## Requirements approved, 2026-12-09T16:37:32Z
**Student said:** "proceed"
**Done:** Requirements document written with 3 functional requirements and 4 guardrails.
**Decision:** Moving to Execution Plan stage.

## Execution Plan approved, 2026-12-09T16:50:49Z
**Student said:** "proceed"
**Done:** Execution plan written covering 3 functions in 2 files, with clear implementation order.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan approved, 2026-12-09T16:52:30Z
**Student said:** "proceed"
**Done:** Code generation plan written with 7 steps (3 implementation, 4 verification).
**Decision:** Starting code implementation.

## Code and Test Run approved, 2026-12-09T16:57:25Z
**Student said:** "approved"
**Done:** Implemented 3 functions, all tests pass (6 passed, 1 skipped), build_index.py outputs "Rules indexed: 12", ask.py tests confirm FIN-001 cited and FIN-099 not cited, check.py shows 8/8 passed.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-09T16:57:45Z
**Done:** Module 2 complete. Implemented RAG over the finance handbook with three functions: split_into_rules(), search(), and found_rule_ids(). All tests pass, the index builds with 12 rules, and the guardrail prevents hallucinated rule IDs from appearing as citations. Ready for commit after key check and student approval.
