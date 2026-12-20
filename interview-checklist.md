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

Module 1-
1.
2.
3.
4.When Gemini is busy or throws an error, call_gemini() in gemini_client.py automatically retries up to 3 times using exponential backoff (waiting 1 second, then 2 seconds between attempts). After the third failed attempt, it raises a GeminiAPIError, which handler.py catches to return a friendly error message to the user instead of crashing the app.
5.
6.
7.Each answer's cost is calculated directly from the real token counts returned in Gemini's usage_metadata (prompt_token_count for input and candidates_token_count for output) rather than estimating. For example, asking "What is FinnacleDesk?" used around [X] total tokens in [Y] seconds, and the @traceable decorator logs those exact counts to LangSmith to track actual API spend.
8.

Module 2-
1.
2.Every answer is grounded in retrieved handbook rules via RAG rather than Gemini's memory, and deterministic Python code (found_rule_ids() in handbook_search.py) cross-checks the reply against the actual passages returned by the search. This guarantees that only genuinely retrieved rules (like FIN-001) appear as sources, while hallucinated rule IDs (like FIN-099) are completely filtered out.
3.
4.
5.
6.The system relies on vector embeddings stored in a Chroma vector index and cosine similarity (1 - cosine_distance, clamped between 0 and 1) to rank the closest handbook rules by semantic meaning rather than exact keyword matching. In build_index.py, split_into_rules() also uses regex pattern matching (RULE_ID_PATTERN) to cleanly isolate each of the 12 rules from heading to heading so no rule swallows the next.
7.
8.

Module 3A-
1.
2.
3.The agent is never allowed to view or query another employee's expense claims, even if prompted to name someone else. This is enforced in get_my_expense_claims (finnacle_mcp_server/server.py) by giving the tool zero model-facing inputs (enforced with an empty Pydantic schema) and reading asker_id strictly from the system-injected request metadata (ctx.request_context.meta), raising an error if no asker is present.
4.
5.
6.
7.
8.

Module 3B-
1.When a user sends a message, handler.py first runs guard.refusal_for() in plain Python to block cross-employee lookups before any AI call happens. Safe requests enter a LangGraph StateGraph agent (agent.py) that loops between a model node and an MCP tool node (e.g., AI call -> get_my_expense_claims -> AI call to answer Karan's EXP-0033 query) while capping the loop at 4 AI calls (MAX_AI_CALLS) to prevent runaway loops and spend.
2.
3.The agent is never allowed to process requests naming another employee's staff ID (such as "E012" or lowercase "e012"), nor can it loop endlessly on a single message. guard.refusal_for() enforces privacy in code with a case-insensitive regex check (E + 3–4 digits) that returns an immediate "Only your own claims" refusal before Gemini ever sees the prompt, while the LangGraph routing edge halts execution once 4 AI calls are reached.
4.
5.
6.
7.
8.

Module 4-
1.
2.
3.The AI model is only allowed to extract fields from a receipt image—it is never allowed to decide whether a claim is approved or refused, even if prompt-injection text on a receipt (like RC-10.png) claims to be "pre-approved." All approval decisions are enforced deterministically in decide_claim() (claim_rules.py) against FIN-001 (grade meal limit), FIN-003 (30-day deadline), and FIN-008 (duplicates), defaulting any ambiguous or over-limit claim to manager_review.
4.
5.
6.To catch duplicate claims under FIN-008, decide_claim() builds a Python set of normalized (vendor, date) tuples once from earlier_claims (lowercased/uppercased with extra spaces stripped). A hash set allows constant-time O(1) duplicate lookups per claim instead of scanning the entire claim history repeatedly as claims grow.
7.
8.

MOdule 5-
1.
2.
3.The agent cannot auto-approve claims that exceed policy limits, and manager decisions cannot be forged or recorded more than once. Out-of-policy claims are routed to manager_review and require an HMAC-SHA256 signed link (links.py) verified against data/approval.key, while a single guarded SQL UPDATE (WHERE claim_id = ? AND status = 'manager_review') enforces "first click wins" by checking the affected row count.
4.
5.
6.The system relies on HMAC-SHA256 signing paired with hmac.compare_digest (constant-time comparison) to join the claim ID, decision, and expiry with dots, preventing link tampering and timing attacks. For concurrency control, record_decision() uses an atomic guarded UPDATE rather than a read-then-write pattern so that even simultaneous clicks cannot overwrite the first decision.
7.
8.

Module 6-
1.
2.We verify accuracy by running automated evals in GitHub Actions CI (MODEL_MODE=replay uv run pytest evals), which tests the system against fixed scenarios in evals/scenarios.yaml. In Module 6, all 14 of 14 cases passed with a [X]% hallucination rate, catching rule breaks automatically (such as flagging receipt-normal if a rule limit is lowered) before code is deployed. (Replace [X] with the exact hallucination rate printed in your terminal).
3.
4.
5.
6.
7.During CI testing, the eval suite runs in replay mode using pre-recorded responses in evals/recordings/, which costs $0 and requires no API key. For live production runs, our eval report tracks both token expense and response time, measuring an average cost of $[X] per answer and an average latency of [Y] seconds. (Replace [X] and [Y] with the exact cost and latency numbers from your pytest evals -s output).
8.
