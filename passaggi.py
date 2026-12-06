# passaggi.py
# I passaggi "da quaderno" che portano ai risultati:
# soluzione delle singole condizioni del dominio, schema dei segni,
# regole di derivazione e forma dei limiti.

from sympy import (
    S, oo, fraction, together, factor, factor_list, solveset, diff, simplify,
    Pow, log, FiniteSet, Mul, limit, degree, Poly,
)
from sympy.solvers.inequalities import solve_univariate_inequality
from funzione import x


# ---------------------------------------------------------------
# Dominio: ogni condizione risolta da sola, poi si intersecano
# ---------------------------------------------------------------

def condizioni_dominio(f):
    """Lista di (spiegazione, condizione, soluzione della condizione)."""
    risultati = []
    denominatore = fraction(together(f))[1]
    if not denominatore.is_number:
        zeri = solveset(denominatore, x, S.Reals)
        risultati.append(("il denominatore deve essere diverso da zero",
                          ("≠", denominatore), S.Reals - zeri))
    for potenza in f.atoms(Pow):
        esponente = potenza.exp
        if esponente.is_Rational and esponente.q % 2 == 0:
            soluzione = solve_univariate_inequality(potenza.base >= 0, x, relational=False)
            risultati.append(("il radicando di una radice di indice pari deve essere ≥ 0",
                              ("≥", potenza.base), soluzione))
    for logaritmo in f.atoms(log):
        argomento = logaritmo.args[0]
        soluzione = solve_univariate_inequality(argomento > 0, x, relational=False)
        risultati.append(("l'argomento del logaritmo deve essere > 0",
                          (">", argomento), soluzione))
    return risultati


# ---------------------------------------------------------------
# Numeratore e denominatore
# ---------------------------------------------------------------

def numeratore_denominatore(espressione):
    """Scompone in numeratore e denominatore, già fattorizzati."""
    num, den = fraction(factor(together(espressione)))
    return num, den


# ---------------------------------------------------------------
# Schema dei segni
# ---------------------------------------------------------------

def _fattori(parte):
    """Divide un'espressione nei suoi fattori, es. (x-1)(x+1) -> [x-1, x+1]."""
    try:
        costante, lista = factor_list(parte, x)
    except Exception:
        return [parte] if not parte.is_number else []
    fattori = [fattore**molteplicita for fattore, molteplicita in lista]
    if costante.is_number and costante < 0:
        fattori.insert(0, costante)
    return fattori


def _segno(valore):
    valore = valore.evalf()
    if not valore.is_real:
        return None
    return "+" if valore > 0 else "−" if valore < 0 else "0"


def schema_dei_segni(espressione, dominio):
    """Costruisce lo schema dei segni, come sul quaderno.
    Restituisce (intervalli, righe) oppure None se non si riesce.
    intervalli: lista di coppie (inizio, fine)
    righe: lista di (nome riga, lista di segni "+", "−" oppure "∄")."""
    num, den = numeratore_denominatore(espressione)
    righe_fattori = [("N", fattore) for fattore in _fattori(num)]
    righe_fattori += [("D", fattore) for fattore in _fattori(den)]

    # Punti in cui qualche fattore si annulla, più gli estremi del dominio
    punti = set()
    for _, fattore in righe_fattori:
        if fattore.is_number:
            continue
        zeri = solveset(fattore, x, S.Reals)
        if zeri == S.EmptySet:
            continue
        if not isinstance(zeri, FiniteSet):
            return None
        punti |= set(zeri)
    punti |= {p for p in dominio.boundary if p.is_finite}
    punti = sorted(punti, key=float)

    # Intervalli tra un punto e il successivo, e un punto di prova in ognuno
    estremi = [-oo] + punti + [oo]
    intervalli, prove = [], []
    for sinistra, destra in zip(estremi[:-1], estremi[1:]):
        if sinistra == -oo and destra == oo:
            prova = 0
        elif sinistra == -oo:
            prova = destra - 1
        elif destra == oo:
            prova = sinistra + 1
        else:
            prova = (sinistra + destra) / 2
        intervalli.append((sinistra, destra))
        prove.append(prova)

    righe = []
    for _, fattore in righe_fattori:
        righe.append((fattore, [_segno(fattore.subs(x, p)) or "∄" for p in prove]))

    finale = []
    for p in prove:
        if p not in dominio:
            finale.append("∄")
        else:
            finale.append(_segno(espressione.subs(x, p)) or "∄")
    righe.append(("risultato", finale))
    return intervalli, righe


