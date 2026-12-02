# Enterprise GenAI Analytics Copilot

AI-powered analytics copilot prototype combining structured analytics, natural-language SQL, and retrieval-augmented generation (RAG) over synthetic banking, support-ticket, and workforce datasets.

## Project status

Prototype / learning project. Validate the local setup and run the tests before treating it as production-ready. The SQL guard is a basic safeguard, not a complete security boundary.

## Tech stack

Python, SQL, DuckDB, Streamlit, Plotly, RAG, embeddings, and LLM integration.

## Repository contents

The application source, synthetic CSV datasets, documentation, evaluation notes, interview questions, and a basic SQL-guard test are organized under `enterprise_genai_analytics_copilot/`.

## Quick start

```bash
cd enterprise_genai_analytics_copilot
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure the model settings and credentials required by the selected provider. Never commit `.env` or API keys.

Run the app:

```bash
streamlit run app.py
```

## Data

The included CSV files are synthetic sample data and do not contain real customer, employee, or transaction records.

## Validation

Run the available test:

```bash
pytest -q
```

See `enterprise_genai_analytics_copilot/docs/` for architecture, evaluation, KPI glossary, roadmap, and interview notes.
