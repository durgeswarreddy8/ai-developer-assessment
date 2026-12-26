from langchain_chroma import Chroma
from chunking import split_documents
from document_loader import load_documents
from embeddings import get_embedding_model


def get_store():
    return Chroma(
        collection_name="maintenance_documents",
        embedding_function=get_embedding_model(),
        persist_directory="./vector_db",
        collection_metadata={"hnsw:space": "cosine"},
    )


def build_index():
    """Rebuild from scratch, so re-running never duplicates chunks."""
    chunks = split_documents(load_documents())
    store = get_store()
    store.reset_collection()
    store.add_documents(chunks, ids=[c.metadata["chunk_id"] for c in chunks])
    return store, len(chunks)
