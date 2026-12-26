# Design Notes: MCP Server + Tool Integration

## Assumptions
- One local user runs the client, which starts the server as a subprocess (stdio).
- The sample database and maintenance file are made-up demo data.
- The LLM provider supports OpenAI-style tool calling (Groq here).
- Questions, tool results and file contents may be sent to the LLM provider.

## Trade-offs
- **stdio transport:** simple with no network setup, but not usable by remote clients.
- **Own tool-calling loop:** easy to follow and explain, but I maintain history and error handling myself.
- **SELECT-only SQL:** safe, but queries starting with `WITH` are also rejected and no data can be changed.
- **Allowlisted tables and functions:** safer, but new ones must be added by hand.
- **Restricted calculator:** no `eval` and no powers, so it handles basic arithmetic only.
- **Single approved folder:** protects other files, but limits what can be read.

## Production improvements
- Use Streamable HTTP with authentication and per-user permissions.
- Use a server database with a read-only account.
- Add rate limits, retries and timeouts for LLM and tool calls.
- Trim or summarise conversation history.
- Keep structured audit logs of every tool call, with sensitive values masked.
- Add automated end-to-end MCP tests and checks of the LLM's tool selection.
