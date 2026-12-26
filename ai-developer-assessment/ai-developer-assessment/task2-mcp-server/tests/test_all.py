import asyncio
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from llm_handler import LLMHandler
from tools.calculator_tool import calculate, downtime_cost
from tools.file_tool import read_text_file
from tools.sql_tool import run_query


class ToolTests(unittest.TestCase):
    def test_sql(self):
        self.assertEqual(run_query("SELECT * FROM complaints")["row_count"], 5)
        for bad in ("DELETE FROM complaints", "SELECT * FROM sqlite_master",
                    "SELECT 1; DROP TABLE complaints",
                    "SELECT load_extension('x')"):
            with self.subTest(bad), self.assertRaises(ValueError):
                run_query(bad)

    def test_file(self):
        self.assertIn("inspection", read_text_file("maintenance.txt"))
        for bad in ("../server.py", "/etc/passwd", "missing.txt"):
            with self.subTest(bad), self.assertRaises(ValueError):
                read_text_file(bad)

    def test_calculator(self):
        self.assertEqual(calculate("10 * 1500"), 15000)
        self.assertEqual(downtime_cost(5, 2000), 10000)
        for bad in ("__import__('os')", "9**9**9", "1/0", "2 +"):
            with self.subTest(bad), self.assertRaises(ValueError):
                calculate(bad)
        with self.assertRaises(ValueError):
            downtime_cost(-1, 5)


class LoopTest(unittest.TestCase):
    """Checks the tool loop with a scripted stand-in for the LLM."""
    def test_loop(self):
        call = NS(id="t1", function=NS(name="calculator", arguments='{"expression": "2+2"}'))
        replies = iter([NS(content=None, tool_calls=[call]), NS(content="4", tool_calls=None)])

        async def create(**kwargs):
            return NS(choices=[NS(message=next(replies))])

        async def call_tool(name, args):
            return NS(isError=False, content=[NS(type="text", text="4")])

        client = NS(chat=NS(completions=NS(create=create)))
        handler = LLMHandler(NS(call_tool=call_tool), [], client)
        self.assertEqual(asyncio.run(handler.ask("2+2?")), "4")
        self.assertEqual(handler.history[2]["tool_call_id"], "t1")


if __name__ == "__main__":
    unittest.main()
