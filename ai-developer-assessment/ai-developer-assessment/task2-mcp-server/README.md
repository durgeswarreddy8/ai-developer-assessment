# MCP Server + Tool Integration

## Setup (Python 3.10+)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python database/init_db.py
cp .env.example .env                                # add your API key
python client.py --demo                             # MCP only, no key needed
python client.py                                    # chat with the LLM
python -m unittest discover tests
```

## Architecture
```
User -> client.py <-> llm_handler.py <-> LLM API (Groq)
            |
            | MCP (JSON-RPC over stdio)
        server.py -> sql_tool | file_tool | calculator_tool
```
MCP is a protocol for connecting AI applications to tools and resources. The server
owns the tools; the client discovers and calls them. The LLM never talks to the server.

## Communication workflow
1. The client starts `server.py` as a subprocess and sends `initialize`.
2. `tools/list` returns each tool's name, description and JSON input schema.
3. The client passes these to the LLM along with the question.
4. The LLM replies with a tool request; the client sends `tools/call`.
5. The result goes back to the LLM, repeating until it gives a final answer (max 8 turns).

## Tools
Registered with `@mcp.tool()`; FastMCP builds schemas from type hints and docstrings.

| Tool | Input | Example output |
|---|---|---|
| `sql_query` | `query: str` | `{"row_count": 3, "truncated": false, "rows": [...]}` |
| `read_file` | `filename: str` | File text |
| `calculator` | `expression: str` (`"10*1500"`) | `15000` |
| `downtime_cost` | `hours: float, cost_per_hour: float` | `10000` |

`calculator` covers the required calculator; `downtime_cost` adds named, validated inputs
for the assignment's example.

## Security
- SQL: read-only connection, SELECT only, SQLite authorizer allowlisting tables and
  functions, one statement per call, row limit and timeout.
- Files: resolved path must stay inside `sample_files/`; extension and size limits.
- Calculator: syntax-tree evaluation, no `eval`, no powers, bounded values.
- LLM: tool results are treated as data (this reduces, but does not eliminate, prompt
  injection risk). The key stays in `.env`, which git ignores.

## Limitations and future work
- Local stdio, single user, no authentication. Next: Streamable HTTP with auth.
- Sample SQLite data and plain text only. Next: a real database, PDF support.
- Conversation history grows without limit. Next: trimming or summarising.
- The automated loop test uses a scripted LLM, so tool *selection* must be checked
  manually with a real key.

## Sample logs
`logs/demo_output.txt` is a run of `python client.py --demo`.
`logs/llm_output.txt` holds shortened excerpts of live LLM runs.
