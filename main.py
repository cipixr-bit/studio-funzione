# main.py
# Il programma principale: chiede la funzione e fa tutto lo studio.

import matplotlib.pyplot as plt

from funzione import leggi_funzione
from formato import scrivi, scrivi_insieme, scrivi_punto
from dominio import calcola_dominio, calcola_simmetria
from intersezioni import intersezioni_asse_x, intersezione_asse_y
from segno import studia_segno
from asintoti import asintoti_verticali, asintoti_orizzontali_obliqui
from derivate import (
    derivata_prima, derivata_seconda, monotonia,
    massimi_minimi, concavita, flessi,
)
from grafico import disegna_grafico


def studio_completo(testo):
    f = leggi_funzione(testo)
    print(f"\n=== STUDIO DI f(x) = {scrivi(f)} ===\n")

    # 1-2. Dominio e simmetria
    dominio = calcola_dominio(f)
    print("1. Dominio:", scrivi_insieme(dominio))
    print("2. Simmetria:", calcola_simmetria(f))

    # 3. Intersezioni con gli assi
    punti = []  # i punti notevoli da disegnare nel grafico
    zeri = intersezioni_asse_x(f, dominio)
    if zeri is None:
        print("3. Intersezioni asse x: non calcolabili in modo esatto")
    elif not zeri:
        print("3. Intersezioni asse x: nessuna")
    else:
        print("3. Intersezioni asse x:", ", ".join(scrivi_punto(px, py) for px, py in zeri))
        punti += [("zero", px, py) for px, py in zeri]
    asse_y = intersezione_asse_y(f, dominio)
    if asse_y is None:
        print("   Intersezione asse y: nessuna (0 non è nel dominio)")
    else:
        print("   Intersezione asse y:", scrivi_punto(*asse_y))
        punti.append(("asse y", *asse_y))

    # 4. Segno
    positiva, negativa = studia_segno(f, dominio)
    print("4. Positiva per:", scrivi_insieme(positiva))
    print("   Negativa per:", scrivi_insieme(negativa))

    # 5. Asintoti
    verticali = asintoti_verticali(f, dominio)
    print("5. Asintoti verticali:")
    if not verticali:
        print("   nessuno")
    for a, sinistra, destra in verticali:
        print(f"   x = {scrivi(a)}")
        if sinistra is not None:
            print(f"      lim x→{scrivi(a)}⁻ f(x) = {scrivi(sinistra)}")
        if destra is not None:
            print(f"      lim x→{scrivi(a)}⁺ f(x) = {scrivi(destra)}")
    altri = asintoti_orizzontali_obliqui(f, dominio)
    print("   Comportamento all'infinito:")
    for direzione, tipo, retta, L in altri:
        verso = "+∞" if direzione > 0 else "-∞"
        if tipo == "nessuno":
            print(f"   per x → {verso}: nessun asintoto (il limite vale {scrivi(L)})")
        else:
            print(f"   per x → {verso}: asintoto {tipo} y = {scrivi(retta)}")

    # 6. Derivata prima
    print("6. Derivata prima: f'(x) =", scrivi(derivata_prima(f)))
    cresce, decresce = monotonia(f, dominio)
    print("   Crescente per:", scrivi_insieme(cresce))
    print("   Decrescente per:", scrivi_insieme(decresce))
    estremi = massimi_minimi(f, dominio)
    if estremi is None:
        print("   Massimi e minimi: non calcolabili in modo esatto")
    elif not estremi:
        print("   Massimi e minimi: nessuno")
    for tipo, px, py in estremi or []:
        print(f"   {tipo} in {scrivi_punto(px, py)}")
        punti.append((tipo, px, py))

    # 7. Derivata seconda
    print("7. Derivata seconda: f''(x) =", scrivi(derivata_seconda(f)))
    verso_alto, verso_basso = concavita(f, dominio)
    print("   Concava verso l'alto per:", scrivi_insieme(verso_alto))
    print("   Concava verso il basso per:", scrivi_insieme(verso_basso))
    punti_flesso = flessi(f, dominio)
    if punti_flesso is None:
        print("   Flessi: non calcolabili in modo esatto")
    elif not punti_flesso:
        print("   Flessi: nessuno")
    for px, py in punti_flesso or []:
        print(f"   flesso in {scrivi_punto(px, py)}")
        punti.append(("flesso", px, py))

    # 8. Grafico
    print("8. Grafico: si apre in una finestra a parte")
    disegna_grafico(f, verticali, altri, punti)
    plt.show()


if __name__ == "__main__":
    testo = input("Scrivi la funzione (es. (x^2-1)/(x-2)): ")
    studio_completo(testo)