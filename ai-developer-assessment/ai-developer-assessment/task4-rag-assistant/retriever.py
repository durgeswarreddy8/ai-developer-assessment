MIN_SIMILARITY = 0.25  # tune using: python main.py test


def retrieve(store, question, k=3, min_similarity=MIN_SIMILARITY):
    results = []
    for doc, distance in store.similarity_search_with_score(question, k=k):
        similarity = 1 - distance  # Chroma returns cosine distance
        results.append({
            "chunk_id": doc.metadata["chunk_id"],
            "source": doc.metadata["source"],
            "similarity": round(float(similarity), 3),
            "text": doc.page_content,
            "used": bool(similarity >= min_similarity),
        })
    return results
