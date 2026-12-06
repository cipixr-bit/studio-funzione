# app.py
# Interfaccia grafica dello studio di funzione, fatta con Streamlit.
# Si avvia dal terminale con:   uv run streamlit run app.py
#
# Questo file NON fa calcoli nuovi: usa le funzioni dei file
# dominio.py, intersezioni.py, segno.py, asintoti.py, derivate.py, grafico.py
# e passaggi.py, e mostra risultati e passaggi in una pagina web.

import streamlit as st
from sympy import latex, simplify, S, oo, Interval, Union, FiniteSet

from funzione import leggi_funzione, x
from formato import scrivi
from dominio import calcola_dominio, calcola_simmetria
from intersezioni import intersezioni_asse_x, intersezione_asse_y
from segno import studia_segno
from asintoti import asintoti_verticali, asintoti_orizzontali_obliqui
from derivate import (
    derivata_prima, derivata_seconda, monotonia,
    massimi_minimi, concavita, flessi,
)
from grafico import disegna_grafico
from passaggi import (
    condizioni_dominio, numeratore_denominatore, schema_dei_segni,
    zeri_numeratore, forma_limite_punto, forma_limite_infinito, regola_derivata,
    segno_fattori, passaggi_equazione, termini_grado_massimo, passaggi_obliquo,
    numeratore_sviluppato,
)


# ---------------------------------------------------------------
# Strumenti per scrivere le formule "come sul libro" (in LaTeX)
# ---------------------------------------------------------------

def tex(espressione):
    """Formula scritta in modo matematico (ln invece di log)."""
    return latex(espressione, ln_notation=True)


def tex_numero(valore):
    if valore == oo:
        return r"+\infty"
    if valore == -oo:
        return r"-\infty"
    return tex(valore)


def tex_punto(px, py):
    return rf"\left({tex_numero(px)},\ {tex_numero(py)}\right)"


def tex_intervallo(i):
    """Un intervallo scritto come disequazione, es. x > 2."""
    a, b = i.start, i.end
    minore_sx = "<" if i.left_open else r"\le"
    minore_dx = "<" if i.right_open else r"\le"
    if a == -oo:
        return rf"x {minore_dx} {tex_numero(b)}"
    if b == oo:
        return rf"x {'>' if i.left_open else r'\ge'} {tex_numero(a)}"
    return rf"{tex_numero(a)} {minore_sx} x {minore_dx} {tex_numero(b)}"


def tex_insieme(insieme):
    """Un insieme di numeri scritto con i simboli: x ≠ 2,  x < -1 ∨ x > 1 ..."""
    if insieme is None:
        return r"\text{non calcolabile in modo esatto}"
    if insieme == S.EmptySet:
        return r"\nexists\, x"
    if insieme == S.Reals:
        return r"\forall x \in \mathbb{R}"
    esclusi = S.Reals - insieme
    if isinstance(esclusi, FiniteSet):
        return r" \;\wedge\; ".join(rf"x \neq {tex_numero(v)}" for v in sorted(esclusi, key=float))
    if isinstance(insieme, Interval):
        return tex_intervallo(insieme)
    if isinstance(insieme, FiniteSet):
        return r" \;\vee\; ".join(rf"x = {tex_numero(v)}" for v in sorted(insieme, key=float))
    if isinstance(insieme, Union):
        pezzi = sorted(insieme.args, key=lambda p: float(p.inf))
        return r" \;\vee\; ".join(tex_insieme(p) for p in pezzi)
    return tex(insieme)


def tex_colonna(sinistra, destra):
    """Intestazione di una colonna dello schema dei segni, es. -1 < x < 1."""
    if sinistra == -oo and destra == oo:
        return r"\forall x"
    if sinistra == -oo:
        return rf"x < {tex(destra)}"
    if destra == oo:
        return rf"x > {tex(sinistra)}"
    return rf"{tex(sinistra)} < x < {tex(destra)}"


SEGNI_TEX = {"+": r"\color{green}{+}", "−": r"\color{red}{-}", "∄": r"\nexists", "0": "0"}


