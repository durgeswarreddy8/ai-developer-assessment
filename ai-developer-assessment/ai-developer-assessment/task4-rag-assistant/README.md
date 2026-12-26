# Maintenance RAG Assistant

Answers maintenance questions using only a local document knowledge base.

## Setup
Python 3.10 to 3.12 recommended.

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env

Put a Groq API key (console.groq.com) in `.env`. The embedding model downloads on the first run.

    python main.py ingest            # build or rebuild the index
    python main.py chat              # interactive
    python main.py ask "Why is my belt vibrating?"
    python main.py test              # test questions, writes sample_outputs.md

Run `ingest` again whenever the documents change.

## Architecture
Ingestion: documents -> chunking -> embeddings -> ChromaDB
Query: question -> embedding -> similarity search -> threshold -> LLM -> answer + log

## Design choices
- **RAG:** the model answers from retrieved company text instead of its own memory.
- **Chunking:** RecursiveCharacterTextSplitter, 500 characters with 50 overlap. The documents are short sections, so this keeps most procedures together; the splitter prefers paragraph and line breaks.
- **Embeddings:** all-MiniLM-L6-v2 on ONNX Runtime (through ChromaDB). Free and runs on CPU. Documents and queries use the same model.
- **Vector DB:** ChromaDB. Simple, local, persistent and stores metadata.
- **Retrieval:** top 3 by cosine similarity, with similarity and source recorded.
- **Unsupported questions:** two guards. Chunks below 0.25 similarity are dropped (no LLM call if none remain), and the prompt requires a fixed refusal. These reduce hallucination but do not guarantee accuracy.
- **Logging:** question, chunks, source, score, used flag and answer go to `logs/retrieval_logs.json`.

## Testing
| Question type | Expected |
|---|---|
| Inspection, vibration, schedule, safety, start-up, overheating | Grounded answer with source |
| Sensor calibration, telephone | Refusal |

## Limitations
Text files only, sample (not manufacturer) documents, and a threshold tuned on a small set.
