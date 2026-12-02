"""Small RAG demo over the project KPI glossary. Requires an OpenAI API key."""
import os
from dotenv import load_dotenv
from openai import OpenAI
import chromadb

load_dotenv()
DOCS = [
    "Transaction success rate = successful transactions divided by all transactions multiplied by 100.",
    "Transaction value = sum of transaction amount. Amounts are synthetic INR values.",
    "SLA breach rate = resolved support tickets with resolution_hours greater than sla_hours divided by resolved tickets multiplied by 100.",
    "Average resolution time = average resolution_hours for resolved tickets.",
    "Absence rate = attendance rows with attendance_status Absent divided by all attendance rows multiplied by 100.",
    "Workforce average hours = average hours_worked across attendance records.",
    "Anomaly flag is a synthetic rule-based label for unusually high transaction amounts or high-value failed transactions; it is not a confirmed fraud label."
]

def answer(question):
    if not os.getenv("OPENAI_API_KEY"):
        return "Set OPENAI_API_KEY in .env first."
    client = OpenAI()
    db = chromadb.Client()
    col = db.get_or_create_collection("kpi_glossary")
    if col.count() == 0:
        emb = client.embeddings.create(
            model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
            input=DOCS
        )
        col.add(ids=[str(i) for i in range(len(DOCS))], documents=DOCS,
                embeddings=[x.embedding for x in emb.data])
    q = client.embeddings.create(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        input=[question]
    ).data[0].embedding
    ctx = col.query(query_embeddings=[q], n_results=3)["documents"][0]
    res = client.chat.completions.create(
        model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Answer using only supplied KPI glossary context. If context is insufficient, say so. Distinguish definitions from measured results."},
            {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"}
        ],
        temperature=.2
    )
    return res.choices[0].message.content