# ---------------------------------------------------------------
# Intersezione con l'asse x: si annulla il numeratore
# ---------------------------------------------------------------

def zeri_numeratore(f, dominio):
    """Soluzioni di N(x) = 0, divise in accettabili e non accettabili."""
    num, _ = numeratore_denominatore(f)
    if num.is_number:
        return num, [], []
    soluzioni = solveset(num, x, S.Reals)
    if not isinstance(soluzioni, FiniteSet):
        return num, None, None
    buone = [s for s in sorted(soluzioni, key=float) if s in dominio]
    scartate = [s for s in sorted(soluzioni, key=float) if s not in dominio]
    return num, buone, scartate


# ---------------------------------------------------------------
# Limiti: la forma che si ottiene sostituendo
# ---------------------------------------------------------------

def forma_limite_punto(f, a):
    """Descrive cosa succede sostituendo x = a, es. "forma k/0"."""
    num, den = fraction(together(f))
    try:
        valore_num = simplify(num.subs(x, a))
        valore_den = simplify(den.subs(x, a))
    except Exception:
        return None
    if valore_den == 0 and valore_num.is_number and valore_num.is_finite and valore_num != 0:
        return (f"sostituendo x = {a} il numeratore vale {valore_num} e il denominatore vale 0: "
                f"forma k/0, quindi il limite è infinito (il segno dipende dal lato)")
    if valore_den == 0 and valore_num == 0:
        return f"sostituendo x = {a} si ottiene la forma indeterminata 0/0"
    return None


def forma_limite_infinito(f):
    """Per le funzioni razionali confronta i gradi di numeratore e denominatore."""
    num, den = fraction(together(f))
    try:
        grado_num = Poly(num, x).degree()
        grado_den = Poly(den, x).degree()
    except Exception:
        return None
    if den.is_number:
        return f"è un polinomio di grado {grado_num}: all'infinito tende a ±∞"
    testo = f"grado del numeratore = {grado_num}, grado del denominatore = {grado_den}: "
    if grado_num < grado_den:
        return testo + "il denominatore cresce più in fretta, il limite è 0"
    if grado_num == grado_den:
        return testo + "gradi uguali, il limite è il rapporto dei coefficienti di grado massimo"
    if grado_num == grado_den + 1:
        return testo + "il numeratore supera di 1 il denominatore: il limite è infinito e c'è un asintoto obliquo"
    return testo + "il numeratore supera di più di 1 il denominatore: limite infinito, niente asintoto obliquo"


# ---------------------------------------------------------------
# Derivata: quale regola si usa
# ---------------------------------------------------------------

