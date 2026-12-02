# Evaluation Plan

Build a test set of at least 30 questions across the three domains.

| Metric | Meaning | How to measure |
|---|---|---|
| SQL execution success | Generated SQL executes | Executed / attempted queries |
| Result correctness | Result matches manually verified answer | Exact or tolerance-based comparison |
| Safety rejection | Unsafe SQL is blocked | Blocked unsafe test cases / unsafe cases |
| RAG retrieval relevance | Retrieved passages support the question | Human relevance labels at k |
| Groundedness | Answer stays within retrieved evidence | Human rubric |
| Citation correctness | Source passage supports the answer | Human verification |
| Latency | End-to-end response time | Median and p95 |
| Data quality | Dataset checks pass | Passed checks / total checks |

Do not report accuracy or business impact until you run and record the evaluation.
