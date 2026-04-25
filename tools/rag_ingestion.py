# tools/rag_ingestion.py
#
# Build the ChromaDB vector store from all knowledge sources.
# Run once locally; re-run whenever products or guides are updated.
#
# Usage:
#   python -m tools.rag_ingestion
#   python -m tools.rag_ingestion --rebuild

import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from langchain.text_splitter import MarkdownHeaderTextSplitter

ROOT         = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "dataset.json"
GUIDES_DIR   = ROOT / "knowledge" / "care_guides"
CHROMA_DIR   = str(ROOT / "chroma_db")

# Extended prose per product slug — supplements thin Firestore descriptions
EXTENDED_KNOWLEDGE = {
    "monstera-deliciosa": (
        "Ideal dramatic statement plant for living rooms or offices. "
        "Thrives in bright indirect light; avoid direct sun which scorches leaves. "
        "Water every 1-2 weeks, allow top 2 inches of soil to dry between waterings. "
        "Intermediate difficulty. Toxic to cats and dogs. "
        "Loves humidity — mist weekly or use a pebble tray. "
        "Split leaves (fenestrations) develop as the plant matures. "
        "Pair with a terracotta pot for breathing roots."
    ),
    "snake-plant": (
        "Nearly indestructible — perfect for beginners or forgetful owners. "
        "Tolerates low light to bright indirect light. "
        "Water sparingly every 2-6 weeks depending on light conditions. "
        "Air purifying: removes formaldehyde and benzene. "
        "Mildly toxic to pets. Thrives in Chennai's climate year-round."
    ),
    "pothos": (
        "One of the easiest houseplants, ideal for beginners. "
        "Trailing/hanging growth — great for shelves and hanging pots. "
        "Tolerates low light but grows faster in bright indirect light. "
        "Water when top inch of soil feels dry. Toxic to cats and dogs. "
        "Propagates easily in water — cut just below a node."
    ),
    "zz-plant": (
        "Extremely drought tolerant — stores water in rhizomes. "
        "Perfect for forgetful waterers; water every 2-3 weeks. "
        "Tolerates very low light. Mildly toxic to pets. "
        "Slow grower but very long-lived. Great for offices and dark corners."
    ),
    "peace-lily": (
        "One of the best air purifying plants available. "
        "Tolerates low to medium indirect light. "
        "Droops dramatically when thirsty — a built-in watering reminder. "
        "Keep soil moist but not soggy. Toxic to pets and humans. "
        "Produces elegant white spathes in spring."
    ),
    "jade-plant": (
        "Symbol of prosperity and good luck. Excellent gift plant. "
        "Very forgiving — stores water in thick, fleshy leaves. "
        "Water every 2-3 weeks in summer, less in winter. "
        "Needs bright indirect to some direct sunlight. Non-toxic to pets. "
        "Long-lived — can become a bonsai-like tree over decades."
    ),
    "spider-plant": (
        "Safe for cats and dogs — one of the few popular pet-safe houseplants. "
        "Air purifying. Very forgiving of neglect and inconsistent watering. "
        "Produces 'spiderettes' (baby plants) on long arching runners. "
        "Tolerates low to bright indirect light. Water moderately."
    ),
}


def _get_extended_knowledge(link: str) -> str:
    slug = link.strip("/").split("/")[-1].lower() if link else ""
    return EXTENDED_KNOWLEDGE.get(slug, "")