def regola_derivata(f):
    """Restituisce (nome della regola, lista di passaggi (nome, formula))."""
    num, den = fraction(together(f))
    if not den.is_number:
        derivata_num, derivata_den = diff(num, x), diff(den, x)
        return ("regola del quoziente:  (N/D)' = (N'·D − N·D') / D²", [
            ("N(x)", num), ("D(x)", den),
            ("N'(x)", derivata_num), ("D'(x)", derivata_den),
            ("f'(x)", (derivata_num * den - num * derivata_den) / den**2),
        ])
    if isinstance(f, Mul):
        parti = [p for p in f.args if not p.is_number]
        if len(parti) == 2:
            u, v = parti
            costante = Mul(*[p for p in f.args if p.is_number])
            return ("regola del prodotto:  (u·v)' = u'·v + u·v'", [
                ("u(x)", u), ("v(x)", v),
                ("u'(x)", diff(u, x)), ("v'(x)", diff(v, x)),
                ("f'(x)", costante * (diff(u, x) * v + u * diff(v, x))),
            ])
    # Funzione composta, es. sqrt(x^2-4) oppure ln(x^2-4)
    interna = None
    if isinstance(f, Pow) and not f.exp.is_Integer and f.base != x:
        interna = f.base
    elif isinstance(f, log) and f.args[0] != x:
        interna = f.args[0]
    if interna is not None:
        return ("regola della funzione composta:  [g(h(x))]' = g'(h(x))·h'(x)", [
            ("h(x)", interna), ("h'(x)", diff(interna, x)),
            ("f'(x)", diff(f, x)),
        ])
    return ("derivate fondamentali, termine per termine", [("f'(x)", diff(f, x))])


# ---------------------------------------------------------------
# Segno dei singoli fattori: ogni fattore > 0 risolto da solo
# ---------------------------------------------------------------

def segno_fattori(espressione):
    """Lista di (fattore, dove il fattore è positivo)."""
    num, den = numeratore_denominatore(espressione)
    risultati = []
    for fattore in _fattori(num) + _fattori(den):
        if fattore.is_number:
            continue
        try:
            positivo = solve_univariate_inequality(fattore > 0, x, relational=False)
        except Exception:
            positivo = None
        risultati.append((fattore, positivo))
    return risultati


# ---------------------------------------------------------------
# Equazioni: come si risolve N(x) = 0
# ---------------------------------------------------------------

def passaggi_equazione(espressione):
    """Passaggi per risolvere espressione = 0.
    Restituisce lista di (tipo, contenuto):
      ("eq", formula da scrivere = 0)
      ("delta", (a, b, c, delta)) per le equazioni di secondo grado
      ("fattori", lista di fattori) se l'equazione si scompone."""
    from sympy import expand
    passi = []
    sviluppata = expand(espressione)
    try:
        polinomio = Poly(sviluppata, x)
        grado = polinomio.degree()
    except Exception:
        grado = None
    if grado == 2:
        a, b, c = polinomio.all_coeffs()
        passi.append(("eq", sviluppata))
        passi.append(("delta", (a, b, c, b**2 - 4 * a * c)))
        return passi
    fattori = [f for f in _fattori(espressione) if not f.is_number]
    passi.append(("eq", espressione))
    if len(fattori) > 1:
        passi.append(("fattori", fattori))
    return passi


# ---------------------------------------------------------------
# Limiti all'infinito: i passaggi
# ---------------------------------------------------------------

def termini_grado_massimo(f):
    """Per una funzione razionale: rapporto dei termini di grado massimo,
    es. (x^2-1)/(x-2) -> x^2/x. Restituisce (numeratore, denominatore) o None."""
    num, den = fraction(together(f))
    try:
        pn, pd = Poly(num, x), Poly(den, x)
    except Exception:
        return None
    if den.is_number:
        return None
    return pn.LC() * x**pn.degree(), pd.LC() * x**pd.degree()


def passaggi_obliquo(f, m):
    """Le funzioni dentro i limiti di m e q, già semplificate."""
    from sympy import cancel
    return cancel(together(f / x)), cancel(together(f - m * x))


# ---------------------------------------------------------------
# Derivata: numeratore sviluppato
# ---------------------------------------------------------------

def numeratore_sviluppato(passi):
    """Per la regola del quoziente: N'·D − N·D' sviluppato e ridotto."""
    from sympy import expand
    valori = dict(passi)
    if "N(x)" not in valori:
        return None
    return expand(valori["N'(x)"] * valori["D(x)"] - valori["N(x)"] * valori["D'(x)"])
