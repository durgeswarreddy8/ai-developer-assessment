"""Arithmetic evaluator that walks the syntax tree. No eval()."""
import ast
import math
import operator

BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.Mod: operator.mod}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
LIMIT = 1e15


def _evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        result = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in BINARY:
        result = BINARY[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    elif isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
        result = UNARY[type(node.op)](_evaluate(node.operand))
    else:
        raise ValueError("Only numbers, + - * / % and parentheses are allowed.")
    if not math.isfinite(result) or abs(result) > LIMIT:
        raise ValueError("Number out of range.")
    return result


def calculate(expression: str) -> float:
    if len(expression) > 200:
        raise ValueError("Expression is too long.")
    try:
        return _evaluate(ast.parse(expression, mode="eval").body)
    except SyntaxError as exc:
        raise ValueError("Invalid expression.") from exc
    except ZeroDivisionError as exc:
        raise ValueError("Division by zero.") from exc


def downtime_cost(hours: float, cost_per_hour: float) -> float:
    if not (math.isfinite(hours) and math.isfinite(cost_per_hour)):
        raise ValueError("Inputs must be finite numbers.")
    if hours < 0 or cost_per_hour < 0:
        raise ValueError("Hours and cost per hour cannot be negative.")
    return hours * cost_per_hour
