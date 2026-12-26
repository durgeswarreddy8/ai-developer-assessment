# AI Developer Assessment

Two tasks built around industrial maintenance use cases.

| Task | What it does | Folder |
|---|---|---|
| Task 2: MCP Server + Tool Integration | An LLM uses SQL, file reading and calculator tools through an MCP server | [task2-mcp-server](task2-mcp-server) |
| Task 4: Retrieval-Based AI Assistant | Answers maintenance questions from a document knowledge base | [task4-rag-assistant](task4-rag-assistant) |

## Tech stack
Python, MCP Python SDK, LangChain, ChromaDB, all-MiniLM-L6-v2 (ONNX), Groq (`openai/gpt-oss-120b`), SQLite

## Task 2: MCP Server + Tool Integration

```
User -> MCP client <-> LLM
             |
         MCP server -> SQL | File reader | Calculator
```

- Tools: `sql_query`, `read_file`, `calculator`, `downtime_cost`
- Read-only SQL, file access limited to one folder, calculator without `eval`
- Includes unit tests and a demo mode that needs no API key

## Task 4: Retrieval-Based AI Assistant

```
Documents -> Chunks -> Embeddings -> ChromaDB
Question -> Similarity search -> LLM -> Grounded answer + log
```

- Five sample maintenance documents, chunked at 500 characters with 50 overlap
- Top 3 retrieval with a similarity threshold
- Refuses questions the documents don't cover
- Logs the question, retrieved chunks, scores and answer

## Running the projects
Each folder has its own `README.md` with setup steps and `NOTES.md` with assumptions, trade-offs and production improvements. A free Groq API key is needed for LLM answers.

## Sample inputs and outputs
- Task 2: [logs](task2-mcp-server/logs)
- Task 4: [sample_outputs.md](task4-rag-assistant/sample_outputs.md)
