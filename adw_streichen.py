"""Streichen ohne neue Gewichte: vier Reihenfolgen und der Anteil der Knoten in der größten Komponente (ohne Streamlit; numpy).

Das ist **nicht** das Verfahren von Spielman und Srivastava (dort wird zufällig gezogen und umgewichtet).
Gleichstände von R werden auf 9 Stellen gerundet und nach dem kleineren Kantenindex entschieden (sonst hinge die Folge an der letzten Binärstelle).
"""

import numpy as np

import adw_netze as N
from adw_rng import SplitMix64

KLEIN_EINMAL, KLEIN_NEU, GROSS_EINMAL, ZUFAELLIG = "klein_einmal", "klein_neu", "gross_einmal", "zufaellig"
FOLGEN = (KLEIN_EINMAL, KLEIN_NEU, GROSS_EINMAL, ZUFAELLIG)
RUNDEN = 9


def r_komponentenweise(n: int, kanten: np.ndarray) -> np.ndarray:
    """R je Kante auch auf einem zerfallenen Netz: der Laplace wird je Komponente um 1/Größe verschoben."""
    A = np.zeros((n, n))
    A[kanten[:, 0], kanten[:, 1]] = 1.0
    A[kanten[:, 1], kanten[:, 0]] = 1.0
    g = N.netz("Rest", n, [tuple(k) for k in kanten])
    nummer = N.komponenten(g)
    J = (nummer[:, None] == nummer[None, :]).astype(float)
    J /= J.sum(axis=1, keepdims=True)
    M = np.linalg.inv(np.diag(A.sum(axis=1)) - A + J) - J
    u, v = kanten[:, 0], kanten[:, 1]
    return M[u, u] + M[v, v] - 2 * M[u, v]


def reihenfolge_einmal(r: np.ndarray, gross_zuerst: bool = False) -> np.ndarray:
    """Alle Kanten nach R sortiert, R nur einmal am Ausgangsnetz gerechnet."""
    werte = np.round(r, RUNDEN)
    return np.argsort(-werte if gross_zuerst else werte, kind="stable")


def reihenfolge_neu(n: int, kanten: np.ndarray, anzahl: int) -> np.ndarray:
    """Die ersten `anzahl` Streichungen, wenn nach jeder Streichung R neu gerechnet und jeweils das kleinste gestrichen wird."""
    rest = list(range(len(kanten)))
    folge = []
    for _ in range(anzahl):
        r = r_komponentenweise(n, kanten[rest])
        j = int(np.argmin(np.round(r, RUNDEN)))
        folge.append(rest.pop(j))
    return np.array(folge, dtype=np.int64)


def reihenfolge_zufall(m: int, seed: int) -> np.ndarray:
    reihe = list(range(m))
    SplitMix64(seed).shuffle(reihe)
    return np.array(reihe, dtype=np.int64)


def verlauf(n: int, kanten: np.ndarray, folge: np.ndarray, anzahl: int) -> np.ndarray:
    """Größte Komponente (Anteil der Knoten) nach 0, 1, …, `anzahl` Streichungen der Folge.

    Gerechnet rückwärts: erst das Netz ohne die ersten `anzahl` Kanten der Folge, dann die gestrichenen Kanten einzeln wieder einfügen (Vereinigungssuche)."""
    eltern = list(range(n))
    groesse = [1] * n
    beste = 1

    def vereinige(a, b):
        nonlocal beste
        ra, rb = N._finde(eltern, a), N._finde(eltern, b)
        if ra == rb:
            return
        if groesse[ra] < groesse[rb]:
            ra, rb = rb, ra
        eltern[rb] = ra
        groesse[ra] += groesse[rb]
        beste = max(beste, groesse[ra])

    gestrichen = [int(i) for i in folge[:anzahl]]
    weg = set(gestrichen)
    for i in range(len(kanten)):
        if i not in weg:
            vereinige(int(kanten[i, 0]), int(kanten[i, 1]))
    erg = np.zeros(anzahl + 1)
    erg[anzahl] = beste / n
    for k in range(anzahl - 1, -1, -1):
        i = gestrichen[k]
        vereinige(int(kanten[i, 0]), int(kanten[i, 1]))
        erg[k] = beste / n
    return erg


def anzahl_bei(m: int, anteil_prozent: int) -> int:
    """Zahl gestrichener Kanten bei einem Anteil in Prozent."""
    return int(round(anteil_prozent / 100 * m))


def alle_folgen(g: N.Netz, hoechstens_prozent: int, zufallsfolgen: int, seed: int) -> dict:
    """Je Folge die Verläufe bis `hoechstens_prozent`; „zufällig“ als Feld (zufallsfolgen × Schritte)."""
    k = N.kantenfeld(g)
    m = len(k)
    kmax = anzahl_bei(m, hoechstens_prozent)
    r = r_komponentenweise(g.n, k)
    neu = reihenfolge_neu(g.n, k, kmax)
    erg = {KLEIN_EINMAL: verlauf(g.n, k, reihenfolge_einmal(r), kmax), KLEIN_NEU: verlauf(g.n, k, neu, kmax),
           GROSS_EINMAL: verlauf(g.n, k, reihenfolge_einmal(r, True), kmax),
           ZUFAELLIG: np.array([verlauf(g.n, k, reihenfolge_zufall(m, seed + i), kmax) for i in range(zufallsfolgen)])}
    return {"m": m, "kmax": kmax, "r": r, "neu_folge": neu, "verlauf": erg}


def werte_bei(folgen: dict, anteil_prozent: int) -> dict:
    """Je Folge (Anteil der Knoten in der größten Komponente, Anteil zusammenhängender Fälle) bei einem Streichanteil."""
    k = anzahl_bei(folgen["m"], anteil_prozent)
    erg = {}
    for name in FOLGEN:
        v = folgen["verlauf"][name]
        spalte = v[:, k] if v.ndim == 2 else v[k:k + 1]
        erg[name] = (float(spalte.mean()), float(np.mean(spalte >= 1.0 - 1e-12)))
    return erg
