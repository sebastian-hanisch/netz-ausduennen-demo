"""Die acht Ziehregeln, je eine Funktion (ohne Streamlit, nur numpy).

Jede Regel liefert eine `Verteilung`: die Wahrscheinlichkeit p je Kante, mit der ein Zug sie trifft (Summe 1 über die ziehbaren Kanten), und die Kanten, die
ohne Ziehen mit Gewicht 1 fest bleiben (nur bei der Brückensuche). Was jede Regel über das Netz weiß, steht in `adw_constants.WISSEN`.
Nur die Wälderregel hat eine Stellgröße (α), abgestimmt auf eigenen Netzen (`tools/vorrechnen.py abstimmen`).
"""

from dataclasses import dataclass

import numpy as np

import adw_netze as N
import adw_widerstand as W
from adw_rng import SplitMix64

R, GLEICH, GRADTERM, BRUECKEN, NACHBARN, MISCHUNG, WALD15, WALD05 = "r", "gleich", "gradterm", "bruecken", "nachbarn", "mischung", "wald15", "wald05"
REGELN = (R, GLEICH, GRADTERM, BRUECKEN, NACHBARN, MISCHUNG, WALD15, WALD05)
EXP1_REGELN = (R, GLEICH, GRADTERM, NACHBARN)
ALPHA = {WALD15: 1.5, WALD05: 0.5}


@dataclass(frozen=True)
class Verteilung:
    p: np.ndarray          # Wahrscheinlichkeit je Kante bei einem Zug (0 für feste Kanten)
    fest: np.ndarray       # Kanten, die immer mit Gewicht 1 bleiben


def _normiert(gewichte: np.ndarray, fest: np.ndarray | None = None) -> Verteilung:
    gewichte = np.asarray(gewichte, dtype=float)
    fest = np.zeros(len(gewichte), dtype=bool) if fest is None else fest
    gewichte = np.where(fest, 0.0, gewichte)
    summe = gewichte.sum()
    return Verteilung(gewichte / summe if summe > 0 else gewichte, fest)


def nach_widerstand(r_je_kante: np.ndarray) -> Verteilung:
    """p proportional zu R (bei ungewichteten Netzen ist die Summe aller R gleich n − 1)."""
    return _normiert(r_je_kante)


def gleichverteilt(m: int) -> Verteilung:
    return _normiert(np.ones(m))


def nach_gradterm(g: N.Netz) -> Verteilung:
    """p proportional zu 1/d_u + 1/d_v."""
    return _normiert(W.grad_term(g))


def bruecken(g: N.Netz) -> np.ndarray:
    """Je Kante: ist sie eine Brücke? Tiefensuche nach Tarjan (kleinste erreichbare Entdeckungszeit), ohne Rekursion."""
    nb = [[] for _ in range(g.n)]
    for i, (a, b) in enumerate(g.kanten):
        nb[a].append((b, i))
        nb[b].append((a, i))
    entdeckt, tief = [-1] * g.n, [0] * g.n
    erg = np.zeros(len(g.kanten), dtype=bool)
    zeit = 0
    for start in range(g.n):
        if entdeckt[start] >= 0:
            continue
        entdeckt[start] = tief[start] = zeit
        zeit += 1
        stapel = [(start, -1, iter(nb[start]))]
        while stapel:
            u, eingang, rest = stapel[-1]
            for v, i in rest:
                if i == eingang:
                    continue
                if entdeckt[v] < 0:
                    entdeckt[v] = tief[v] = zeit
                    zeit += 1
                    stapel.append((v, i, iter(nb[v])))
                    break
                tief[u] = min(tief[u], entdeckt[v])
            else:
                stapel.pop()
                if stapel:
                    w = stapel[-1][0]
                    tief[w] = min(tief[w], tief[u])
                    if tief[u] > entdeckt[w]:
                        erg[eingang] = True
    return erg


def bruecken_fest(ist_bruecke: np.ndarray) -> Verteilung:
    """Brückensuche: jede Brücke bleibt fest mit Gewicht 1, die Züge gehen gleichverteilt auf die übrigen Kanten."""
    return _normiert(np.ones(len(ist_bruecke)), np.asarray(ist_bruecke, dtype=bool))


def gemeinsame_nachbarn(g: N.Netz) -> np.ndarray:
    """Je Kante die Zahl der gemeinsamen Nachbarn ihrer Endknoten (Schnitt zweier Nachbarlisten)."""
    mengen = [set(x) for x in N.nachbarn(g)]
    return np.array([len(mengen[a] & mengen[b]) for a, b in g.kanten], dtype=np.int64)


def nach_nachbarn(gemeinsam: np.ndarray) -> Verteilung:
    """p proportional zu 1/(1 + Zahl gemeinsamer Nachbarn)."""
    return _normiert(1.0 / (1.0 + gemeinsam))


def mischung(gemeinsam: np.ndarray) -> Verteilung:
    """Je zur Hälfte gleichverteilt und nach gemeinsamen Nachbarn."""
    nach = nach_nachbarn(gemeinsam).p
    m = len(gemeinsam)
    return Verteilung(0.5 / m + 0.5 * nach, np.zeros(m, dtype=bool))


def waldnummern(g: N.Netz, seed: int) -> np.ndarray:
    """Gierige Zerlegung in Spannwälder: die Kanten in zufälliger Reihenfolge, jede in den ersten Wald, in dem sie keinen Kreis schließt.

    Rückgabe: Nummer des Waldes (ab 1) je Kante."""
    reihe = list(range(len(g.kanten)))
    SplitMix64(seed).shuffle(reihe)
    waelder = []
    nummer = np.zeros(len(g.kanten), dtype=np.int64)
    for i in reihe:
        a, b = g.kanten[i]
        for j, eltern in enumerate(waelder):
            ra, rb = N._finde(eltern, a), N._finde(eltern, b)
            if ra != rb:
                eltern[ra] = rb
                nummer[i] = j + 1
                break
        else:
            eltern = list(range(g.n))
            eltern[a] = b
            waelder.append(eltern)
            nummer[i] = len(waelder)
    return nummer


def nach_wald(nummer: np.ndarray, alpha: float) -> Verteilung:
    """p proportional zu (1/Waldnummer)^α."""
    return _normiert((1.0 / nummer) ** alpha)


def verteilung(regel: str, g: N.Netz, r_je_kante: np.ndarray, wald_seed: int) -> Verteilung:
    """Die Verteilung einer Regel auf dem Netz g."""
    if regel == R:
        return nach_widerstand(r_je_kante)
    if regel == GLEICH:
        return gleichverteilt(len(g.kanten))
    if regel == GRADTERM:
        return nach_gradterm(g)
    if regel == BRUECKEN:
        return bruecken_fest(bruecken(g))
    if regel == NACHBARN:
        return nach_nachbarn(gemeinsame_nachbarn(g))
    if regel == MISCHUNG:
        return mischung(gemeinsame_nachbarn(g))
    if regel in ALPHA:
        return nach_wald(waldnummern(g, wald_seed), ALPHA[regel])
    raise ValueError(f"unbekannte Regel {regel!r}")
