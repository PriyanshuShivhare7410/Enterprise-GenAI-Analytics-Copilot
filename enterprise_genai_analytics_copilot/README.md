# Enterprise GenAI Analytics Copilot

An educational portfolio project combining traditional data analytics with Generative AI. It is designed to generate **100,000 synthetic records** across banking transactions, support tickets, and workforce attendance.

## Capabilities
- Reproducible synthetic data generation and CSV-to-DuckDB ingestion
- SQL-based business KPI calculations
- Streamlit analytics dashboard
- Natural-language-to-SQL prototype using an LLM
- Conservative SQL validation and read-only DuckDB execution
- RAG knowledge assistant over a KPI glossary using embeddings and ChromaDB
- Basic intent routing between SQL and RAG tools
- SQL safety checks and an evaluation starter

> Learning/portfolio prototype only. The datasets are synthetic. The SQL guard is not a complete security boundary. Do not use real customer, employee, or financial data.

## Dataset
Run the generator locally to create:
| File | Rows | Domain |
|---|---:|---|
| `data/transactions.csv` | 60,000 | Banking transactions |
| `data/support_tickets.csv` | 25,000 | Support operations |
| `data/workforce_attendance.csv` | 15,000 | Workforce |
| **Total** | **100,000** | |

The generated CSV files are not committed to this repository; this avoids storing large generated data files in Git history. Recreate them with the generator below.

## Tech stack
Python, Pandas, NumPy, DuckDB, SQL, OpenAI API, ChromaDB, embeddings, RAG, Streamlit, Plotly, pytest.

## Setup (Python 3.11 recommended)
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

## Generate data and prepare DuckDB
Run from this project directory:
```bash
python src/generate_data.py
python src/ingest.py
```

## Run dashboard
```bash
streamlit run app.py
```

## Enable GenAI features
1. Copy `.env.example` to `.env`.
2. Add your own API key to `.env`.
3. Keep `.env` out of Git; it is ignored by `.gitignore`.
4. Start the dashboard again.

API use may incur charges. Never paste API keys into source files, commits, issues, or chat messages.

## Run safety checks
```bash
python -m src.evaluate
pytest -q
```

## Suggested questions
- Show monthly transaction count and transaction value by channel.
- Which regions have the highest failed transaction value?
- What is the SLA breach rate by priority?
- Which support categories have the longest resolution time?
- Compare absence rates by department.
- Explain how the SLA breach rate is calculated.
- What is the difference between a KPI definition and a measured KPI value?

## Project structure
```text
.
├── app.py
├── data/
├── docs/
├── src/
│   ├── agent.py
│   ├── analytics.py
│   ├── evaluate.py
│   ├── generate_data.py
│   ├── ingest.py
│   ├── nl2sql.py
│   ├── rag.py
│   └── sql_guard.py
├── tests/
├── .env.example
└── requirements.txt
```

## Limitations and next steps
- Expand evaluation to 30–50 manually verified questions.
- Add SQL parser-based validation, query timeouts, audit logs and role-based access.
- Add persistent ChromaDB storage and source citations for retrieved passages.
- Add an agent framework only after the two-tool workflow is understood.
- Add Docker, CI and deployment after local tests pass.

## Portfolio integrity
Describe only the features you have personally run, tested, and can explain in an interview. This repository contains starter implementations and an extension roadmap; it does not claim production deployment or measured business impact.
