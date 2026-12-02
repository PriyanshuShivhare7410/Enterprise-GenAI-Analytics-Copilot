"""Simple tool-routing agent: SQL for facts, RAG for definitions.
This is a transparent two-tool workflow, not an autonomous production agent.
"""
from src.nl2sql import ask_sql
from src.rag import answer as rag_answer

def route_question(question: str, mode: str = "auto"):
    q = question.lower()
    if mode == "sql" or (mode == "auto" and any(k in q for k in [
        "how many", "total", "average", "trend", "monthly", "by region",
        "highest", "lowest", "count", "sum", "compare", "show"
    ])):
        return {"route": "sql", "result": ask_sql(question)}
    if mode == "rag" or mode == "auto":
        return {"route": "rag", "result": rag_answer(question)}
    raise ValueError("mode must be auto, sql, or rag")
