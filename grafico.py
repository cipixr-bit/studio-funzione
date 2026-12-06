# grafico.py
# Passo 8: il disegno della funzione, con asintoti e punti notevoli.

import numpy as np
import matplotlib.pyplot as plt
from sympy import lambdify
from funzione import x
from formato import scrivi


def disegna_grafico(f, asintoti_v=(), asintoti_oo=(), punti=(), da=-10, a=10):
    """Crea e restituisce il grafico della funzione."""
    f_numerica = lambdify(x, f, "numpy")
    xs = np.linspace(da, a, 4000)
    with np.errstate(all="ignore"):
        ys = np.array(f_numerica(xs), dtype=complex)
    # Teniamo solo i valori reali
    ys = np.where(np.abs(ys.imag) < 1e-9, ys.real, np.nan)

    # Interrompiamo la linea vicino agli asintoti verticali
    for a_v, _, _ in asintoti_v:
        ys[np.abs(xs - float(a_v)) < (a - da) / 400] = np.nan

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(xs, ys, color="tab:blue", linewidth=2, label="f(x)")

    # Assi cartesiani
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)

    # Asintoti verticali (linee rosse tratteggiate)
    for a_v, _, _ in asintoti_v:
        ax.axvline(float(a_v), color="red", linestyle="--", label=f"x = {scrivi(a_v)}")

    # Asintoti orizzontali e obliqui (linee verdi tratteggiate)
    gia_disegnate = []
    for _, tipo, retta, _ in asintoti_oo:
        if tipo != "nessuno" and retta not in gia_disegnate:
            gia_disegnate.append(retta)
            retta_numerica = lambdify(x, retta, "numpy")
            ax.plot(xs, retta_numerica(xs) * np.ones_like(xs), color="green",
                    linestyle="--", label=f"y = {scrivi(retta)}")

    # Punti notevoli (intersezioni, massimi, minimi, flessi)
    for nome, px, py in punti:
        ax.plot(float(px), float(py), "o", markersize=7)
        ax.annotate(nome, (float(px), float(py)), textcoords="offset points", xytext=(6, 6))

    # Altezza del grafico: evitiamo che i valori enormi schiaccino tutto
    validi = ys[np.isfinite(ys)]
    if validi.size:
        basso, alto = np.percentile(validi, [5, 95])
        margine = max(alto - basso, 1) * 0.5
        ax.set_ylim(basso - margine, alto + margine)

    ax.grid(alpha=0.3)
    ax.legend(loc="best")
    ax.set_title(f"f(x) = {scrivi(f)}")
    return fig


# --- PROVA: si esegue solo quando premi ▶ su questo file ---
if __name__ == "__main__":
    from funzione import leggi_funzione

    f = leggi_funzione("x^3-3x")
    disegna_grafico(f, punti=[("massimo", -1, 2), ("minimo", 1, -2), ("flesso", 0, 0)])
    plt.show()