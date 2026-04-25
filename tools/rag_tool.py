# tools/rag_tool.py
#
# Wraps ChromaDB retrieval as LangChain Tools.
# The ReAct agent calls these for semantic knowledge questions:
#   - care tips / troubleshooting
#   - "best plant for X" style queries
#   - pet safety, low-light, beginner recommendations
#   - anything that needs rich context rather than live inventory

import os
import json
from pathlib import Path
from langchain.tools import Tool
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

CHROMA_DIR = str(Path(__file__).resolve().parent.parent / "chroma_db")

_vectorstore: Chroma | None = None


def _get_vectorstore() -> Chroma:
    """Load ChromaDB once and reuse across requests (lazy singleton)."""
    global _vectorstore
    if _vectorstore is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY not set.")

        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key,
        )

        if not Path(CHROMA_DIR).exists():
            raise RuntimeError(
                f"ChromaDB not found at {CHROMA_DIR}. "
                "Run: python -m tools.rag_ingestion"
            )

        _vectorstore = Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings,
        )

    return _vectorstore


def rag_search(query: str, k: int = 5, pet_safe_only: bool = False) -> str:
    """
    Semantic search over plant knowledge base.
    Returns a JSON string with retrieved documents and relevance scores.
    """
    try:
        store = _get_vectorstore()

        where_filter = {"pet_safe": True} if pet_safe_only else None

        if where_filter:
            results = store.similarity_search_with_relevance_scores(
                query, k=k, filter=where_filter
            )
        else:
            results = store.similarity_search_with_relevance_scores(query, k=k)

        if not results:
            return json.dumps({
                "status": "no_results",
                "message": "No relevant documents found.",
                "results": []
            })

        formatted = []
        for doc, score in results:
            formatted.append({
                "doc_type": doc.metadata.get("doc_type", "unknown"),
                "content": doc.page_content,
                "relevance_score": round(score, 3),
                "metadata": {k: v for k, v in doc.metadata.items() if k != "doc_type"}
            })

        return json.dumps({
            "status": "success",
            "query": query,
            "results": formatted,
        }, indent=2)

    except RuntimeError as e:
        return json.dumps({"status": "unavailable", "message": str(e), "results": []})
    except Exception as e:
        return json.dumps({"status": "error", "message": f"RAG search failed: {str(e)}", "results": []})


def rag_search_pet_safe(query: str) -> str:
    """Semantic search restricted to pet-safe products only."""
    return rag_search(query, k=5, pet_safe_only=True)


RAG_SEARCH_TOOL = Tool(
    name="plant_knowledge_search",
    func=rag_search,
    description=(
        "Search the BotaniCart plant knowledge base for care guides, expert advice, "
        "FAQs, and detailed plant information. Use this tool for: care tips, "
        "troubleshooting (yellow leaves, wilting, pests), plant suitability questions "
        "('best plant for low-light apartment'), beginner recommendations, seasonal "
        "advice, and any question requiring semantic understanding of plant "
        "characteristics. Do NOT use this for live price or stock queries — use "
        "search_products for those."
    ),
)

RAG_PET_SAFE_TOOL = Tool(
    name="pet_safe_plant_search",
    func=rag_search_pet_safe,
    description=(
        "Search specifically for pet-safe plants. Use this tool ONLY when the user "
        "explicitly mentions cats, dogs, pets, or pet safety. Returns only non-toxic "
        "plant options."
    ),
)
