# intersezioni.py
# Passo 3: dove la curva incontra gli assi.

from sympy import solveset, simplify, FiniteSet, S
from funzione import x


def intersezioni_asse_x(f, dominio):
    """Risolve f(x) = 0. Restituisce una lista di punti (x, 0),
    oppure None se Python non riesce a risolvere in modo esatto."""
    soluzioni = solveset(f, x, dominio)
    if soluzioni == S.EmptySet:
        return []
    if not isinstance(soluzioni, FiniteSet):
        return None
    return [(s, 0) for s in sorted(soluzioni, key=float)]


def intersezione_asse_y(f, dominio):
    """Calcola f(0), solo se 0 fa parte del dominio."""
    if 0 not in dominio:
        return None
    return (0, simplify(f.subs(x, 0)))


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione
    from dominio import calcola_dominio
    from formato import scrivi, scrivi_insieme, scrivi_punto

    esempi = ["(x^2-1)/(x-2)", "x^3-3x", "ln(x)", "e^x", "(x^2+1)/x"]
    for testo in esempi:
        f = leggi_funzione(testo)
        dominio = calcola_dominio(f)
        print(f"f(x) = {scrivi(f)}")
        print("   dominio:", scrivi_insieme(dominio))

        zeri = intersezioni_asse_x(f, dominio)
        if zeri is None:
            print("   asse x: non calcolabile in modo esatto")
        elif not zeri:
            print("   asse x: nessuna intersezione")
        else:
            print("   asse x:", ", ".join(scrivi_punto(px, py) for px, py in zeri))

        asse_y = intersezione_asse_y(f, dominio)
        if asse_y is None:
            print("   asse y: nessuna intersezione (0 non è nel dominio)")
        else:
            print("   asse y:", scrivi_punto(*asse_y))