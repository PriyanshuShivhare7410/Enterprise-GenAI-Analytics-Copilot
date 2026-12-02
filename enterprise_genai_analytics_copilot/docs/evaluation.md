# Evaluation Notes

## Completed local verification

The following checks were run on the project owner's Windows laptop on December 2, 2026. These are smoke-test results, not a comprehensive benchmark.

| Check | Observed result | Evidence / scope |
|---|---|---|
| Streamlit dashboard startup | Passed | Dashboard opened locally on port 8503 |
| Ollama model availability | Passed | `qwen2.5:1.5b` and `nomic-embed-text:latest` appeared in `ollama list` |
| NL-to-SQL smoke test | Passed | "Show monthly transaction volume by channel" generated SQL, passed the SQL guard, and executed against DuckDB |
| RAG: SLA breach definition | Passed after glossary/prompt correction | Answer distinguishes breach (`resolution_hours > sla_hours`) from compliance (`resolution_hours <= sla_hours`) |
| RAG: workforce absence definition | Passed | Answer explains absent attendance rows divided by all attendance rows, multiplied by 100 |
| RAG answer formatting | Passed | Simple LaTeX fragments rendered as readable plain text in the dashboard |
| Pytest suite | 9 passed | Owner-reported terminal output: `9 passed in 5.95s` |
| Deterministic SQL safety evaluation | Passed | `python -m src.evaluate` printed `All SQL safety checks passed.` |

## Evaluation plan for further work

The completed checks above do not establish overall LLM accuracy, answer groundedness across a broad question set, production security, or performance at scale. A larger evaluation should use at least 30 questions across the three domains and manually verified expected results.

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

Do not report a benchmark accuracy score or business impact until a larger evaluation is run and recorded.
