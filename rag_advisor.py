"""
GreenHomeAI v2 — RAG Advisor (Ollama Embeddings Edition)
=========================================================
Phase 4: Retrieval Augmented Generation advisor.

This version uses Ollama for BOTH embeddings and generation.
No torch, no sentence-transformers, no DLL issues on Windows.

Requires two Ollama models:
  ollama pull nomic-embed-text   (~274MB — for embeddings)
  ollama pull llama3.1           (~4.9GB — for generation, already pulled)

Usage:
  python rag_advisor.py
"""

import sys
import types

# Stub out onnxruntime before chromadb loads — prevents DLL crash on Windows
try:
    import onnxruntime as _ort_check  # noqa
except Exception:
    sys.modules["onnxruntime"] = types.ModuleType("onnxruntime")

import requests
from pathlib import Path

import chromadb

from knowledge_base import get_all_documents

# ── Config ────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
CHROMA_DIR      = BASE_DIR / "data" / "chroma_db"
COLLECTION_NAME = "seai_knowledge_v2"   # v2 = Ollama embeddings
OLLAMA_BASE     = "http://localhost:11434"
OLLAMA_EMBED    = f"{OLLAMA_BASE}/api/embeddings"
OLLAMA_GENERATE = f"{OLLAMA_BASE}/api/generate"
EMBED_MODEL     = "nomic-embed-text"
GENERATE_MODEL  = "llama3.1"
TOP_K           = 3


