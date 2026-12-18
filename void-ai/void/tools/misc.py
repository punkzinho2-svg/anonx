# -*- coding: utf-8 -*-
"""Calculadora segura (AST) e data/hora."""
import ast
import datetime
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
       ast.Mod: operator.mod, ast.Pow: operator.pow,
       ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError("expressão não permitida (use números e operadores matemáticos)")


def calcular(expressao):
    expr = (expressao or "").strip()
    if not expr:
        return "Informe a expressão. Ex.: calcular 12*(3+4)/2"
    try:
        value = _eval(ast.parse(expr, mode="eval"))
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return f"{expr} = {value}"
    except SyntaxError:
        return "Expressão com sintaxe inválida."
    except ZeroDivisionError:
        return "Não existe divisão por zero."
    except (ValueError, OverflowError) as e:
        return str(e) or "Expressão inválida."


def agora():
    now = datetime.datetime.now()
    days = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
            "sexta-feira", "sábado", "domingo"]
    return f"Hoje é {days[now.weekday()]}, {now.strftime('%d/%m/%Y')} e são {now.strftime('%H:%M')}."
