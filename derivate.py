# derivate.py
# Passi 6 e 7: derivata prima (crescenza, massimi, minimi)
# e derivata seconda (concavità, flessi).

from sympy import diff, simplify, factor, cancel, solveset, FiniteSet, Rational, S
from sympy.solvers.inequalities import solve_univariate_inequality
from funzione import x


def _semplifica(espressione):
    """Riduce la formula alla forma più ordinata possibile."""
    return simplify(factor(cancel(espressione)))


def derivata_prima(f):
    return _semplifica(diff(f, x))


def derivata_seconda(f):
    return _semplifica(diff(f, x, 2))


def _dove_positiva(g, dominio):
    try:
        return solve_univariate_inequality(g > 0, x, relational=False, domain=dominio)
    except Exception:
        return None


def _dove_negativa(g, dominio):
    try:
        return solve_univariate_inequality(g < 0, x, relational=False, domain=dominio)
    except Exception:
        return None


def _segno_vicino(g, punto, lato):
    """Segno di g appena a sinistra (lato=-1) o a destra (lato=+1) del punto."""
    valore = g.subs(x, punto + lato * Rational(1, 1000)).evalf()
    if not valore.is_real:
        return 0
    return 1 if valore > 0 else -1 if valore < 0 else 0


def monotonia(f, dominio):
    """Restituisce (dove cresce, dove decresce)."""
    f1 = derivata_prima(f)
    return _dove_positiva(f1, dominio), _dove_negativa(f1, dominio)


def massimi_minimi(f, dominio):
    """Punti dove f'(x) = 0, classificati guardando il segno di f' intorno."""
    f1 = derivata_prima(f)
    candidati = solveset(f1, x, dominio)
    if candidati == S.EmptySet:
        return []
    if not isinstance(candidati, FiniteSet):
        return None
    risultati = []
    for p in sorted(candidati, key=float):
        prima = _segno_vicino(f1, p, -1)
        dopo = _segno_vicino(f1, p, +1)
        if prima > 0 and dopo < 0:
            tipo = "massimo"
        elif prima < 0 and dopo > 0:
            tipo = "minimo"
        else:
            tipo = "flesso a tangente orizzontale"
        risultati.append((tipo, p, simplify(f.subs(x, p))))
    return risultati


def concavita(f, dominio):
    """Restituisce (concava verso l'alto, concava verso il basso)."""
    f2 = derivata_seconda(f)
    return _dove_positiva(f2, dominio), _dove_negativa(f2, dominio)


def flessi(f, dominio):
    """Punti dove f''(x) = 0 e f'' cambia segno."""
    f2 = derivata_seconda(f)
    candidati = solveset(f2, x, dominio)
    if candidati == S.EmptySet:
        return []
    if not isinstance(candidati, FiniteSet):
        return None
    risultati = []
    for p in sorted(candidati, key=float):
        if _segno_vicino(f2, p, -1) * _segno_vicino(f2, p, +1) < 0:
            risultati.append((p, simplify(f.subs(x, p))))
    return risultati


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione
    from dominio import calcola_dominio
    from formato import scrivi, scrivi_insieme, scrivi_punto

    esempi = ["x^3-3x", "(x^2-1)/(x-2)", "x/(x^2+1)", "ln(x)/x", "x^4-2x^2"]
    for testo in esempi:
        f = leggi_funzione(testo)
        dominio = calcola_dominio(f)
        print(f"f(x) = {scrivi(f)}")

        # Derivata prima
        print("   f'(x) =", scrivi(derivata_prima(f)))
        cresce, decresce = monotonia(f, dominio)
        print("      crescente per:  ", scrivi_insieme(cresce))
        print("      decrescente per:", scrivi_insieme(decresce))
        estremi = massimi_minimi(f, dominio)
        if estremi is None:
            print("      massimi e minimi: non calcolabili in modo esatto")
        elif not estremi:
            print("      massimi e minimi: nessuno")
        for tipo, px, py in estremi or []:
            print(f"      {tipo} in {scrivi_punto(px, py)}")

        # Derivata seconda
        print("   f''(x) =", scrivi(derivata_seconda(f)))
        verso_alto, verso_basso = concavita(f, dominio)
        print("      concava verso l'alto per: ", scrivi_insieme(verso_alto))
        print("      concava verso il basso per:", scrivi_insieme(verso_basso))
        punti_flesso = flessi(f, dominio)
        if punti_flesso is None:
            print("      flessi: non calcolabili in modo esatto")
        elif not punti_flesso:
            print("      flessi: nessuno")
        for px, py in punti_flesso or []:
            print(f"      flesso in {scrivi_punto(px, py)}")