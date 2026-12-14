from matplotlib.animation import FuncAnimation
import matplotlib.pyplot as plt
import numpy as np

# === PARAMETRY SYMULACJI ===
LICZBA_BOIDOW = 60
SZEROKOSC, WYSOKOSC = 800, 600

PROMIEN_SASIEDZTWA = 90.0  # zasięg wzroku (metryka odległości)
PROMIEN_SEPARACJI = 28.0  # minimalny dystans od innych boidów
K_SASIADOW = 6  # liczba sąsiadów dla kNN
KAT_WIDZENIA_DEG = 120.0  # kąt widzenia (po 60° na lewo i prawo)

MIN_PREDKOSC = 2.0
MAX_PREDKOSC = 4.5
MAX_PRZYSPIESZENIE = 0.25
MAX_ZMIANA_KATA = np.deg2rad(10.0)  # max skręt na klatkę (flicker-free)

# Wagi trzech zasad stada
WAGA_COHESION = 1.0
WAGA_SEPARATION = 1.6
WAGA_ALIGNMENT = 1.1

# Statyczne obiekty (przeszkody) na planszy: (x, y, promień)
PRZESZKODY = [
    (280.0, 300.0, 35.0),
    (540.0, 300.0, 35.0),
]

# Tryb metryki: 1 = odległość, 2 = kNN, 3 = mieszana (odległość + kNN)
tryb_metryki = 3
nazwy_trybow = {
    1: "1: Odległość (promień)",
    2: "2: kNN (k najbliższych)",
    3: "3: Mieszana (promień + kNN)",
}

# === INICJALIZACJA POZYCJI I PRĘDKOŚCI ===
np.random.seed(42)
pozycje = np.column_stack([
    np.random.uniform(80, SZEROKOSC - 80, LICZBA_BOIDOW),
    np.random.uniform(80, WYSOKOSC - 80, LICZBA_BOIDOW),
])
katy_startowe = np.random.uniform(0, 2 * np.pi, LICZBA_BOIDOW)
predkosci = (
    np.column_stack([np.cos(katy_startowe), np.sin(katy_startowe)])
    * 3.0
)


# === FUNKCJE POMOCNICZE ===
def ogranicz_wektor(v, max_dlugosc):
  dl = np.linalg.norm(v)
  if dl > max_dlugosc and dl > 0:
    return v / dl * max_dlugosc
  return v


def ogranicz_skret(stary_v, nowy_v, max_kat):
  dl_stary = np.linalg.norm(stary_v)
  dl_nowy = np.linalg.norm(nowy_v)
  if dl_stary == 0 or dl_nowy == 0:
    return nowy_v

  kat_stary = np.arctan2(stary_v[1], stary_v[0])
  kat_nowy = np.arctan2(nowy_v[1], nowy_v[0])
  roznica = (kat_nowy - kat_stary + np.pi) % (2 * np.pi) - np.pi

  if abs(roznica) > max_kat:
    kat_docelowy = kat_stary + np.sign(roznica) * max_kat
    return np.array([np.cos(kat_docelowy), np.sin(kat_docelowy)]) * dl_nowy
  return nowy_v


cos_polowy_kata = np.cos(np.deg2rad(KAT_WIDZENIA_DEG / 2.0))


def znajdz_sasiadow(i, pozycje, predkosci):
  wektory_do = pozycje - pozycje[i]
  odleglosci = np.linalg.norm(wektory_do, axis=1)

  # Wykluczamy samego siebie
  maska = odleglosci > 1e-6

  # Filtr kąta widzenia (120°) z iloczynu skalarnego
  v_norm = np.linalg.norm(predkosci[i])
  if v_norm > 0:
    kierunek_wlasny = predkosci[i] / v_norm
    cos_katow = np.zeros(len(pozycje))
    cos_katow[maska] = (wektory_do[maska] @ kierunek_wlasny) / odleglosci[maska]
    maska = maska & (cos_katow >= cos_polowy_kata)

  # Wybór sąsiadów zależnie od wybranej metryki
  if tryb_metryki == 1:  # tylko odległość (promień)
    idx = np.where(maska & (odleglosci <= PROMIEN_SASIEDZTWA))[0]
  elif tryb_metryki == 2:  # tylko kNN
    kandydaci = np.where(maska)[0]
    idx = kandydaci[np.argsort(odleglosci[kandydaci])[:K_SASIADOW]]
  else:  # 3: mieszana (odległość + kNN)
    kandydaci = np.where(maska & (odleglosci <= PROMIEN_SASIEDZTWA))[0]
    idx = kandydaci[np.argsort(odleglosci[kandydaci])[:K_SASIADOW]]

  return idx, odleglosci


# === GŁÓWNA PĘTLA SYMULACJI ===
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.set_xlim(0, SZEROKOSC)
ax.set_ylim(0, WYSOKOSC)
ax.set_aspect("equal")
ax.set_facecolor("#f7f9fc")

# Rysowanie statycznych przeszkód
for ox, oy, r in PRZESZKODY:
  ax.add_patch(plt.Circle((ox, oy), r, color="#d9534f", alpha=0.75))

kierunki_init = predkosci / np.linalg.norm(predkosci, axis=1, keepdims=True)
quiver = ax.quiver(
    pozycje[:, 0],
    pozycje[:, 1],
    kierunki_init[:, 0],
    kierunki_init[:, 1],
    color="#1f77b4",
    angles="xy",
    scale_units="xy",
    scale=0.06,
    width=0.004,
    headwidth=4,
    headlength=5,
)

