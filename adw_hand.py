"""Das Handnetz „zwei Hallen“ mit einer Tür: alles exakt über die 2⁷ möglichen Mengen gezogener Kanten (ohne Streamlit).

R je Kante ist hier 2/3 auf den sechs Dreieckskanten und 1 auf der Tür 2–3.
"""

import numpy as np

import adw_netze as N
import adw_regeln as G
import adw_widerstand as W

HAND_REGELN = (G.R, G.GLEICH, G.GRADTERM, G.NACHBARN)


def netz():
    return N.handnetz()


def tuer_index() -> int:
    return netz().kanten.index((2, 3))


def verteilungen() -> dict:
    g = netz()
    r = W.kantenwiderstand(g)
    return {regel: G.verteilung(regel, g, r, 0).p for regel in HAND_REGELN}


def tuer_nie(p: np.ndarray, q: int) -> float:
    """Wahrscheinlichkeit, dass die Tür in q Zügen nie gezogen wird."""
    return float((1.0 - p[tuer_index()]) ** q)


def p_zusammenhaengend(p: np.ndarray, q: int) -> float:
    """Wahrscheinlichkeit, dass das gezogene Netz zusammenhängt: Ein- und Ausschluss über die Menge der gezogenen Kanten."""
    g = netz()
    m = len(g.kanten)
    summe = np.array([sum(p[i] for i in range(m) if s >> i & 1) for s in range(1 << m)]) ** q
    gesamt = 0.0
    for s in range(1 << m):
        teil = N.netz("t", g.n, [g.kanten[i] for i in range(m) if s >> i & 1])
        if not N.ist_zusammenhaengend(teil):
            continue
        t, genau = s, 0.0
        while True:
            genau += (-1) ** bin(s ^ t).count("1") * summe[t]
            if t == 0:
                break
            t = (t - 1) & s
        gesamt += genau
    return float(gesamt)


def wechsel_zu_nachbarn(bis: int = 40) -> int | None:
    """Kleinste Zugzahl q ≥ 5, ab der „Nachbarn“ bis `bis` Zügen häufiger zusammenhängt als Ziehen nach R."""
    v = verteilungen()
    vorn = [q for q in range(5, bis + 1) if p_zusammenhaengend(v[G.NACHBARN], q) > p_zusammenhaengend(v[G.R], q)]
    if not vorn or vorn != list(range(vorn[0], bis + 1)):
        return None
    return vorn[0]


def eps_je_kante_einmal() -> float:
    """ε, wenn bei 7 Zügen nach R jede Kante genau einmal gezogen wird (Gewichte 15/14 und 5/7)."""
    g = netz()
    r = W.kantenwiderstand(g)
    p = r / r.sum()
    w = 1.0 / (7 * p)
    B = W.weissung(g)
    ew = np.linalg.eigvalsh(B.T @ W.laplace(g.n, N.kantenfeld(g), w) @ B)
    return float(max(1 - ew[0], ew[-1] - 1))
