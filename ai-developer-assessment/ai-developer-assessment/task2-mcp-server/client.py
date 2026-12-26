"""MCP client. `python client.py` to chat, `python client.py --demo` to test without an LLM."""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent
DEMO_CALLS = [
    ("sql_query", {"query": "SELECT * FROM complaints WHERE priority = 'high'"}),
    ("read_file", {"filename": "maintenance.txt"}),
    ("calculator", {"expression": "10 * 1500"}),
    ("downtime_cost", {"hours": 5, "cost_per_hour": 2000}),
    ("sql_query", {"query": "DELETE FROM complaints"}),
    ("read_file", {"filename": "../.env"}),
    ("downtime_cost", {"hours": -1, "cost_per_hour": 2000}),
]


async def main():
    load_dotenv(ROOT / ".env")
    demo = "--demo" in sys.argv
    if not demo and not os.getenv("GROQ_API_KEY"):
        sys.exit("Set GROQ_API_KEY in .env (or run with --demo).")

    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "client.log")])
    logging.getLogger("agent").setLevel(logging.INFO)

    server = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")])
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print("Discovered tools:", ", ".join(t.name for t in tools))

            if demo:
                for name, args in DEMO_CALLS:
                    result = await session.call_tool(name, args)
                    status = "ERROR" if result.isError else "OK"
                    text = " ".join(c.text for c in result.content if c.type == "text")
                    print(f"\n> {name} {json.dumps(args)}\n{status}: {text}")
                return

            from llm_handler import LLMHandler
            handler = LLMHandler(session, tools)
            print("Ask a question, or type 'exit'.")
            while True:
                try:
                    question = (await asyncio.to_thread(input, "\nYou: ")).strip()
                except EOFError:
                    break
                if question.lower() in {"exit", "quit"}:
                    break
                if not question:
                    continue
                try:
                    print("Assistant:", await handler.ask(question))
                except Exception as exc:
                    print(f"LLM request failed: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
