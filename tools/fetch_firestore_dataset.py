# tools/fetch_firestore_dataset.py
#
# Dumps the Firestore 'products' collection to dataset.json at repo root.
# Run BEFORE rag_ingestion.py — this provides the rich product data for embeddings.
#
# Usage:
#   python -m tools.fetch_firestore_dataset

import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.firebase_config import FirebaseConfig

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "dataset.json"


def fetch_products() -> dict:
    """
    Fetch all documents from Firestore 'products' collection.
    Returns a dict grouped by category: {"Houseplants": [...], ...}
    """
    db = FirebaseConfig.get_db()
    products_ref = db.collection("products")

    print("Fetching all products from Firestore...")
    docs = list(products_ref.stream())
    print(f"  Retrieved {len(docs)} documents")

    grouped: dict[str, list] = {}

    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id

        category = data.get("category", "Uncategorized")
        if category not in grouped:
            grouped[category] = []
        grouped[category].append(data)

    return grouped


def save_dataset(grouped: dict) -> None:
    """Write grouped products to dataset.json."""
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(grouped, f, indent=2, default=str)

    print(f"\nSaved to {OUTPUT_PATH}")
    print("\nSummary:")
    total = 0
    for category, items in grouped.items():
        print(f"  {category}: {len(items)} products")
        total += len(items)
    print(f"  TOTAL: {total} products")


if __name__ == "__main__":
    grouped = fetch_products()
    save_dataset(grouped)
    print("\n✅ dataset.json ready for RAG ingestion")
