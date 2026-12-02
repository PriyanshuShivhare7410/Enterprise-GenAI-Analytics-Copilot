"""Local RAG assistant using Ollama embeddings, ChromaDB, and a local chat model."""
import os
import re

import chromadb
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:1.5b")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
CHROMA_PATH = os.getenv("CHROMA_PATH", ".chroma")

DOCS = [
    "Transaction success rate = successful transactions divided by all transactions multiplied by 100.",
    "Transaction value = sum of transaction amount. Amounts are synthetic INR values.",
    "SLA breach rate = resolved support tickets with resolution_hours greater than sla_hours divided by resolved tickets multiplied by 100. A breach means the resolution time exceeded the allowed SLA time.",
    "SLA compliance rate = resolved support tickets with resolution_hours less than or equal to sla_hours divided by resolved tickets multiplied by 100. Compliance means the ticket was resolved within the allowed SLA time.",
    "Average resolution time = average resolution_hours for resolved tickets.",
    "Absence rate = attendance rows with attendance_status Absent divided by all attendance rows multiplied by 100.",
    "Workforce average hours = average hours_worked across attendance records.",
    "Anomaly flag is a synthetic rule-based label for unusually high transaction amounts or high-value failed transactions; it is not a confirmed fraud label.",
]

def format_rag_answer(text: str) -> str:
    """Convert common simple LaTeX fragments from small local models to readable text."""
    if not text:
        return text

    cleaned = re.sub(r"\[/?latex\]", "", text, flags=re.IGNORECASE)
    cleaned = cleaned.replace(r"\[", "").replace(r"\]", "")
    cleaned = cleaned.replace(r"\(", "").replace(r"\)", "")
    cleaned = cleaned.replace("$$", "").replace("$", "")

    # Remove a bracketed label around a formula before unwrapping its text.
    cleaned = re.sub(r"\[\s*(?=\\text\{)", "", cleaned)
    cleaned = re.sub(r"\]\s*(=)", r"\1", cleaned)

    # Convert simple text wrappers before fractions so fraction groups stay readable.
    cleaned = re.sub(r"\\text\{([^{}]*)\}", r"\1", cleaned)
    cleaned = re.sub(r"\\mathrm\{([^{}]*)\}", r"\1", cleaned)

    # Convert simple, non-nested fractions emitted by the local model.
    cleaned = re.sub(
        r"\\frac\{([^{}]*)\}\{([^{}]*)\}",
        r"(\1) / (\2)",
        cleaned,
    )
    replacements = {
        r"\\times": "×",
        r"\\cdot": "×",
        r"\\leq": "<=",
        r"\\geq": ">=",
        r"\\lt": "<",
        r"\\gt": ">",
        r"\\%": "%",
        r"\\_": "_",
        r"\\{": "{",
        r"\\}": "}",
    }
    for source, target in replacements.items():
        cleaned = re.sub(source, target, cleaned)

    cleaned = re.sub(r"\\\\", "\n", cleaned)
    cleaned = re.sub(r"(?m)^\s*[-•]\s*", "", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()

def _post_ollama(endpoint: str, payload: dict) -> dict:
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}{endpoint}", json=payload, timeout=180
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama at localhost:11434. Open the Ollama desktop app and retry."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("Ollama timed out. Retry after the model has loaded.") from exc
    except requests.exceptions.HTTPError as exc:
        detail = exc.response.text[:500] if exc.response is not None else str(exc)
        raise RuntimeError(f"Ollama returned an error: {detail}") from exc

def _embed(texts):
    result = _post_ollama(
        "/api/embed",
        {"model": OLLAMA_EMBED_MODEL, "input": texts},
    )
    embeddings = result.get("embeddings")
    if not embeddings:
        raise RuntimeError(
            f"Ollama returned no embeddings. Confirm that '{OLLAMA_EMBED_MODEL}' is installed."
        )
    return embeddings

def answer(question: str) -> str:
    """Retrieve relevant KPI definitions and answer using only the retrieved context."""
    if not question or not question.strip():
        raise ValueError("Please enter a KPI question.")

    db = chromadb.PersistentClient(path=CHROMA_PATH)
    collection_name = "kpi_glossary_nomic_embed_text_v2"
    collection = db.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    if collection.count() == 0:
        doc_embeddings = _embed(DOCS)
        collection.add(
            ids=[f"kpi-{i}" for i in range(len(DOCS))],
            documents=DOCS,
            embeddings=doc_embeddings,
            metadatas=[{"source": "project_kpi_glossary"} for _ in DOCS],
        )

    query_embedding = _embed([question])[0]
    matches = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(3, collection.count()),
        include=["documents", "distances", "metadatas"],
    )
    retrieved_docs = matches.get("documents", [[]])[0]
    if not retrieved_docs:
        return "No relevant KPI definition was found in the local knowledge base."

    context = "\n".join(
        f"[{i + 1}] {doc}" for i, doc in enumerate(retrieved_docs)
    )
    response = _post_ollama(
        "/api/chat",
        {
            "model": OLLAMA_CHAT_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a precise KPI documentation assistant. Answer only from the supplied "
                        "retrieved context. Preserve the exact distinction between metrics. "
                        "For SLA breach rate, a breach occurs when resolution_hours > sla_hours; "
                        "its formula is breached resolved tickets divided by all resolved tickets, "
                        "multiplied by 100. Do NOT describe SLA breach rate as tickets resolved "
                        "within the SLA. That is SLA compliance rate, where resolution_hours <= "
                        "sla_hours. Do not mix these two definitions. Do not invent measured values. "
                        "If context is insufficient, say so. Include source numbers such as [1]. "
                        "Use plain text formulas, not LaTeX or escaped markup."
                    ),
                },
                {
                    "role": "user",
                    "content": f"KPI glossary context:\n{context}\n\nQuestion: {question}",
                },
            ],
            "stream": False,
            "options": {"temperature": 0},
        },
    )
    response_text = response.get("message", {}).get("content", "").strip()
    if not response_text:
        raise RuntimeError("Ollama returned an empty RAG answer.")
    return format_rag_answer(response_text)
