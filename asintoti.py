# asintoti.py
# Passo 5: limiti e asintoti verticali, orizzontali e obliqui.

from sympy import limit, oo, simplify, Interval, Rational, S
from funzione import x


def _limite(f, punto, lato="+-"):
    """Calcola un limite; se Python non ci riesce restituisce None."""
    try:
        return limit(f, x, punto, lato)
    except Exception:
        return None


def _infinito(valore):
    return valore is not None and valore.is_infinite


def _finito(valore):
    return valore is not None and valore.is_finite and valore.is_real


def asintoti_verticali(f, dominio):
    """Rette x = a, dove a è un estremo del dominio e il limite è infinito.
    Restituisce una lista di (a, limite da sinistra, limite da destra)."""
    risultati = []
    for a in sorted(dominio.boundary, key=float):
        if a.is_infinite:
            continue
        # Il limite si calcola solo dai lati in cui la funzione esiste
        vicino = Rational(1, 1000)
        sinistra = _limite(f, a, "-") if dominio.intersect(Interval.open(a - vicino, a)) != S.EmptySet else None
        destra = _limite(f, a, "+") if dominio.intersect(Interval.open(a, a + vicino)) != S.EmptySet else None
        if _infinito(sinistra) or _infinito(destra):
            risultati.append((a, sinistra, destra))
    return risultati


def asintoti_orizzontali_obliqui(f, dominio):
    """Studia cosa succede per x -> +∞ e x -> -∞.
    Restituisce una lista di (direzione, tipo, retta, limite):
    tipo è "orizzontale", "obliquo" oppure "nessuno"."""
    risultati = []
    for direzione in [oo, -oo]:
        # Se il dominio non arriva fino a quell'infinito, si salta
        if (direzione == oo and dominio.sup != oo) or (direzione == -oo and dominio.inf != -oo):
            continue
        L = _limite(f, direzione)
        if _finito(L):
            risultati.append((direzione, "orizzontale", L, L))
            continue
        if _infinito(L):
            m = _limite(f / x, direzione)
            if _finito(m) and m != 0:
                q = _limite(simplify(f - m * x), direzione)
                if _finito(q):
                    risultati.append((direzione, "obliquo", m * x + q, L))
                    continue
        risultati.append((direzione, "nessuno", None, L))
    return risultati


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione
    from dominio import calcola_dominio
    from formato import scrivi, scrivi_insieme

    esempi = ["(x^2-1)/(x-2)", "x/(x^2+1)", "ln(x)", "e^x/x", "x^3-3x", "sqrt(x^2-4)"]
    for testo in esempi:
        f = leggi_funzione(testo)
        dominio = calcola_dominio(f)
        print(f"f(x) = {scrivi(f)}")
        print("   dominio:", scrivi_insieme(dominio))

        verticali = asintoti_verticali(f, dominio)
        if not verticali:
            print("   asintoti verticali: nessuno")
        for a, sinistra, destra in verticali:
            print(f"   asintoto verticale x = {scrivi(a)}")
            if sinistra is not None:
                print(f"      lim x→{scrivi(a)}⁻ f(x) = {scrivi(sinistra)}")
            if destra is not None:
                print(f"      lim x→{scrivi(a)}⁺ f(x) = {scrivi(destra)}")

        for direzione, tipo, retta, L in asintoti_orizzontali_obliqui(f, dominio):
            verso = "+∞" if direzione > 0 else "-∞"
            print(f"   lim x→{verso} f(x) = {scrivi(L)}", end="   →  ")
            if tipo == "nessuno":
                print("nessun asintoto")
            else:
                print(f"asintoto {tipo} y = {scrivi(retta)}")