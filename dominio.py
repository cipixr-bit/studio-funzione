# dominio.py
# Passo 1 e 2: dominio e simmetrie.

from sympy import S, simplify
from sympy.calculus.util import continuous_domain
from funzione import x


def calcola_dominio(f):
    """Insieme dei numeri reali in cui la funzione esiste.
    Python controlla da solo denominatori, radici e logaritmi."""
    return continuous_domain(f, x, S.Reals)


def calcola_simmetria(f):
    """Pari se f(-x) = f(x), dispari se f(-x) = -f(x)."""
    f_meno_x = f.subs(x, -x)
    if simplify(f_meno_x - f) == 0:
        return "pari (simmetrica rispetto all'asse y)"
    if simplify(f_meno_x + f) == 0:
        return "dispari (simmetrica rispetto all'origine)"
    return "né pari né dispari"


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione

    esempi = ["(x^2-1)/(x-2)", "sqrt(x-3)", "ln(x^2-4)", "x^3-3x", "1/(x^2-9)"]
    for testo in esempi:
        f = leggi_funzione(testo)
        print(f"f(x) = {testo}")
        print("   dominio:  ", calcola_dominio(f))
        print("   simmetria:", calcola_simmetria(f))