def mostra_schema(espressione, dominio, nome, riga_extra=None):
    """Disegna lo schema dei segni, come alla lavagna.
    riga_extra: (nome riga, {"+": simbolo, "−": simbolo}) es. le frecce ↗ ↘."""
    schema = schema_dei_segni(espressione, dominio)
    if schema is None:
        st.caption("Lo schema dei segni non si può costruire in modo esatto per questa funzione.")
        return
    intervalli, righe = schema
    n = len(intervalli)
    linee = [r"\begin{array}{r|" + "c" * n + "}",
             " & " + " & ".join(rf"\scriptstyle {tex_colonna(a, b)}" for a, b in intervalli) + r" \\ \hline"]
    for etichetta, segni in righe:
        if etichetta == "risultato":
            linee.append(r"\hline")
            titolo = nome
        else:
            titolo = tex(etichetta)
        linee.append(titolo + " & " + " & ".join(SEGNI_TEX[s] for s in segni) + r" \\")
    if riga_extra is not None:
        nome_extra, simboli = riga_extra
        linee.append(nome_extra + " & " + " & ".join(simboli.get(s, SEGNI_TEX[s]) for s in righe[-1][1]) + r" \\")
    linee.append(r"\end{array}")
    st.latex("\n".join(linee))
    st.caption("Legenda: **+** positivo, **−** negativo, **∄** fuori dal dominio")


def mostra_segni_fattori(espressione):
    """Ogni fattore > 0 risolto da solo, prima dello schema dei segni."""
    fattori = segno_fattori(espressione)
    if not fattori:
        return
    st.write("Si pone **ogni fattore > 0**:")
    for fattore, positivo in fattori:
        st.latex(rf"{tex(fattore)} > 0 \quad \Rightarrow \quad {tex_insieme(positivo)}")


