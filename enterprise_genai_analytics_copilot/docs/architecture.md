# Architecture

```text
User question
   |
   v
Streamlit UI
   |
   v
Intent router
   |------------------------------|
   v                              v
SQL copilot                       KPI knowledge assistant
LLM SQL generation                KPI glossary documents
   |                              |
SQL safety validation             chunk/embedding retrieval
   |                              |
Read-only DuckDB                  ChromaDB vector search
   |                              |
Structured result                 Retrieved context + LLM
   |                              |
   |-------------|----------------|
                 v
          Answer / table / chart
```

## Data flow
1. Synthetic CSV files are profiled and loaded into DuckDB.
2. KPI calculations use SQL and can be independently checked with Python.
3. NL-to-SQL proposes a query; the safety layer checks statement type and approved tables.
4. The database connection is opened read-only for query execution.
5. RAG retrieves KPI definitions from the project glossary and asks the LLM to answer using that context.

## Important security boundary
The SQL guard is intentionally conservative but is not a complete SQL parser or production security boundary. Use database read-only permissions, query timeouts, allowlisted schemas, logging, and security review for real deployments.
