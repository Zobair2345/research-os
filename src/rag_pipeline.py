
"""
ResearchOS v0.6
RAG Pipeline: Chunking, Embeddings and Retrieval
"""

from pathlib import Path
import hashlib
import re

import chromadb
from sentence_transformers import SentenceTransformer
from chromadb.errors import NotFoundError


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "chroma_db"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150


# ==========================================
# INITIALIZE EMBEDDINGS AND DATABASE
# ==========================================

_model = None
_client = None


def get_embedding_model():
    """Load the embedding model once."""

    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)

    return _model


def get_chroma_client():
    """Create or connect to the local database."""

    global _client

    if _client is None:
        DB_PATH.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(
            path=str(DB_PATH)
        )

    return _client


# ==========================================
# STEP 1: CLEAN TEXT
# ==========================================

def clean_text(text):
    """Normalize whitespace in extracted PDF text."""

    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


# ==========================================
# STEP 2: SPLIT TEXT INTO CHUNKS
# ==========================================

def chunk_text(text, chunk_size=CHUNK_SIZE,
               overlap=CHUNK_OVERLAP):
    """
    Split text into overlapping chunks.

    Overlap helps preserve context between chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if not 0 <= overlap < chunk_size:
        raise ValueError(
            "overlap must be between 0 and chunk_size."
        )

    text = clean_text(text)

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Prefer splitting at a word boundary.
        if end < len(text):
            boundary = text.rfind(
                " ", start + chunk_size // 2, end
            )

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(start + 1, end - overlap)

    return chunks


# ==========================================
# STEP 3: PREPARE PDF CHUNKS
# ==========================================

def prepare_document_chunks(pages):
    """
    Convert extracted PDF pages into chunks.

    Expected format:
    [
        {"page_number": 1, "text": "..."},
        {"page_number": 2, "text": "..."}
    ]
    """

    documents = []

    for page in pages:
        page_number = int(page["page_number"])
        text = page.get("text", "")

        chunks = chunk_text(text)

        for chunk_index, chunk in enumerate(chunks):

            documents.append({
                "text": chunk,
                "page_number": page_number,
                "chunk_index": chunk_index
            })

    return documents


# ==========================================
# STEP 4: INDEX A RESEARCH PAPER
# ==========================================

def index_paper(paper_id, pages):
    """
    Embed and store the paper's chunks.

    Each paper receives a separate collection.
    Re-indexing replaces the old collection.
    """

    documents = prepare_document_chunks(pages)

    if not documents:
        raise ValueError(
            "No extractable text found in this paper."
        )

    # Create a safe, deterministic collection name.
    paper_hash = hashlib.sha256(
        str(paper_id).encode("utf-8")
    ).hexdigest()[:24]

    collection_name = f"paper_{paper_hash}"

    client = get_chroma_client()
    model = get_embedding_model()

    # Build embeddings before replacing existing data.
    texts = [doc["text"] for doc in documents]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()

    # Replace any existing index for this paper.
    try:
        client.delete_collection(
            name=collection_name
        )
    except (ValueError, NotFoundError):
        pass

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    # Insert in batches to avoid oversized requests.
    batch_size = 100

    for start in range(0, len(documents), batch_size):

        batch = documents[start:start + batch_size]
        batch_embeddings = embeddings[
            start:start + batch_size
        ]

        collection.add(
            ids=[
                f"chunk_{start + i}"
                for i in range(len(batch))
            ],
            documents=[
                doc["text"] for doc in batch
            ],
            embeddings=batch_embeddings,
            metadatas=[
                {
                    "page_number": doc["page_number"],
                    "chunk_index": doc["chunk_index"],
                    "paper_id": str(paper_id)
                }
                for doc in batch
            ]
        )

    return {
        "collection_name": collection_name,
        "total_chunks": len(documents),
        "total_pages": len(pages)
    }


# ==========================================
# STEP 5: RETRIEVE RELEVANT PASSAGES
# ==========================================

def retrieve_chunks(paper_id, question, top_k=5):
    """
    Retrieve the most relevant chunks for a question.

    Returns text, page numbers and distances.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    paper_hash = hashlib.sha256(
        str(paper_id).encode("utf-8")
    ).hexdigest()[:24]

    collection_name = f"paper_{paper_hash}"

    client = get_chroma_client()

    try:
        collection = client.get_collection(
            name=collection_name
        )
    except (ValueError, NotFoundError):
        raise ValueError(
            "Paper not indexed. Run index_paper first."
        )

    count = collection.count()

    if count == 0:
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        [question],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(max(1, top_k), count),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        retrieved.append({
            "text": text,
            "page_number": metadata["page_number"],
            "distance": distance
        })

    return retrieved
