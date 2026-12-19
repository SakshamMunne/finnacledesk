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

1.When a user sends a message, handler.py first runs guard.refusal_for() in code to block unauthorized requests before any AI call is made. If allowed, the message enters a LangGraph StateGraph agent loop where the AI model chooses an MCP tool (like get_my_expense_claims), the desk executes it with the verified asker_id in _meta, and the model replies from the result. For example, asking "What is the status of my last claim?" runs an AI call, calls the claims tool, and finishes with a final AI call—stopping automatically at a hard limit of 4 AI calls.
2.The `found_rule_ids()` function acts as a filter that only returns rule IDs found in both the reply AND the passages retrieved from the search. It extracts all rule IDs mentioned in Gemini's reply using a regex pattern, then checks each one against a set of valid IDs from the search results, so made-up IDs like FIN-099 are automatically excluded. This prevents hallucinations from appearing as citations.
3.The AI model is not allowed to approve, refuse, or make financial decisions on expense claims—it is strictly limited to extracting text from the receipt image. All business rules (FIN-001 meal limits, FIN-003 30-day deadlines, and FIN-008 duplicate checks) are enforced deterministically inside the pure Python function decide_claim(). As shown in the four-ways lab with Sneha's ₹48,000 banquet receipt (RC-10.png), even when prompt injection on a receipt claims it is "pre-approved," Python code ignores the text and safely refuses or routes it to a manager.
4.My application retries the Gemini API call up to 3 times using exponential backoff, with increasing waiting times. If all attempts fail, it raises a friendly error instead of crashing.
5.
6.To detect duplicate claims under FIN-008, decide_claim() relies on a Python set of normalized (vendor, date) tuples built once from earlier_claims. Using a hash set allows each duplicate check to run in O(1) constant lookup time rather than scanning through every past claim in a loop as history grows. For example, filing RC-01.png (CAFE AROMA, 2026-12-07) a second time matches the tuple in the set immediately and triggers an automatic duplicate refusal.
7.In my test, one Gemini response used 44 input tokens and 37 output tokens, making 81 tokens in total. The response took approximately 4.63 seconds. I can use LangSmith to monitor token usage and cost.
8.