# ── Ollama embedding helpers ──────────────────────────────────
def embed(text: str) -> list:
    """Embed a single string using Ollama nomic-embed-text. Returns float list."""
    resp = requests.post(
        OLLAMA_EMBED,
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


def embed_batch(texts: list) -> list:
    """Embed a list of strings, returning a list of vectors."""
    embeddings = []
    for i, text in enumerate(texts):
        print(f"    Embedding {i+1}/{len(texts)}...", end="\r")
        embeddings.append(embed(text))
    print(f"    Embedded {len(texts)}/{len(texts)} documents.     ")
    return embeddings


# ── ChromaDB ──────────────────────────────────────────────────
def get_chroma_collection():
    """Get or create the ChromaDB collection."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    # embedding_function=None — we supply our own embeddings from Ollama
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
        embedding_function=None,
    )
    return collection


def ingest_documents(force: bool = False):
    """
    Embed all knowledge base documents via Ollama and store in ChromaDB.
    Skips if already ingested unless force=True.
    """
    collection = get_chroma_collection()
    existing   = collection.count()
    docs       = get_all_documents()

    if existing >= len(docs) and not force:
        print(f"  ChromaDB already has {existing} documents — skipping ingestion.")
        return collection

    print(f"\nIngesting {len(docs)} documents into ChromaDB...")
    print(f"  Using Ollama embed model: {EMBED_MODEL}")

    ids        = [doc["id"]           for doc in docs]
    texts      = [doc["text"].strip()  for doc in docs]
    metadatas  = [{"topic": doc["topic"], "source": doc["source"]} for doc in docs]

    print("  Generating embeddings via Ollama (this takes ~30s first time)...")
    embeddings = embed_batch(texts)

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    print(f"  Ingested {len(docs)} documents successfully.")
    print(f"  ChromaDB stored at: {CHROMA_DIR}")
    return collection


# ── Retrieval ─────────────────────────────────────────────────
def retrieve(query: str, collection, top_k: int = TOP_K) -> list:
    """
    Embed the query via Ollama and retrieve the top_k most relevant chunks.
    Returns list of dicts: text, topic, source, distance.
    """
    query_embedding = embed(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i in range(len(results["documents"][0])):
        chunks.append({
            "text":     results["documents"][0][i],
            "topic":    results["metadatas"][0][i]["topic"],
            "source":   results["metadatas"][0][i]["source"],
            "distance": results["distances"][0][i],
        })
    return chunks


# ── Prompt builder ────────────────────────────────────────────
def build_prompt(query: str, chunks: list, house_context: dict = None) -> str:
    context_blocks = []
    for i, chunk in enumerate(chunks, 1):
        text = chunk["text"].strip()
        if len(text) > 400:
            text = text[:400] + "..."
        context_blocks.append(f"[Source {i}: {chunk['source']}]\n{text}")
    context_text = "\n\n".join(context_blocks)

    house_section = ""
    if house_context:
        house_section = f"""
The homeowner's current situation:
- House built: {house_context.get('year_built', 'unknown')}
- Current CO2: {house_context.get('co2_baseline', 'unknown')} kg/year
- Heating fuel: {house_context.get('heating_fuel', 'unknown')}
- Wall U-value: {house_context.get('uvalue_wall', 'unknown')} W/m2K
- Attic U-value: {house_context.get('uvalue_roof', 'unknown')} W/m2K
"""

    return f"""You are GreenHomeAI, an assistant for Irish homeowners about SEAI grants and retrofits.
Answer using ONLY the context below. Be concise — 2 to 3 short paragraphs maximum.
Use exact figures from the context. If the answer is not in the context, say so.
{house_section}
--- CONTEXT ---
{context_text}
---------------
Question: {query}
Answer:"""


# ── Ollama generation ─────────────────────────────────────────
def query_ollama(prompt: str, model: str = GENERATE_MODEL) -> str:
    try:
        response = requests.post(
            OLLAMA_GENERATE,
            json={
                "model":  model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.3, "num_predict": 256},
            },
            timeout=300,
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except requests.exceptions.ConnectionError:
        return "ERROR: Cannot connect to Ollama. Make sure Ollama is running."
    except requests.exceptions.Timeout:
        return "ERROR: Ollama took too long to respond. Try a shorter question."
    except Exception as e:
        return f"ERROR: Unexpected error from Ollama: {e}"


# ── Main ask() function (called by FastAPI) ───────────────────
def ask(
    query: str,
    collection=None,
    house_context: dict = None,
    verbose: bool = False,
) -> dict:
    """
    Full RAG pipeline: retrieve relevant chunks then generate answer.
    Returns dict with keys: answer, sources, chunks.
    """
    if collection is None:
        collection = get_chroma_collection()

    chunks = retrieve(query, collection)

    if verbose:
        print(f"\n  Retrieved {len(chunks)} chunks:")
        for c in chunks:
            print(f"    [{c['topic']}] {c['source']} (distance: {c['distance']:.3f})")

    prompt = build_prompt(query, chunks, house_context)
    answer = query_ollama(prompt)
    sources = list(set(c["source"] for c in chunks))

    return {"answer": answer, "sources": sources, "chunks": chunks}


# ── Ollama health check ───────────────────────────────────────
def check_ollama() -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
        has_embed = any("nomic-embed-text" in m for m in models)
        has_llm   = any("llama3.1" in m for m in models)
        if not has_embed:
            print("  WARNING: nomic-embed-text not found.")
            print("  Run: ollama pull nomic-embed-text")
        if not has_llm:
            print("  WARNING: llama3.1 not found.")
            print("  Run: ollama pull llama3.1")
        return has_embed and has_llm
    except Exception:
        return False


# ── Interactive chat ──────────────────────────────────────────
def interactive_chat(collection, house_context: dict = None):
    print("\n" + "="*60)
    print("  GreenHomeAI Advisor — Ask me anything about retrofits")
    print("  Type 'quit' to exit, 'sources' to see last sources used")
    print("="*60)
    last_result = None
    while True:
        try:
            query = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye!")
            break
        if not query:
            continue
        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if query.lower() == "sources" and last_result:
            for s in last_result["sources"]:
                print(f"  - {s}")
            continue
        print("\nGreenHomeAI: (thinking...)")
        last_result = ask(query, collection, house_context)
        print(f"\nGreenHomeAI: {last_result['answer']}")


def run_demo_questions(collection):
    questions = [
        "How much is the SEAI grant for attic insulation?",
        "Can I get a grant for a new gas boiler?",
        "What is the Warmer Homes Scheme and do I qualify if I get Fuel Allowance?",
        "My house was built in 1972 with cavity walls. What upgrades should I do first?",
        "How much will I save per year if I install a heat pump?",
        "Can my landlord apply for SEAI grants on the rental property I live in?",
    ]
    print("\n" + "="*60)
    print("  Running demo questions...")
    print("="*60)
    for q in questions:
        print(f"\nQ: {q}")
        result = ask(q, collection)
        print(f"A: {result['answer'][:400]}...")
        print(f"   Sources: {', '.join(result['sources'])}")


def main():
    print("\nGreenHomeAI v2 — RAG Advisor (Ollama Embeddings)\n")
    print("Checking Ollama connection...")
    ollama_ok = check_ollama()
    if not ollama_ok:
        print("\n  Ollama not ready. Please ensure:")
        print("    ollama pull nomic-embed-text")
        print("    ollama pull llama3.1")
        return

    print("  Ollama ready ✓")
    collection = ingest_documents()

    mode = input("\nChoose mode — (d)emo questions / (c)hat interactively: ").strip().lower()
    if mode == "d":
        run_demo_questions(collection)
    else:
        interactive_chat(collection)

    print("\nPhase 4 Complete!")


if __name__ == "__main__":
    main()
