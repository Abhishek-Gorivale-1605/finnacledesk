# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.The chat page sends messages to the FastAPI server, which calls handle() in handler.py. Handler calls call_gemini() to get AI responses and formats them with token counts for the UI. This separation keeps the UI, business logic, and AI calls independent.
2.The system searches the handbook for relevant passages and quotes rule IDs (like FIN-001) in the answer. It checks that quoted rule IDs actually exist in the search results to prevent made-up citations. The best matching passage and its similarity score show how confident the answer is.
3.The get_my_expense_claims tool in finnacle_mcp_server/server.py accepts zero input parameters, so the AI model cannot specify whose claims to fetch. The guard.py function uses regex to detect employee IDs in the message text and refuses requests before any AI call if a different employee's ID is mentioned. The agent in agent.py stops after 4 AI calls maximum through a routing edge that checks ai_calls < MAX_AI_CALLS, preventing runaway costs from a confused model. Module 4 adds decide_claim() in claim_rules.py which uses pure Python code (no AI) to check three financial rules, so a receipt with text like "pre-approved" or "pay now" cannot manipulate the approval decision.
4.The system automatically retries 3 times with increasing waits (1s, 2s, 4s). If all attempts fail, users see a friendly message instead of an error. This is handled by tenacity's retry decorator in gemini_client.py.
5.Only the user's message text, system instruction, and relevant handbook passages go to Gemini. The API key stays in .env and is never logged or committed to git. In Module 3a, employee identity is read from request metadata by the tool itself, ensuring the model never sees or controls whose data is accessed.
6.Exponential backoff for retries - waits double (1s, 2s, 4s) to give busy services recovery time. Module 2: Vector similarity search finds relevant handbook passages by meaning, not exact words. Module 3b: The agent is a LangGraph StateGraph where nodes change state and edges route between them, ensuring the execution path is fixed and testable with no infinite loops possible. Module 4: The duplicate check builds a set of (vendor, date) tuples once from earlier claims with normalized vendor names (uppercase, collapsed spaces), so each duplicate lookup is O(1) constant time no matter how many claims exist.
7.A simple query costs around 600-800 tokens and takes 2-3 seconds. Module 3b adds the agent loop which typically makes 2 AI calls per message: first to decide which tool to use, then to answer after getting the tool's result. For example, "What is my meal limit?" used 1,882 total tokens across 2 AI calls and took 9.18 seconds including the handbook search. Module 4's decide_claim() costs zero because it uses pure Python with no AI calls, making financial decisions fast and predictable.
8.Module 1: chat endpoint and Gemini integration (given: retries, main.py structure). Module 2: handbook search with ChromaDB. Module 3a: Built get_my_expense_claims MCP tool that returns only the authenticated employee's claims. Module 3b: Built guard.py that refuses foreign employee IDs using regex, and agent.py with LangGraph that loops between model and tools with a 4-call limit, tested showing 12 passed tests. Module 4: Built decide_claim() in claim_rules.py with three financial rules (meal limit by grade, 30-day deadline, duplicate detection), all 11 tests passed in 0.08s, and RC-14 was approved automatically as AUTO-001.
