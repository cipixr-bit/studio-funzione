# segno.py
# Passo 4: dove la funzione è positiva e dove è negativa.

from sympy.solvers.inequalities import solve_univariate_inequality
from funzione import x


def studia_segno(f, dominio):
    """Restituisce due insiemi: dove f > 0 e dove f < 0."""
    try:
        positiva = solve_univariate_inequality(f > 0, x, relational=False, domain=dominio)
        negativa = solve_univariate_inequality(f < 0, x, relational=False, domain=dominio)
        return positiva, negativa
    except Exception:
        return None, None


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione
    from dominio import calcola_dominio
    from formato import scrivi, scrivi_insieme

    esempi = ["(x^2-1)/(x-2)", "x^3-3x", "ln(x)", "sqrt(4-x^2)", "1/(x^2-9)"]
    for testo in esempi:
        f = leggi_funzione(testo)
        dominio = calcola_dominio(f)
        positiva, negativa = studia_segno(f, dominio)
        print(f"f(x) = {scrivi(f)}")
        print("   dominio: ", scrivi_insieme(dominio))
        print("   f(x) > 0:", scrivi_insieme(positiva))
        print("   f(x) < 0:", scrivi_insieme(negativa))