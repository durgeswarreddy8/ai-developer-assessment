"""MCP server exposing the tools over stdio."""
from mcp.server.fastmcp import FastMCP

from tools import calculator_tool, file_tool, sql_tool

mcp = FastMCP("OpsFlo Tools")


@mcp.tool()
def sql_query(query: str) -> dict:
    """Run a read-only SELECT on the maintenance database.

    Table: complaints(id, machine, issue, priority, status, reported_on).
    priority is 'low', 'medium' or 'high'. status is 'open', 'in_progress' or
    'closed'. reported_on is YYYY-MM-DD.
    """
    return sql_tool.run_query(query)


@mcp.tool()
def read_file(filename: str) -> str:
    """Read an approved text file. The machine maintenance manual is 'maintenance.txt'."""
    return file_tool.read_text_file(filename)


@mcp.tool()
def calculator(expression: str) -> float:
    """Evaluate arithmetic, e.g. '(12 + 3) * 4'. Do not use commas or currency symbols."""
    return calculator_tool.calculate(expression)


@mcp.tool()
def downtime_cost(hours: float, cost_per_hour: float) -> float:
    """Calculate downtime or maintenance cost from hours and hourly rate."""
    return calculator_tool.downtime_cost(hours, cost_per_hour)


if __name__ == "__main__":
    mcp.run(transport="stdio")
