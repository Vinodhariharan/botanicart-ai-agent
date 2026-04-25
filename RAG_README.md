# BotaniCart RAG Agent — Implementation Guide

## Architecture overview

```
User query → FastAPI /chat → LangChain ReAct Agent (Gemini 1.5 Flash)
  → routes to one of:
    ├── search_products        → Firebase Firestore (live price/stock)
    ├── get_care_guides        → Firebase Firestore (structured care data)
    ├── get_categories         → Firebase Firestore (category list)
    ├── plant_knowledge_search → ChromaDB (Gemini embeddings)
    └── pet_safe_plant_search  → ChromaDB (pet_safe=True filter)
  → eval_logger records interaction (query, tools used, latency)
  → ChatResponse returned to frontend
```

The agent uses Gemini's tool descriptions to route each query to the correct tool.
Knowledge questions (care tips, troubleshooting, "best plant for X") go to ChromaDB.
Live inventory/price/stock queries go to Firestore.

---

## Prerequisites

Before running anything, make sure you have:

- Python 3.10+
- A `.env` file at the **repo root** (`botanicart-ai-agent/.env`) with these keys:

```env
GEMINI_API_KEY=your_google_gemini_api_key

FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY_ID=your_private_key_id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your_service_account@project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your_client_id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token
```

Get your `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/app/apikey).
Get Firebase credentials from your Firebase Console → Project Settings → Service Accounts → Generate new private key.

---

## How to run — step by step

Run all commands from the **repo root** (`botanicart-ai-agent/`).

### Step 1 — Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 2 — Install all dependencies

```bash
pip install -r requirements.txt
```

This installs FastAPI, LangChain, Firebase Admin, ChromaDB, and all other dependencies.

### Step 3 — Fetch live product data from Firestore

```bash
python -m tools.fetch_firestore_dataset
```

This connects to your Firestore `products` collection and writes `dataset.json`
at the repo root. You should see output like:

```
Fetching all products from Firestore...
  Retrieved 42 documents

Saved to .../dataset.json

Summary:
  Houseplants: 18 products
  Succulents & Cacti: 10 products
  ...
  TOTAL: 42 products

✅ dataset.json ready for RAG ingestion
```

**Verify the data is rich before proceeding:**

```bash
python -c "
import json
with open('dataset.json') as f:
    d = json.load(f)
for cat, items in d.items():
    sample = items[0] if items else {}
    print(f'{cat}: {len(items)} items, keys: {list(sample.keys())[:8]}')
"
```

You should see `details`, `stock`, `subCategory` in the keys.

> ⚠️ Do NOT use the `dataset.json` from the BotaniCart frontend repo — it is a
> UI mock with thin fields and will produce poor embeddings.

### Step 4 — Build the ChromaDB vector store

```bash
python -m tools.rag_ingestion
```

Expected output:

```
Building ChromaDB vector store from scratch...
  Built 42 product documents
  Built 28 care guide chunks from .../knowledge/care_guides
  Built 10 FAQ documents
  Total: 80 documents — embedding now...
✅ ChromaDB built and persisted to .../chroma_db
   80 documents indexed
```

This creates a `chroma_db/` directory at the repo root. This only needs to be
run once — or re-run with `--rebuild` when you add new products or knowledge:

```bash
python -m tools.rag_ingestion --rebuild
```

> ⚠️ If you see `GEMINI_API_KEY not set`, ensure your `.env` file is at the
> repo root and contains the key.

### Step 5 — Start the server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## Verify the server is working

### Health check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "firebase_initialized": true,
  "agent_stats": {
    "total_queries": 0,
    "rag_tool_calls": 0,
    "firestore_tool_calls": 0,
    "avg_latency_ms": 0.0,
    "errors": 0,
    "log_file": "...eval_logs/interactions.jsonl"
  }
}
```

### Test RAG routing (should call plant_knowledge_search)

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have a shaded apartment in Chennai, what plant works?", "user_id": "test", "session_id": "s1"}'
```

### Test Firestore routing (should call search_products)

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me plants under 500 rupees", "user_id": "test", "session_id": "s2"}'
```

