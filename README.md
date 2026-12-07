# 📈 Studio di funzione

[![Apri l'app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://studio-funzione-j3bfgp6nanxhofq7sdhkzn.streamlit.app/)

👉 **Provalo subito online, senza installare niente:** [apri l'app](https://studio-funzione-j3bfgp6nanxhofq7sdhkzn.streamlit.app/)

Un programma in Python che fa lo **studio completo di una funzione** e mostra **tutti i passaggi**, come si fa sul quaderno.

Scrivi una funzione, per esempio `(x^2-1)/(x-2)`, e il programma calcola:

1. **Dominio**
2. **Simmetrie** (funzione pari o dispari)
3. **Intersezioni con gli assi**
4. **Segno** della funzione
5. **Limiti e asintoti** (verticali, orizzontali e obliqui)
6. **Derivata prima**: dove la funzione cresce e decresce, massimi e minimi
7. **Derivata seconda**: concavità e flessi
8. **Grafico** della funzione, con asintoti e punti notevoli

## Usarlo online

Apri il link: **[Studio di funzione online](https://studio-funzione-j3bfgp6nanxhofq7sdhkzn.streamlit.app/)**. Funziona nel browser, anche dal telefono.

Se la pagina non viene usata per qualche giorno, l'app va in pausa. In quel caso premi il pulsante per riattivarla e aspetta qualche secondo.

## Usarlo sul proprio computer

Se preferisci scaricarlo ed eseguirlo da te, ecco cosa serve.

### Requisiti

- Python 3.13 o superiore
- [uv](https://docs.astral.sh/uv/), il programma che installa le librerie necessarie

Librerie usate: [SymPy](https://www.sympy.org/) per i calcoli, [Matplotlib](https://matplotlib.org/) per il grafico e [Streamlit](https://streamlit.io/) per la pagina web.

## Come si usa

Scarica il progetto ed entra nella cartella:

```bash
git clone https://github.com/cipixr-bit/studio-funzione.git
cd studio-funzione
```

### Versione con pagina web (consigliata)

```bash
uv run streamlit run app.py
```

Si apre una pagina nel browser: scrivi la funzione nella casella `f(x) =` e lo studio compare sotto, passaggio per passaggio.

### Versione da terminale

```bash
uv run python main.py
```

Il programma chiede la funzione, scrive i risultati nel terminale e apre il grafico in una finestra.

## Come scrivere la funzione

| Scrivi | Significa |
|---|---|
| `x^2` | x al quadrato |
| `2x` | 2 per x |
| `sqrt(x)` | radice quadrata di x |
| `ln(x)` o `log(x)` | logaritmo naturale |
| `e^x` | esponenziale |
| `pi` | π |

Esempi da provare: `x^3 - 3x`, `(x^2-1)/(x-2)`, `x*e^(-x)`, `ln(x)/x`.

## Come è organizzato il codice

| File | Cosa fa |
|---|---|
| `app.py` | La pagina web (Streamlit) |
| `main.py` | La versione da terminale |
| `funzione.py` | Legge la funzione scritta dall'utente |
| `dominio.py` | Dominio e simmetrie |
| `intersezioni.py` | Intersezioni con gli assi |
| `segno.py` | Segno della funzione |
| `asintoti.py` | Limiti e asintoti |
| `derivate.py` | Derivate, crescenza, massimi, minimi, concavità e flessi |
| `grafico.py` | Disegna il grafico |
| `passaggi.py` | Prepara i passaggi da mostrare |
| `formato.py` | Scrive numeri e insiemi in modo leggibile |

## Licenza

Distribuito con licenza MIT: vedi il file [LICENSE](LICENSE).
