from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents, chunk_size=500, chunk_overlap=50):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents(documents)
    counts = {}
    for chunk in chunks:
        src = chunk.metadata["source"]
        counts[src] = counts.get(src, 0) + 1
        chunk.metadata["chunk_id"] = f"{src}#{counts[src]}"
    return chunks