def mostra_passaggi(passaggi, derivata="f'(x)"):
    """Mostra i pezzi della regola di derivazione, poi la regola con i valori sostituiti.
    derivata: come si chiama il risultato, f'(x) oppure f''(x)."""
    valori = dict(passaggi)
    for nome, formula in passaggi:
        if nome != "f'(x)":
            st.latex(rf"{nome} = {tex(formula)}")
    if "N(x)" in valori:
        N, D, dN, dD = valori["N(x)"], valori["D(x)"], valori["N'(x)"], valori["D'(x)"]
        st.latex(rf"{derivata} = \frac{{\left({tex(dN)}\right)\left({tex(D)}\right) - "
                 rf"\left({tex(N)}\right)\left({tex(dD)}\right)}}{{\left({tex(D)}\right)^2}}")
        sviluppato = numeratore_sviluppato(passaggi)
        st.write("Si svolgono i prodotti al numeratore e si sommano i termini simili:")
        st.latex(rf"{derivata} = \frac{{{tex(sviluppato)}}}{{\left({tex(D)}\right)^2}}")
    elif "u(x)" in valori:
        u, v, du, dv = valori["u(x)"], valori["v(x)"], valori["u'(x)"], valori["v'(x)"]
        st.latex(rf"{derivata} = \left({tex(du)}\right)\left({tex(v)}\right) + "
                 rf"\left({tex(u)}\right)\left({tex(dv)}\right)")
    else:
        st.latex(rf"{derivata} = {tex(valori["f'(x)"])}")


def mostra_equazione(espressione):
    """Passaggi per risolvere espressione = 0 (Δ per il secondo grado)."""
    for tipo, contenuto in passaggi_equazione(espressione):
        if tipo == "eq":
            st.latex(rf"{tex(contenuto)} = 0")
        elif tipo == "delta":
            a, b, c, delta = contenuto
            st.write("È un'equazione di secondo grado: si calcola il **Δ**")
            st.latex(rf"a = {tex(a)},\quad b = {tex(b)},\quad c = {tex(c)}")
            st.latex(rf"\Delta = b^2 - 4ac = ({tex(b)})^2 - 4 \cdot ({tex(a)}) \cdot ({tex(c)}) = {tex(delta)}")
            if delta < 0:
                st.write("Δ < 0: l'equazione **non ha soluzioni reali**.")
            elif delta == 0:
                st.latex(rf"\Delta = 0 \Rightarrow x = -\frac{{b}}{{2a}} = {tex(simplify(-b / (2 * a)))}")
            else:
                x1, x2 = sorted([simplify((-b - delta**S.Half) / (2 * a)),
                                 simplify((-b + delta**S.Half) / (2 * a))], key=float)
                st.latex(rf"x_{{1,2}} = \frac{{-b \pm \sqrt{{\Delta}}}}{{2a}} = "
                         rf"\frac{{{tex(-b)} \pm \sqrt{{{tex(delta)}}}}}{{{tex(2 * a)}}}"
                         rf"\quad \Rightarrow \quad x_1 = {tex(x1)},\ x_2 = {tex(x2)}")
        elif tipo == "fattori":
            st.write("Si scompone in fattori e si pone **ogni fattore = 0** (legge di annullamento del prodotto):")
            st.latex(r"\quad ".join(rf"{tex(fattore)} = 0" for fattore in contenuto))


# ---------------------------------------------------------------
# La pagina
# ---------------------------------------------------------------

st.set_page_config(page_title="Studio di funzione", page_icon="📈", layout="centered")

st.title("📈 Studio di funzione")
st.write("Scrivi una funzione e il programma la studia passo per passo: "
         "dominio, simmetrie, intersezioni, segno, asintoti, derivate e grafico.")

# Barra laterale: come si scrivono le funzioni
with st.sidebar:
    st.header("Come scrivere la funzione")
    st.markdown(
        """
| Matematica | Scrivi |
|---|---|
| x² | `x^2` |
| √x | `sqrt(x)` |
| ln x | `ln(x)` |
| eˣ | `e^x` |
| 2x | `2x` oppure `2*x` |
| frazione | `(x+1)/(x-1)` |
"""
    )
    st.warning("Usa sempre le parentesi per numeratore e denominatore: "
               "`x+1/x-1` non è la stessa cosa di `(x+1)/(x-1)`.")
    st.header("Esempi da provare")
    st.markdown(
        "- `(x^2-1)/(x-2)`\n- `x^3-3x`\n- `x/(x^2+1)`\n"
        "- `ln(x)/x`\n- `e^x/x`\n- `sqrt(x^2-4)`\n- `x^4-2x^2`"
    )

# Casella dove lo studente scrive la funzione
with st.form("funzione"):
    testo = st.text_input("f(x) =", value="(x^2-1)/(x-2)")
    da, a = st.slider("Parte di asse x da disegnare nel grafico", -50, 50, (-10, 10))
    studia = st.form_submit_button("Studia la funzione", type="primary")

if not testo.strip():
    st.info("Scrivi una funzione nella casella qui sopra.")
    st.stop()

# Lettura della funzione
try:
    f = leggi_funzione(testo)
except Exception:
    st.error("Non riesco a leggere la funzione. Controlla di averla scritta bene "
             "(guarda la tabella nella barra a sinistra).")
    st.stop()

if f.free_symbols - {x}:
    st.error("La funzione deve contenere solo la variabile x.")
    st.stop()

st.latex(rf"f(x) = {tex(f)}")

with st.spinner("Sto studiando la funzione..."):
    dominio = calcola_dominio(f)
    zeri = intersezioni_asse_x(f, dominio)
    asse_y = intersezione_asse_y(f, dominio)
    positiva, negativa = studia_segno(f, dominio)
    verticali = asintoti_verticali(f, dominio)
    all_infinito = asintoti_orizzontali_obliqui(f, dominio)
    f1 = derivata_prima(f)
    cresce, decresce = monotonia(f, dominio)
    estremi = massimi_minimi(f, dominio)
    f2 = derivata_seconda(f)
    verso_alto, verso_basso = concavita(f, dominio)
    punti_flesso = flessi(f, dominio)

punti = []  # punti notevoli da disegnare nel grafico

# 1. Dominio
with st.container(border=True):
    st.subheader("1. Dominio")
    condizioni = condizioni_dominio(f)
    if not condizioni:
        st.write("Non ci sono denominatori con la x, radici di indice pari o logaritmi: "
                 "la funzione è definita per ogni numero reale.")
    else:
        st.write("Si impone ogni condizione e la si risolve:")
        for spiegazione, (simbolo, espressione), soluzione in condizioni:
            simbolo_tex = {"≠": r"\neq", "≥": r"\ge", ">": ">"}[simbolo]
            st.latex(rf"{tex(espressione)} {simbolo_tex} 0 \quad \Rightarrow \quad {tex_insieme(soluzione)}")
            st.caption(spiegazione)
        if len(condizioni) > 1:
            st.write("Il dominio è dato dai valori che rispettano **tutte** le condizioni insieme:")
    st.latex(rf"D:\ {tex_insieme(dominio)}")

# 2. Simmetrie
with st.container(border=True):
    st.subheader("2. Simmetrie")
    st.write("Si sostituisce −x al posto di x e si confronta con f(x) e con −f(x):")
    f_meno_x = simplify(f.subs(x, -x))
    st.latex(rf"f(-x) = {tex(f_meno_x)}")
    st.latex(rf"-f(x) = {tex(simplify(-f))}")
    st.write(f"La funzione è **{calcola_simmetria(f)}**.")

# 3. Intersezioni con gli assi
with st.container(border=True):
    st.subheader("3. Intersezioni con gli assi")
    st.write("**Asse x**: si risolve il sistema")
    st.latex(rf"\begin{{cases}} y = {tex(f)} \\ y = 0 \end{{cases}}"
             rf"\quad \Rightarrow \quad {tex(f)} = 0")
    num, buone, scartate = zeri_numeratore(f, dominio)
    _, den = numeratore_denominatore(f)
    if not den.is_number and not num.is_number:
        st.write("Una frazione vale zero quando si annulla il **numeratore**:")
    if not num.is_number:
        mostra_equazione(num)
    if buone:
        st.latex(r"\Rightarrow \quad " + r",\quad ".join(rf"x = {tex(s)}" for s in buone))
    if scartate:
        st.write("Soluzioni **non accettabili** perché fuori dal dominio:")
        st.latex(r",\quad ".join(rf"x = {tex(s)}" for s in scartate))
    if zeri is None:
        st.write("L'equazione non si risolve in modo esatto.")
    elif not zeri:
        st.write("L'equazione non ha soluzioni nel dominio: **nessuna intersezione** con l'asse x.")
    else:
        st.latex(r"\text{Punti: }\ " + r",\ ".join(tex_punto(px, py) for px, py in zeri))
        punti += [("zero", px, py) for px, py in zeri]
    st.write("**Asse y**: si sostituisce x = 0, cioè si calcola f(0)")
    if asse_y is None:
        st.write("x = 0 non appartiene al dominio: **nessuna intersezione** con l'asse y.")
    else:
        st.latex(rf"f(0) = {tex(asse_y[1])} \quad \Rightarrow \quad {tex_punto(*asse_y)}")
        punti.append(("asse y", *asse_y))

# 4. Segno
with st.container(border=True):
    st.subheader("4. Segno")
    st.write("Si studia la disequazione f(x) > 0:")
    st.latex(rf"{tex(f)} > 0")
    if not den.is_number:
        st.write("Si studia il segno di **numeratore** e **denominatore** separatamente "
                 "e si mettono insieme nello schema dei segni:")
    mostra_segni_fattori(f)
    mostra_schema(f, dominio, "f(x)")
    st.write("La funzione è **positiva** (sopra l'asse x) per:")
    st.latex(tex_insieme(positiva))
    st.write("ed è **negativa** (sotto l'asse x) per:")
    st.latex(tex_insieme(negativa))

# 5. Limiti e asintoti
with st.container(border=True):
    st.subheader("5. Limiti e asintoti")
    st.write("**Asintoti verticali**: si calcolano i limiti nei punti esclusi dal dominio")
    if not verticali:
        st.write("Nessun asintoto verticale.")
    for a_v, sinistra, destra in verticali:
        spiegazione = forma_limite_punto(f, a_v)
        if spiegazione:
            st.caption(spiegazione)
        if sinistra is not None:
            st.latex(rf"\lim_{{x \to {tex(a_v)}^-}} f(x) = {tex_numero(sinistra)}")
        if destra is not None:
            st.latex(rf"\lim_{{x \to {tex(a_v)}^+}} f(x) = {tex_numero(destra)}")
        st.write(f"→ il limite è infinito: asintoto verticale **x = {scrivi(a_v)}**")

    st.write("**Comportamento all'infinito**")
    spiegazione = forma_limite_infinito(f)
    if spiegazione and all_infinito:
        st.caption(spiegazione)
    if not all_infinito:
        st.write("Il dominio non arriva all'infinito: non si calcolano limiti a ±∞.")
    termini = termini_grado_massimo(f)
    for direzione, tipo, retta, L in all_infinito:
        verso = r"+\infty" if direzione > 0 else r"-\infty"
        if termini is not None:
            alto, basso = termini
            st.latex(rf"\lim_{{x \to {verso}}} {tex(f)} = "
                     rf"\lim_{{x \to {verso}}} \frac{{{tex(alto)}}}{{{tex(basso)}}} = "
                     rf"\lim_{{x \to {verso}}} {tex(simplify(alto / basso))} = {tex_numero(L)}")
            st.caption("All'infinito contano solo i termini di grado massimo di numeratore e denominatore.")
        else:
            st.latex(rf"\lim_{{x \to {verso}}} {tex(f)} = {tex_numero(L)}")
        if tipo == "orizzontale":
            st.write(f"→ il limite è finito: asintoto orizzontale **y = {scrivi(retta)}**")
        elif tipo == "obliquo":
            m, q = retta.coeff(x), retta.subs(x, 0)
            st.write("→ il limite è infinito, si cerca l'asintoto obliquo y = mx + q:")
            per_m, per_q = passaggi_obliquo(f, m)
            st.latex(rf"m = \lim_{{x \to {verso}}} \frac{{f(x)}}{{x}} = "
                     rf"\lim_{{x \to {verso}}} {tex(per_m)} = {tex(m)}")
            st.latex(rf"q = \lim_{{x \to {verso}}} \left[f(x) - {tex(m * x)}\right] = "
                     rf"\lim_{{x \to {verso}}} {tex(per_q)} = {tex(q)}")
            st.latex(rf"\text{{asintoto obliquo: }}\ y = {tex(retta)}")
        else:
            st.write("→ nessun asintoto da questa parte.")

# 6. Derivata prima
with st.container(border=True):
    st.subheader("6. Derivata prima: crescenza, massimi e minimi")
    regola, passi = regola_derivata(f)
    st.write(f"Si usa la **{regola}**")
    mostra_passaggi(passi)
    st.write("Semplificando:")
    st.latex(rf"f'(x) = {tex(f1)}")
    st.write("Si studia il segno di f'(x): dove è **positiva** la funzione **cresce** ↗, "
             "dove è **negativa** **decresce** ↘.")
    mostra_segni_fattori(f1)
    mostra_schema(f1, dominio, "f'(x)", ("f(x)", {"+": r"\nearrow", "−": r"\searrow"}))
    st.write("Cresce per:")
    st.latex(tex_insieme(cresce))
    st.write("Decresce per:")
    st.latex(tex_insieme(decresce))
    st.write("**Punti stazionari**: si risolve f'(x) = 0")
    num_f1, den_f1 = numeratore_denominatore(f1)
    if not num_f1.is_number:
        if not den_f1.is_number:
            st.write("Basta porre uguale a zero il **numeratore** di f'(x):")
        mostra_equazione(num_f1)
    if estremi is None:
        st.write("L'equazione f'(x) = 0 non si risolve in modo esatto.")
    elif not estremi:
        st.write("Nessun massimo o minimo.")
    for tipo, px, py in estremi or []:
        st.latex(rf"x = {tex(px)}: \quad f({tex(px)}) = {tex(py)}"
                 rf"\quad \Rightarrow \quad \text{{{tipo} in }}\ {tex_punto(px, py)}")
        punti.append((tipo, px, py))
    if estremi:
        st.caption("Massimo: f' passa da + a − (prima sale, poi scende). "
                   "Minimo: f' passa da − a + (prima scende, poi sale).")

# 7. Derivata seconda
with st.container(border=True):
    st.subheader("7. Derivata seconda: concavità e flessi")
    regola2, passi2 = regola_derivata(f1)
    st.write(f"Si deriva di nuovo f'(x) con la **{regola2}**")
    mostra_passaggi(passi2, "f''(x)")
    st.write("Semplificando:")
    st.latex(rf"f''(x) = {tex(f2)}")
    st.write("Si studia il segno di f''(x): dove è **positiva** la concavità è verso l'alto ∪, "
             "dove è **negativa** verso il basso ∩.")
    mostra_segni_fattori(f2)
    mostra_schema(f2, dominio, "f''(x)", (r"\text{concavità}", {"+": r"\cup", "−": r"\cap"}))
    st.write("Concava verso l'alto per:")
    st.latex(tex_insieme(verso_alto))
    st.write("Concava verso il basso per:")
    st.latex(tex_insieme(verso_basso))
    st.write("**Punti di flesso**: si risolve f''(x) = 0 e si tiene solo dove f'' cambia segno")
    num_f2, den_f2 = numeratore_denominatore(f2)
    if num_f2.is_number:
        st.write(f"Il numeratore di f''(x) vale {scrivi(num_f2)}, quindi f''(x) non è mai zero.")
    else:
        mostra_equazione(num_f2)
    if punti_flesso is None:
        st.write("L'equazione f''(x) = 0 non si risolve in modo esatto.")
    elif not punti_flesso:
        st.write("Nessun punto di flesso.")
    for px, py in punti_flesso or []:
        st.latex(rf"x = {tex(px)}: \quad f({tex(px)}) = {tex(py)}"
                 rf"\quad \Rightarrow \quad \text{{flesso in }}\ {tex_punto(px, py)}")
        punti.append(("flesso", px, py))

# 8. Grafico
with st.container(border=True):
    st.subheader("8. Grafico")
    figura = disegna_grafico(f, verticali, all_infinito, punti, da=da, a=a)
    st.pyplot(figura)
    st.caption("Linee rosse: asintoti verticali · Linee verdi: asintoti orizzontali e obliqui")
