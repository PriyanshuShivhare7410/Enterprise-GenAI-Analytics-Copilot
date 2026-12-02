# Local Ollama Setup and Validation

This project uses two local models:
- Chat model: `qwen2.5:1.5b` for SQL generation and RAG responses.
- Embedding model: `nomic-embed-text` for semantic retrieval over the KPI glossary.

## 1. Start Ollama

Install Ollama for your operating system and make sure its local service is running. The default API endpoint is `http://localhost:11434`.

Check the CLI:
```powershell
ollama --version
```

## 2. Download the models

```powershell
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
ollama list
```

The first download can take time. Keep the computer connected to the internet until both complete.

## 3. Update the local project

If you cloned this repository earlier, stop the Streamlit process with Ctrl+C in its terminal, exit any interactive `ollama run` prompt with `/bye`, then pull the latest changes:

```powershell
git pull origin main
pip install -r requirements.txt
Copy-Item .env.example .env -Force
```

The example configuration uses local Ollama models and does not need an OpenAI API key. If you already have a local `.env` with other settings, back it up before replacing it.

## 4. Generate data if needed

Only rerun these if the CSV files or DuckDB database do not already exist:

```powershell
python src/generate_data.py
python src/ingest.py
```

## 5. Start Streamlit

```powershell
streamlit run app.py
```

Open the local URL printed in the terminal. Ollama must remain running while using the SQL Copilot or RAG assistant.

## 6. Suggested validation

SQL Copilot:
`Show monthly transaction volume by channel`

Check that generated SQL uses `transactions.transaction_date`, `channel`, and `amount`, then verify the query result.

RAG:
`How is SLA breach rate calculated?`

The first RAG request creates the local ChromaDB collection and embeds the KPI glossary. Later questions reuse the persisted collection. The code uses a collection name specific to the selected embedding model so embeddings from different models are not mixed.

## Troubleshooting

- `ollama is not recognized`: open a new PowerShell window after installation, or verify the Ollama installation path.
- Cannot connect to localhost:11434: open the Ollama desktop app and confirm the local service is running.
- Model not found: run the corresponding `ollama pull` command.
- Python package missing: activate `.venv` and rerun `pip install -r requirements.txt`.
- Query rejected: inspect the generated SQL. The current SQL guard is deliberately conservative and may reject some valid SQL patterns.
- Poor/incorrect SQL: rephrase the question, inspect the generated SQL, and verify that the column names and date filters match the schema and data.

## Important limitations

Local Ollama integration is a prototype. Generated SQL must be reviewed; the SQL guard is not a complete security boundary. Do not connect this demo to real or sensitive business data.