def build_product_documents(dataset_path: Path) -> list[Document]:
    """Convert dataset.json products into rich embeddable Documents."""
    if not dataset_path.exists():
        print(f"  [WARN] dataset.json not found at {dataset_path}. Skipping products.")
        return []

    with open(dataset_path, encoding="utf-8") as f:
        data = json.load(f)

    docs = []
    for category_key, items in data.items():
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict) or "title" not in item:
                continue

            details  = item.get("details", {})
            extended = _get_extended_knowledge(item.get("link", ""))

            parts = [
                f"Product: {item.get('title', '')}",
                f"Category: {item.get('category', '')} | Type: {item.get('type', item.get('Type', ''))}",
                f"Price: ₹{item.get('price', '')}",
                f"Description: {item.get('description', '')}",
            ]
            for field, label in [
                ("sunlight", "Sunlight"), ("watering", "Watering"),
                ("maintenance", "Maintenance"), ("toxicity", "Toxicity"),
                ("specialFeatures", "Special features"), ("scientificName", "Scientific name"),
            ]:
                if details.get(field):
                    parts.append(f"{label}: {details[field]}")
            if extended:
                parts.append(f"Expert notes: {extended}")

            toxicity = details.get("toxicity", "").lower()
            metadata = {
                "doc_type": "product",
                "title": item.get("title", ""),
                "category": item.get("category", ""),
                "price": float(item.get("price", 0)),
                "link": item.get("link", ""),
                "type": item.get("type", item.get("Type", "")),
                "pet_safe": "non-toxic" in toxicity or "safe" in toxicity,
            }
            docs.append(Document(page_content="\n".join(parts), metadata=metadata))

    print(f"  Built {len(docs)} product documents")
    return docs


def build_care_guide_documents(guides_dir: Path) -> list[Document]:
    """Split markdown care guides into header-chunked Documents."""
    if not guides_dir.exists():
        print(f"  [WARN] care_guides dir not found at {guides_dir}. Skipping.")
        return []

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("##", "section"), ("###", "subsection")]
    )

    docs = []
    for filepath in guides_dir.glob("*.md"):
        with open(filepath, encoding="utf-8") as f:
            content = f.read()
        chunks = splitter.split_text(content)
        for chunk in chunks:
            chunk.metadata["doc_type"] = "care_guide"
            chunk.metadata["source"] = filepath.name
        docs.extend(chunks)

    print(f"  Built {len(docs)} care guide chunks from {guides_dir}")
    return docs


def build_faq_documents() -> list[Document]:
    """Import FAQs from knowledge/faqs.py and convert to Documents."""
    try:
        sys.path.insert(0, str(ROOT))
        from knowledge.faqs import FAQS
    except ImportError:
        print("  [WARN] knowledge/faqs.py not found. Skipping FAQs.")
        return []

    docs = [
        Document(
            page_content=f"Q: {faq['question']}\nA: {faq['answer']}",
            metadata={"doc_type": "faq", "tags": ",".join(faq.get("tags", []))},
        )
        for faq in FAQS
    ]
    print(f"  Built {len(docs)} FAQ documents")
    return docs


def build_vectorstore(force_rebuild: bool = False) -> Chroma:
    """Build and persist the ChromaDB vector store."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set — cannot create embeddings.")

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=api_key,
    )

    if os.path.exists(CHROMA_DIR) and not force_rebuild:
        print(f"Loading existing ChromaDB from {CHROMA_DIR}")
        return Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

    print("Building ChromaDB vector store from scratch...")

    all_docs: list[Document] = []
    all_docs.extend(build_product_documents(DATASET_PATH))
    all_docs.extend(build_care_guide_documents(GUIDES_DIR))
    all_docs.extend(build_faq_documents())

    if not all_docs:
        raise ValueError("No documents found to index. Check dataset and knowledge paths.")

    print(f"  Total: {len(all_docs)} documents — embedding now...")

    vectorstore = Chroma.from_documents(
        documents=all_docs,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
    )
    vectorstore.persist()

    print(f"✅ ChromaDB built and persisted to {CHROMA_DIR}")
    print(f"   {len(all_docs)} documents indexed")
    return vectorstore


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build BotaniCart RAG vector store")
    parser.add_argument("--rebuild", action="store_true", help="Force full rebuild")
    args = parser.parse_args()
    build_vectorstore(force_rebuild=args.rebuild)
