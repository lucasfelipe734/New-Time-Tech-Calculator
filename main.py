"""Calculadora de operações básicas e conversões entre bases numéricas."""

import ast
import math
import operator
import subprocess
import sys
from pathlib import Path
import tkinter as tk


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _calculate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _UNARY_OPERATORS[type(node.op)](_calculate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left, right = _calculate(node.left), _calculate(node.right)
        result = _BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError("Resultado fora do limite")
        return result
    raise ValueError("Use apenas números, parênteses e operações básicas")


def calculate(expression):
    if not expression.strip() or len(expression) > 100:
        raise ValueError("Digite uma expressão válida")
    return _calculate(ast.parse(expression, mode="eval").body)


def decimal_to_base(value, base):
    converters = {2: bin, 8: oct, 16: hex}
    sign = "-" if value < 0 else ""
    return sign + converters[base](abs(value))[2:]


def show_result(value):
    entry.delete(0, tk.END)
    entry.insert(tk.END, str(value))


def evaluate_entry():
    try:
        show_result(calculate(entry.get()))
    except (ValueError, SyntaxError, ArithmeticError, OverflowError):
        show_result("Entrada inválida")


def on_click(event):
    label = event.widget.cget("text")
    if label == "=":
        evaluate_entry()
    elif label == "Del":
        entry.delete(0, tk.END)
    elif label in ("Dec > Bin", "Dec > Hex", "Dec > Octal"):
        try:
            number = int(entry.get().strip())
            base = {"Dec > Bin": 2, "Dec > Octal": 8, "Dec > Hex": 16}[label]
            show_result(decimal_to_base(number, base))
        except ValueError:
            show_result("Digite um inteiro decimal")
    elif label == "Bin/Hex/Oct > Dec":
        script = Path(__file__).with_name("calculadora2.py")
        subprocess.Popen([sys.executable, str(script)])
    else:
        entry.insert(tk.END, label)


root = tk.Tk()
root.title("Calculadora e conversor")
root.resizable(False, False)

entry = tk.Entry(root, width=30, borderwidth=5, font=("Arial", 16), justify="right")
entry.grid(row=0, column=0, columnspan=4, padx=10, pady=10)

buttons = [
    "7", "8", "9", "/",
    "4", "5", "6", "*",
    "1", "2", "3", "-",
    "Del", "0", "=", "+",
    "Dec > Bin", "Dec > Hex", "Dec > Octal", "Bin/Hex/Oct > Dec",
]

for index, button_text in enumerate(buttons):
    row, column = divmod(index, 4)
    button = tk.Button(root, text=button_text, padx=12, pady=10)
    button.grid(row=row + 1, column=column, padx=4, pady=4, sticky="nsew")
    button.bind("<Button-1>", on_click)

root.bind("<Return>", lambda _event: evaluate_entry())
root.mainloop()
