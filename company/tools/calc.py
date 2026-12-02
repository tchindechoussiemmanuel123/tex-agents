#!/usr/bin/env python3
"""Safe calculator for the Finance agent: arithmetic only, no names, no imports.
Usage: python3 company/tools/calc.py "5000000 / (150 * 573.64)"
"""
import ast
import operator
import sys

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos, ast.FloorDiv: operator.floordiv,
}


def ev(node):
    if isinstance(node, ast.Expression):
        return ev(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        if isinstance(node.op, ast.Pow) and abs(ev(node.right)) > 100:
            raise ValueError("exponent too large")
        return OPS[type(node.op)](ev(node.left), ev(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](ev(node.operand))
    raise ValueError("only numbers and + - * / ** % // ( ) are allowed")


if __name__ == "__main__":
    expr = " ".join(sys.argv[1:]).replace(",", "").replace("%", "/100")
    if len(expr) > 300:
        sys.exit("expression too long")
    result = ev(ast.parse(expr, mode="eval"))
    print(f"{expr} = {result:,.4f}".rstrip("0").rstrip("."))
