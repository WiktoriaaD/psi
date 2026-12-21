from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np

# === DANE UCZĄCE: p_i = [bias=1, x1, x2], t_i = y ===
P = np.array(
    [
        [1, -3, -4],
        [1, -2, 1],
        [1, 0, 1],
        [1, 2, 2],
        [1, -2, -4],
        [1, 0, -2],
        [1, 2, 1],
        [1, 3, -4],
    ],
    dtype=float,
)
T = np.array([-1, -1, -1, -1, 1, 1, 1, 1], dtype=float)

# === USTAWIENIA ===
np.random.seed(42)
w = np.random.uniform(-1, 1, 3)  # wagi: [w0 (bias), w1, w2]
ETA = 0.5  # współczynnik uczenia
MAX_ITER = 1000  # limit iteracji (epok)


# Funkcja aktywacji: progowa bipolarna
def aktywacja(s):
  return 1 if s >= 0 else -1


# Rysowanie wykresu (punkty + prosta separująca)
def rysuj_wykres(w, tytul, pdf=None):
  fig, ax = plt.subplots(figsize=(6, 5))
  ax.set(xlim=(-5, 5), ylim=(-6, 4), xlabel="x1", ylabel="x2", title=tytul)
  ax.grid(True, linestyle="--", alpha=0.5)

  ax.scatter(
      P[T == -1, 1], P[T == -1, 2], color="blue", s=80, label="Klasa -1"
  )
  ax.scatter(P[T == 1, 1], P[T == 1, 2], color="red", s=80, label="Klasa +1")

  # Prosta separująca: w0 + w1*x1 + w2*x2 = 0
  xs = np.linspace(-5, 5, 200)
  if abs(w[2]) > 1e-9:
    ys = -(w[0] + w[1] * xs) / w[2]
    ax.plot(xs, ys, color="green", linewidth=2, label="Prosta decyzyjna")
  elif abs(w[1]) > 1e-9:
    ax.axvline(
        -w[0] / w[1], color="green", linewidth=2, label="Prosta decyzyjna"
    )

  ax.legend(loc="upper left")
  if pdf is not None:
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


# === UCZENIE PERCEPTRONU ===
krok = 0
with PdfPages("perceptron_kroki.pdf") as pdf:
  rysuj_wykres(w, f"Start | w = {np.round(w, 2)}", pdf)

  for epoka in range(1, MAX_ITER + 1):
    # Losowe przemieszanie kolejności przed każdą iteracją
    indeksy = np.random.permutation(len(P))
    bledy = 0

    for i in indeksy:
      p, t = P[i], T[i]
      y = aktywacja(np.dot(w, p))  # iloczyn skalarny + próg bipolarny

      if y != t:
        w = w + ETA * (t - y) * p  # reguła perceptronu
        bledy += 1
        krok += 1
        rysuj_wykres(
            w,
            f"Epoka {epoka}, modyfikacja {krok} | w = {np.round(w, 2)}",
            pdf,
        )

    print(f"Epoka {epoka:3d} | błędy: {bledy} | w = {np.round(w, 2)}")

    # Stop, gdy wszystkie 8 próbek zaklasyfikowane poprawnie
    if bledy == 0:
      print(f"\nNauka zakończona po {epoka} epokach ({krok} zmian wag)!")
      break
  else:
    print(f"\nOsiągnięto limit {MAX_ITER} iteracji.")

print("Zapisano wykresy z każdego kroku do: perceptron_kroki.pdf")

rysuj_wykres(w, f"Wynik końcowy (po {epoka} epokach) | w = {np.round(w, 2)}")
plt.show()