### Test pet-safe routing (should call pet_safe_plant_search)

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have two cats, what plants can I buy?", "user_id": "test", "session_id": "s3"}'
```

---

## Admin endpoints

After running a few queries, use these to inspect agent behaviour:

```bash
# Aggregated stats — query volume, tool split, avg latency
curl http://localhost:8000/admin/stats

# Last 10 raw interaction records
curl "http://localhost:8000/admin/logs?n=10"

# Interactions for a specific session
curl "http://localhost:8000/admin/logs?session_id=s1"

# Per-tool call frequency across all interactions
curl http://localhost:8000/admin/tools-breakdown
```

| Endpoint | What it returns |
|---|---|
| `GET /health` | Health status + in-memory agent stats |
| `GET /admin/stats` | Query volume, error rate, avg latency, tool split |
| `GET /admin/logs?n=20` | Last N raw interaction records from JSONL |
| `GET /admin/logs?session_id=X` | All records for a specific session |
| `GET /admin/tools-breakdown` | Per-tool call counts across all logged interactions |

---

## What gets indexed

Three document types are embedded into ChromaDB:

**Products** — rich prose blobs built from Firestore product data: title, category,
price, description, sunlight, watering, maintenance, toxicity, scientific name, and
extended expert notes. Each document carries a `pet_safe` boolean metadata field
enabling filtered pet-safe searches.

**Care guides** — three markdown files in `knowledge/care_guides/` split by `##`
headers into chunks. Covers watering, troubleshooting (pests, root rot, yellow
leaves), and plant recommendations for beginners and low-light environments.

**FAQs** — 10 Q&A pairs in `knowledge/faqs.py` covering the most common customer
questions. These are the highest-impact documents — they match vague intent-driven
queries ("best plant for a forgetful person") that structured Firestore queries cannot handle.

---

## Extending the knowledge base

**Add more FAQs** — edit `knowledge/faqs.py`, append to `FAQS`. Each entry needs
`question`, `answer` (detailed prose), and `tags`. Then rebuild:
```bash
python -m tools.rag_ingestion --rebuild
```

**Add a new care guide** — create a `.md` file in `knowledge/care_guides/`.
Use `##` headings for section boundaries. Write in prose paragraphs (not bullet
lists — prose embeds better). Then rebuild.

**Add extended product knowledge** — edit `EXTENDED_KNOWLEDGE` in
`tools/rag_ingestion.py`. The key is the product link slug from `dataset.json`
(e.g. `"monstera-deliciosa"`). Then rebuild.

**Add new products** — re-run `fetch_firestore_dataset` then `rag_ingestion --rebuild`
whenever you add products to Firestore.

---

## Eval logs

Every agent interaction is appended to `eval_logs/interactions.jsonl`.
Each line is a self-contained JSON record:

```json
{
  "timestamp": "2025-01-01T12:00:00+00:00",
  "session_id": "abc123",
  "query": "What plant is good for a shaded apartment?",
  "response": "For a shaded apartment, I recommend...",
  "tools_used": ["plant_knowledge_search", "search_products"],
  "latency_ms": 1842.3,
  "retrieved_doc_ids": [],
  "error": null
}
```

The JSONL format is directly compatible with RAGAS and DeepEval. You can compute
`context_precision`, `answer_relevancy`, and `faithfulness` metrics over this log
to quantify RAG quality over time.

---

## Resume bullet points

- **Retrieval-Augmented Generation pipeline**: Built a production RAG pipeline
  using ChromaDB (vector store), Google Generative AI embeddings, and LangChain
  ingesting 3 document types (product catalog, care guides, FAQs) for semantic
  retrieval over 80+ plant knowledge chunks with Firestore as live inventory backend.

- **Agentic tool routing**: Extended a LangChain ReAct agent (Gemini 1.5 Flash)
  with intent-aware tool routing — directing semantic queries (care tips, suitability,
  troubleshooting) to ChromaDB while routing live inventory/price queries to Firestore,
  improving response accuracy for knowledge-heavy questions.

- **Observability and eval logging**: Implemented a JSONL interaction logger capturing
  per-query latency, tool call breakdown, and session IDs — surfaced via FastAPI admin
  endpoints (`/admin/stats`, `/admin/logs`, `/admin/tools-breakdown`) and designed for
  downstream RAGAS evaluation to measure context precision and answer relevancy at scale.
