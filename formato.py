# formato.py
# Scrive formule e insiemi "come sul quaderno", con i simboli matematici.

from sympy import Interval, Union, FiniteSet, S, oo


def scrivi(espressione):
    """Trasforma una formula di Python in una più leggibile:
    ** diventa ^, oo diventa ∞, log diventa ln, exp(...) diventa e^(...)."""
    testo = str(espressione)
    testo = testo.replace("**", "^").replace("exp", "e^").replace("log", "ln").replace("sqrt", "√")
    testo = testo.replace("-oo", "-∞").replace("oo", "+∞")
    testo = testo.replace("E", "e").replace("*", "·")
    return testo


def _numero(valore):
    if valore == oo:
        return "+∞"
    if valore == -oo:
        return "-∞"
    return scrivi(valore)


def _disequazione(i):
    """Scrive un intervallo come disequazione, es. (2, +∞) diventa x > 2."""
    a, b = i.start, i.end
    if a == -oo:
        return f"x {'<' if i.right_open else '≤'} {_numero(b)}"
    if b == oo:
        return f"x {'>' if i.left_open else '≥'} {_numero(a)}"
    return (f"{_numero(a)} {'<' if i.left_open else '≤'} x "
            f"{'<' if i.right_open else '≤'} {_numero(b)}")


def scrivi_insieme(insieme):
    """Scrive un insieme di numeri con i simboli, es. x ≠ 2  oppure  x < -1 ∨ x > 1."""
    if insieme is None:
        return "non calcolabile in modo esatto"
    if insieme == S.EmptySet:
        return "∄ x (mai)"
    if insieme == S.Reals:
        return "∀ x ∈ ℝ"
    # Caso "tutti i reali tranne alcuni punti": si scrive x ≠ ...
    esclusi = S.Reals - insieme
    if isinstance(esclusi, FiniteSet):
        return " ∧ ".join(f"x ≠ {_numero(v)}" for v in sorted(esclusi, key=float))
    if isinstance(insieme, Interval):
        return _disequazione(insieme)
    if isinstance(insieme, FiniteSet):
        return " ∨ ".join(f"x = {_numero(v)}" for v in sorted(insieme, key=float))
    if isinstance(insieme, Union):
        pezzi = sorted(insieme.args, key=lambda p: float(p.inf))
        return "  ∨  ".join(scrivi_insieme(p) for p in pezzi)
    return scrivi(insieme)


def scrivi_punto(px, py):
    return f"({_numero(px)}, {_numero(py)})"