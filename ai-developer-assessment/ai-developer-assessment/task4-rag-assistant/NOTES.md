# Design Notes: Maintenance RAG Assistant

## Assumptions
- The knowledge base is small, English, plain-text and trusted.
- The sample documents are self-created for this demo. They are not manufacturer manuals.
- One user at a time, through the command line.
- An internet connection and a Groq API key are available for answer generation.

## Code walkthrough
| File | Role |
|---|---|
| `document_loader.py` | Reads the `.txt` files and records the source name |
| `chunking.py` | Splits text into chunks (500 characters, 50 overlap) with IDs |
| `embeddings.py` | Runs all-MiniLM-L6-v2 locally on ONNX Runtime |
| `vector_store.py` | Builds and loads the ChromaDB index |
| `retriever.py` | Gets the top 3 chunks and applies a 0.25 similarity threshold |
| `llm_handler.py` | Holds the grounding prompt and calls the LLM |
| `main.py` | Command line, logging and test questions |

## Trade-offs
- **Local embeddings:** free and private for indexing, but less accurate than larger models.
- **Hosted LLM:** easy to set up, but retrieved text is sent to an external service.
- **Similarity threshold:** blocks clearly unrelated questions. Set too high, it rejects valid ones; set too low, weak chunks reach the LLM, which then relies on the prompt to refuse.
- **ChromaDB:** simple and local, but not set up here for many concurrent users.
- **Full re-index on ingest:** avoids duplicates, but is slow for large collections.
- **JSON log file:** easy to inspect, but rewritten on every question and unsafe with concurrent users.
- **ONNX instead of sentence-transformers:** same model with fewer dependencies. It also avoided a Windows Application Control block on a scikit-learn file.

## Production improvements
- Support PDF and Word files, keeping page and section metadata.
- Split by section headings, and re-index only changed documents.
- Combine keyword and vector search, then re-rank the results.
- Build a labelled question set to measure retrieval accuracy and tune the threshold.
- Check automatically that each answer is supported by its cited chunks.
- Add an API and web interface with authentication and access control.
- Move logs to a database, with retention rules and error monitoring.
- Handle LLM timeouts, rate limits and retries.