tytul = ax.set_title(
    f"Symulacja Boidów | Metryka: {nazwy_trybow[tryb_metryki]}\n"
    "(Naciśnij klawisz 1, 2 lub 3, aby zmienić metrykę na żywo)",
    fontsize=11,
    fontweight="bold",
)


def zmiana_klawiszem(event):
  global tryb_metryki
  if event.key in ["1", "2", "3"]:
    tryb_metryki = int(event.key)
    tytul.set_text(
        f"Symulacja Boidów | Metryka: {nazwy_trybow[tryb_metryki]}\n"
        "(Naciśnij klawisz 1, 2 lub 3, aby zmienić metrykę na żywo)"
    )
    fig.canvas.draw_idle()


fig.canvas.mpl_connect("key_press_event", zmiana_klawiszem)


def aktualizuj(frame):
  global pozycje, predkosci
  nowe_predkosci = np.copy(predkosci)

  for i in range(LICZBA_BOIDOW):
    idx, odleglosci = znajdz_sasiadow(i, pozycje, predkosci)

    sila_cohesion = np.zeros(2)
    sila_separation = np.zeros(2)
    sila_alignment = np.zeros(2)

    if len(idx) > 0:
      # 1. COHESION: lot w kierunku środka masy sąsiadów
      srodek_masy = np.mean(pozycje[idx], axis=0)
      cel_cohesion = srodek_masy - pozycje[i]
      if np.linalg.norm(cel_cohesion) > 0:
        cel_cohesion = (
            cel_cohesion / np.linalg.norm(cel_cohesion) * MAX_PREDKOSC
        )
        sila_cohesion = cel_cohesion - predkosci[i]

      # 2. SEPARATION: zachowanie dystansu od innych boidów
      bliscy = idx[odleglosci[idx] < PROMIEN_SEPARACJI]
      if len(bliscy) > 0:
        roznice = pozycje[i] - pozycje[bliscy]
        wagi = 1.0 / np.maximum(odleglosci[bliscy], 1e-3)[:, None]
        odpychanie = np.sum(roznice * wagi, axis=0)
        if np.linalg.norm(odpychanie) > 0:
          odpychanie = odpychanie / np.linalg.norm(odpychanie) * MAX_PREDKOSC
          sila_separation = odpychanie - predkosci[i]

      # 3. ALIGNMENT: średni kierunek ruchu sąsiadów
      srednia_v = np.mean(predkosci[idx], axis=0)
      if np.linalg.norm(srednia_v) > 0:
        srednia_v = srednia_v / np.linalg.norm(srednia_v) * MAX_PREDKOSC
        sila_alignment = srednia_v - predkosci[i]

    # Separacja od przeszkód (obiektów) na planszy
    sila_przeszkody = np.zeros(2)
    for ox, oy, r in PRZESZKODY:
      do_boida = pozycje[i] - np.array([ox, oy])
      dystans = np.linalg.norm(do_boida)
      bezpieczny_dystans = r + 35.0
      if 0 < dystans < bezpieczny_dystans:
        sila_przeszkody += (do_boida / dystans) * (
            MAX_PREDKOSC * (bezpieczny_dystans - dystans) / bezpieczny_dystans
        )

    # Łagodne zawracanie od krawędzi okna
    sila_scian = np.zeros(2)
    margines = 50.0
    if pozycje[i, 0] < margines:
      sila_scian[0] += 0.5
    elif pozycje[i, 0] > SZEROKOSC - margines:
      sila_scian[0] -= 0.5
    if pozycje[i, 1] < margines:
      sila_scian[1] += 0.5
    elif pozycje[i, 1] > WYSOKOSC - margines:
      sila_scian[1] -= 0.5

    # Sumowanie sił i limit maksymalnego przyspieszenia
    przyspieszenie = (
        WAGA_COHESION * sila_cohesion
        + WAGA_SEPARATION * sila_separation
        + WAGA_ALIGNMENT * sila_alignment
        + 2.5 * sila_przeszkody
        + sila_scian
    )
    przyspieszenie = ogranicz_wektor(przyspieszenie, MAX_PRZYSPIESZENIE)

    # Nowa prędkość + limit zmiany kierunku (flicker-free) + limit prędkości
    v_kandydat = predkosci[i] + przyspieszenie
    v_kandydat = ogranicz_skret(predkosci[i], v_kandydat, MAX_ZMIANA_KATA)

    wartosc_v = np.linalg.norm(v_kandydat)
    if wartosc_v > 0:
      wartosc_v = np.clip(wartosc_v, MIN_PREDKOSC, MAX_PREDKOSC)
      v_kandydat = (v_kandydat / np.linalg.norm(v_kandydat)) * wartosc_v

    nowe_predkosci[i] = v_kandydat

  predkosci = nowe_predkosci
  pozycje += predkosci

  quiver.set_offsets(pozycje)
  kierunki = predkosci / np.linalg.norm(predkosci, axis=1, keepdims=True)
  quiver.set_UVC(kierunki[:, 0], kierunki[:, 1])
  return (quiver,)


animacja = FuncAnimation(fig, aktualizuj, interval=25, cache_frame_data=False)
plt.tight_layout()
plt.show()
