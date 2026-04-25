# tools/eval_logger.py
#
# Logs every agent interaction to eval_logs/interactions.jsonl.
# JSONL format enables future RAGAS / DeepEval evaluation over logged data.
#
# Usage (in plant_agent.py):
#   from tools.eval_logger import log_interaction, InteractionTimer

import json
import time
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

LOG_DIR  = Path(__file__).resolve().parent.parent / "eval_logs"
LOG_FILE = LOG_DIR / "interactions.jsonl"

_stats = {
    "total_queries": 0,
    "rag_tool_calls": 0,
    "firestore_tool_calls": 0,
    "avg_latency_ms": 0.0,
    "errors": 0,
}


def log_interaction(
    query: str,
    response: str,
    tools_used: list[str],
    latency_ms: float,
    session_id: Optional[str] = None,
    retrieved_doc_ids: Optional[list[str]] = None,
    error: Optional[str] = None,
) -> None:
    """
    Append one interaction record to eval_logs/interactions.jsonl.
    Never raises — silently skips on write errors so it never breaks the agent.
    """
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "session_id": session_id or "anonymous",
            "query": query,
            "response": response[:500],
            "tools_used": tools_used,
            "latency_ms": round(latency_ms, 2),
            "retrieved_doc_ids": retrieved_doc_ids or [],
            "error": error,
        }

        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except Exception:
        pass

    # Update in-memory stats (outside try so stats update even if write fails)
    _stats["total_queries"] += 1
    if error:
        _stats["errors"] += 1
    for tool in tools_used:
        tl = tool.lower()
        if "rag" in tl or "knowledge" in tl or "pet_safe" in tl:
            _stats["rag_tool_calls"] += 1
        elif "firestore" in tl or "product" in tl or "categor" in tl:
            _stats["firestore_tool_calls"] += 1

    n = _stats["total_queries"]
    _stats["avg_latency_ms"] = (
        (_stats["avg_latency_ms"] * (n - 1) + latency_ms) / n
    )


def get_stats() -> dict:
    """Return current in-memory stats. Used by /health endpoint."""
    return {**_stats, "log_file": str(LOG_FILE)}


def get_recent_interactions(n: int = 10) -> list[dict]:
    """Read last N interactions from the log file."""
    if not LOG_FILE.exists():
        return []
    try:
        lines = LOG_FILE.read_text(encoding="utf-8").strip().split("\n")
        recent = lines[-n:]
        return [json.loads(line) for line in recent if line.strip()]
    except Exception:
        return []


class InteractionTimer:
    """Context manager that times a block and exposes elapsed_ms."""
    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.elapsed_ms = (time.perf_counter() - self._start) * 1000
