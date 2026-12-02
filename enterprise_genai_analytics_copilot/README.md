# Enterprise GenAI Analytics Copilot

An educational portfolio prototype that combines business analytics with local Generative AI across synthetic banking transactions, support tickets, and workforce attendance.

**Project status:** local Windows prototype manually smoke-tested on December 2, 2026. The Streamlit dashboard, Ollama-powered SQL Copilot, and local ChromaDB/Qwen KPI RAG flow were exercised successfully. The automated test suite reported **9 passed**, and the deterministic SQL safety evaluation reported **All SQL safety checks passed**. This is a portfolio prototype, not a production system. See [the evaluation notes](docs/evaluation.md) for exactly what was checked and what remains unmeasured.

## Capabilities

- Reproducible generation of 100,000 synthetic records
- CSV-to-DuckDB ingestion and SQL KPI calculations
- Streamlit dashboard with data tables and charts
- Natural-language-to-SQL using a local Ollama chat model
- Read-only DuckDB query execution after a conservative SQL validation step
- KPI glossary RAG using Ollama local embeddings and persistent ChromaDB
- Basic deterministic SQL safety checks

> Learning/portfolio prototype only. All included/generated records are synthetic. The SQL guard is a basic learning safeguard, not a complete security boundary. Do not use real customer, employee, or financial data.

## Dataset

Generate these files locally (CSV files are intentionally excluded from Git history):
| File | Rows | Domain |
|---|---:|---|
| `data/transactions.csv` | 60,000 | Banking transactions |
| `data/support_tickets.csv` | 25,000 | Support operations |
| `data/workforce_attendance.csv` | 15,000 | Workforce |
| **Total** | **100,000** | |

## Tech stack

Python, Pandas, NumPy, DuckDB, SQL, Streamlit, Plotly, Ollama, Qwen 2.5, Nomic Embed Text, ChromaDB, RAG, pytest.

## Prerequisites

- Windows 10/11, macOS, or Linux
- Python 3.11 recommended
- Ollama installed and running locally
- Internet connection for the initial model downloads only

## Setup

Run commands from this project directory:

```powershell
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

# Create a local config file. No cloud API key is needed.
Copy-Item .env.example .env

# Generate the synthetic CSV data and build DuckDB.
python src/generate_data.py
python src/ingest.py
```

## Download local AI models

Keep the Ollama desktop app running. In PowerShell:

```powershell
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
ollama list
```

The chat model generates SQL and RAG answers. The embedding model converts KPI glossary text and questions into vectors for local semantic retrieval.

## Run the application

Start the app from the project directory with the virtual environment activated:

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, normally `http://localhost:8501`.

## Try these questions

**SQL Copilot**
- Show monthly transaction volume by channel.
- Which regions have the highest failed transaction value?
- What is the SLA breach rate by priority?
- Compare absence rates by department.

**KPI Knowledge Assistant (RAG)**
- How is SLA breach rate calculated?
- What does transaction success rate mean?
- How is workforce absence rate defined?
- Is the anomaly flag a confirmed fraud label?

## Run checks

```powershell
python -m src.evaluate
python -m pytest -q
```

## Configuration

Local settings are read from `.env`:
- `OLLAMA_BASE_URL=http://localhost:11434`
- `OLLAMA_CHAT_MODEL=qwen2.5:1.5b`
- `OLLAMA_EMBED_MODEL=nomic-embed-text`
- `CHROMA_PATH=.chroma`

No OpenAI API key is required for the local SQL Copilot or RAG workflow. The local ChromaDB folder and `.env` are ignored by Git.

## Security and limitations

- The SQL validation is intentionally simple and is not a complete SQL parser or security boundary.
- DuckDB is opened read-only for generated query execution, but production use still requires stronger query parsing, resource limits, access controls, auditing, and security review.
- Model-generated SQL can be incorrect. Review generated SQL and verify business logic before relying on its results.
- Synthetic KPI values are for demonstration only and must not be presented as real company results.
- Local model quality and response speed depend on available RAM, CPU, and GPU.

## Portfolio integrity

Describe only the features you have personally run, tested, and can explain in an interview. Do not claim production deployment, real company impact, or an evaluation score that has not been measured.
