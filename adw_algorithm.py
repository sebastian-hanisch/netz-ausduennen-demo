"""Der Kern: q Kanten mit Zurücklegen ziehen, umgewichten, und das gezogene Netz H mit dem Ausgangsnetz G vergleichen (ohne Streamlit; numpy).

Zähleinheiten:
* q = Zahl der Züge, hier q = c·n·ln n (gerundet). Dieselbe Kante kann mehrfach gezogen werden; „behalten“ = mindestens einmal gezogen (oder fest).
* ε = max(1 − λ_min, λ_max − 1), wobei λ_min und λ_max die kleinsten und größten Werte von xᵀL_H x / xᵀL x über alle x senkrecht zur Eins sind. Das gilt auch
  für zerfallene Netze (λ_min = 0, also ε ≥ 1); es gibt keinen Deckel bei 1.
* zerfallen = das gezogene Netz (behaltene Kanten) ist nicht zusammenhängend.
* Querschnitt-Fehler = |Summe der neuen Gewichte aller Querverbindungen − ihre Zahl| / ihre Zahl (nur bei Netzen aus zwei Hälften).
"""

import math
from dataclasses import dataclass

import numpy as np

import adw_widerstand as W


def zuege(n: int, c: float) -> int:
    """q = c·n·ln n, gerundet."""
    return int(round(c * n * math.log(n)))


def ziehe_zahlen(p: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Wie oft jede Kante gezogen wird: je Zufallszahl u in [0, 1) die erste Kante, deren aufsummierte Wahrscheinlichkeit größer als u ist."""
    positiv = np.flatnonzero(p > 0)
    if len(positiv) == 0:
        return np.zeros(len(p), dtype=np.int64)
    kum = np.cumsum(p)
    kum[positiv[-1]:] = 1.0                       # Rundung der Summe: nie hinter die letzte ziehbare Kante greifen
    return np.bincount(np.searchsorted(kum, u, side="right"), minlength=len(p))


def gewichte_zug(zahl: np.ndarray, p: np.ndarray, q: int, fest: np.ndarray) -> np.ndarray:
    """Die Zuggewichte: jeder Zug einer Kante bringt 1/(q·p). Feste Kanten haben Gewicht 1, nicht gezogene 0."""
    w = np.zeros(len(p))
    gezogen = zahl > 0
    w[gezogen] = zahl[gezogen] / (q * p[gezogen])
    w[fest] = 1.0
    return w


def gewichte_pi(zahl: np.ndarray, p: np.ndarray, q: int) -> np.ndarray:
    """Gewicht 1/π je behaltener Kante, π = 1 − (1 − p)^q = Wahrscheinlichkeit, dass die Kante bei q Zügen behalten wird."""
    w = np.zeros(len(p))
    gezogen = zahl > 0
    with np.errstate(divide="ignore"):
        pi = -np.expm1(q * np.log1p(-p[gezogen]))
    w[gezogen] = 1.0 / pi
    return w


def ist_zusammenhaengend(n: int, kanten: np.ndarray) -> bool:
    """Hängt das Netz auf n Knoten mit diesen Kanten zusammen?"""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components

    if len(kanten) < n - 1:
        return False
    M = csr_matrix((np.ones(len(kanten)), (kanten[:, 0], kanten[:, 1])), shape=(n, n))
    return connected_components(M, directed=False)[0] == 1


def spektrum(B: np.ndarray, kanten: np.ndarray, w: np.ndarray, zusammen: bool) -> tuple:
    """(λ_min, λ_max) von Bᵀ·L_H·B. Bei einem zerfallenen Netz ist λ_min exakt 0 (die Rechnung liefert dort nur Rundungsreste)."""
    nz = w > 0
    n = B.shape[0]
    ew = np.linalg.eigvalsh(B.T @ (W.laplace(n, kanten[nz], w[nz]) @ B))
    return (float(ew[0]) if zusammen else 0.0), float(ew[-1])


def eps_aus(lmin: float, lmax: float) -> float:
    return max(1.0 - lmin, lmax - 1.0)


def eps_skala(lmin: float, lmax: float, skala: float) -> float:
    """ε, wenn alle Gewichte mit derselben Zahl `skala` multipliziert werden."""
    return eps_aus(skala * lmin, skala * lmax)


def beste_skala_eps(lmin: float, lmax: float) -> float:
    """Kleinstes ε über alle gemeinsamen Skalen s > 0: bei s = 2/(λ_min + λ_max) ist ε = (λ_max − λ_min)/(λ_max + λ_min)."""
    return (lmax - lmin) / (lmax + lmin) if lmax > 0 else 1.0


@dataclass(frozen=True)
class Ziehung:
    zerfallen: bool
    eps: float
    behalten: float          # Anteil der behaltenen Kanten
    quer: float | None       # Querschnitt-Fehler (None ohne Querverbindungen)


def eine_ziehung(n: int, kanten: np.ndarray, B: np.ndarray, quer: np.ndarray, p: np.ndarray, fest: np.ndarray, u: np.ndarray) -> tuple:
    """Eine Ziehung mit den Zufallszahlen u (Länge q). Rückgabe (Ziehung, Gewichte je Kante)."""
    q = len(u)
    zahl = ziehe_zahlen(p, u)
    w = gewichte_zug(zahl, p, q, fest)
    nz = w > 0
    zusammen = ist_zusammenhaengend(n, kanten[nz])
    lmin, lmax = spektrum(B, kanten, w, zusammen)
    fehler = abs(float(w[quer].sum()) - int(quer.sum())) / int(quer.sum()) if quer.any() else None
    return Ziehung(not zusammen, eps_aus(lmin, lmax), float(nz.mean()), fehler), w


@dataclass(frozen=True)
class Zelle:
    """Viele Ziehungen derselben Regel (auf einem oder mehreren Netzen einer Familie)."""
    zerfallen: np.ndarray    # bool je Ziehung
    eps: np.ndarray
    behalten: np.ndarray
    quer: np.ndarray         # leer ohne Querverbindungen

    def kennzahlen(self) -> dict:
        return {"zerfallen": int(self.zerfallen.sum()), "ziehungen": int(len(self.zerfallen)), "eps_median": float(np.median(self.eps)),
                "eps_max": float(self.eps.max()), "behalten": float(self.behalten.mean()),
                "quer_median": float(np.median(self.quer)) if len(self.quer) else None}


def sammle(ziehungen: list) -> Zelle:
    quer = [z.quer for z in ziehungen if z.quer is not None]
    return Zelle(np.array([z.zerfallen for z in ziehungen]), np.array([z.eps for z in ziehungen]), np.array([z.behalten for z in ziehungen]),
                 np.array(quer))
