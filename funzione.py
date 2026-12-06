# funzione.py
# Trasforma il testo scritto dall'utente (es. "x^2 - 4") in una funzione
# che Python sa studiare.

from sympy import symbols, E, log, sqrt, pi
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

# La variabile x: diciamo a Python che è un numero reale
x = symbols("x", real=True)

# Regole di lettura: "^" vale come potenza, "2x" vale come "2*x"
REGOLE = standard_transformations + (implicit_multiplication_application, convert_xor)

# Parole che l'utente può usare quando scrive la funzione
PAROLE = {"x": x, "e": E, "ln": log, "log": log, "sqrt": sqrt, "pi": pi}


def leggi_funzione(testo):
    """Riceve un testo, es. "(x^2-1)/(x-2)", e restituisce la funzione."""
    return parse_expr(testo, local_dict=PAROLE, transformations=REGOLE)