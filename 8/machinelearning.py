import ssl
import urllib.request
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np


# pobieranie
def wczytaj_uci(url, kol_klasy, od_kolumny=0):
  kontekst_ssl = ssl._create_unverified_context()
  tekst = (
      urllib.request.urlopen(url, context=kontekst_ssl)
      .read()
      .decode("utf-8")
      .strip()
  )
  X, y = [], []
  for linia in tekst.splitlines():
    if not linia.strip():
      continue
    pola = linia.split(",")
    y.append(pola[kol_klasy])
    cechy = [
        float(pola[i])
        for i in range(od_kolumny, len(pola))
        if i != kol_klasy
    ]
    X.append(cechy)
  return np.array(X, dtype=float), np.array(y)


zbiory = [
    (
        "Iris",
        wczytaj_uci(
            "https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data",
            kol_klasy=4,
        ),
    ),
    (
        "Wine",
        wczytaj_uci(
            "https://archive.ics.uci.edu/ml/machine-learning-databases/wine/wine.data",
            kol_klasy=0,
        ),
    ),
    (
        "Breast Cancer (własny)",
        wczytaj_uci(
            "https://archive.ics.uci.edu/ml/machine-learning-databases/breast-cancer-wisconsin/wdbc.data",
            kol_klasy=1,
            od_kolumny=2,  # pomijamy kolumnę ID pacjenta
        ),
    ),
]

wartosci_k = [1, 3, 5, 7, 9]
metryki = ["Euklidesowa", "Manhattan"]


# --- 2. IMPLEMENTACJA ALGORYTMU kNN OD ZERA ---
def przewidz_knn(X_train, y_train, X_do_oceny, k, metryka):
  predykcje = []
  for punkt in X_do_oceny:
    if metryka == "Euklidesowa":
      odleglosci = np.sqrt(np.sum((X_train - punkt) ** 2, axis=1))
    else:  # Manhattan
      odleglosci = np.sum(np.abs(X_train - punkt), axis=1)

    najblizsi_idx = np.argsort(odleglosci)[:k]
    klasy_sasiadow = y_train[najblizsi_idx]
    unikalne, liczby = np.unique(klasy_sasiadow, return_counts=True)
    predykcje.append(unikalne[np.argmax(liczby)])

  return np.array(predykcje)


def dokladnosc(y_prawdziwe, y_przewidziane):
  return np.mean(y_prawdziwe == y_przewidziane) * 100


# podsumwoanie
np.random.seed(42)

with PdfPages("podsumowanie_knn.pdf") as pdf:
  for nazwa, (X, y) in zbiory:
    # Losowy podział: 60% uczący, 40% testowy
    indeksy = np.random.permutation(len(X))
    granica = int(0.6 * len(X))
    X_train, X_test = X[indeksy[:granica]], X[indeksy[granica:]]
    y_train, y_test = y[indeksy[:granica]], y[indeksy[granica:]]

    # Normalizacja atrybutów do zakresu [0, 1]
    x_min = X_train.min(axis=0)
    x_max = X_train.max(axis=0)
    X_train = (X_train - x_min) / (x_max - x_min + 1e-12)
    X_test = (X_test - x_min) / (x_max - x_min + 1e-12)

    print(f"\n================ {nazwa.upper()} ================")
    print(f"{'Metryka':<14} | {'k':<3} | {'Uczący (%)':<12} | {'Testowy (%)':<12}")
    print("-" * 50)

    wiersze_tabeli = []
    for metryka in metryki:
      for k in wartosci_k:
        acc_train = dokladnosc(
            y_train, przewidz_knn(X_train, y_train, X_train, k, metryka)
        )
        acc_test = dokladnosc(
            y_test, przewidz_knn(X_train, y_train, X_test, k, metryka)
        )

        print(
            f"{metryka:<14} | {k:<3} | {acc_train:>10.2f}% | {acc_test:>10.2f}%"
        )
        wiersze_tabeli.append(
            [metryka, str(k), f"{acc_train:.2f}%", f"{acc_test:.2f}%"]
        )

    fig, ax = plt.subplots(figsize=(8.27, 6))
    ax.axis("off")
    ax.set_title(
        f"Podsumowanie kNN — zbiór: {nazwa}\n(podział: 60% uczący / 40%"
        " testowy, normalizacja [0, 1])",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )

    tabela = ax.table(
        cellText=wiersze_tabeli,
        colLabels=["Metryka", "k", "Zbiór uczący", "Zbiór testowy"],
        loc="center",
        cellLoc="center",
    )
    tabela.auto_set_font_size(False)
    tabela.set_fontsize(10)
    tabela.scale(1, 1.5)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)

print("\nGotowe! Zapisano plik: podsumowanie_knn.pdf")
