"""Netze: einfach, ungerichtet, mit Koordinaten für die Karte und (bei Netzen aus zwei Teilen) der Hälfte je Knoten (ohne Streamlit; numpy, für das
straßenähnliche Netz scipy).

Grundlage: Kopie des gemeinsamen Bausteins `wdn_netze` der Demo „Widerstand als Netzmaß“ (kopieren, nicht importieren), gekürzt auf die hier gebrauchten Netze
und ergänzt um die Netze „zwei Hälften mit Querverbindungen“.

Netze:
* Handnetz „zwei Hallen“: Dreiecke {0, 1, 2} und {3, 4, 5}, eine Tür 2–3.
* Zwei vollständige Hälften K_s mit k Querverbindungen: Querverbindung i verbindet den Knoten i·(s // k) links mit demselben rechts. Eine eigene Netzfamilie je k.
* Zwei dichte Zufallshälften mit k zufälligen, verschiedenen Querverbindungen.
* Zwei dreiecksfreie Hälften, je vollständig bipartit K_{30,30}, mit k Querverbindungen (Knoten 10·i links mit demselben rechts).
* Zwei dreiecksfreie Zufallshälften (je bipartit s + s) mit k zufälligen Querverbindungen mit lauter verschiedenen Endknoten (so entsteht kein Dreieck).
* Zwei Gitterhallen a×a mit Türen; vollständiges Netz; dichtes Zufallsnetz; dichtes Punktnetz in der Ebene; Netz mit Knotenpunkten (Barabási-Albert);
  straßenähnliches Netz (ausgedünnte Delaunay-Triangulierung).
Netze werden nie neu gezogen, bis sie zusammenhängen: es bleibt die größte Zusammenhangskomponente.
"""

from dataclasses import dataclass

import numpy as np

from adw_rng import SplitMix64
from adw_zufall import BlockZufall


@dataclass(frozen=True)
class Netz:
    name: str
    n: int
    kanten: tuple          # sortierte Paare (u, v) mit u < v
    pos: tuple             # (x, y) je Knoten, nur für die Karte
    haelfte: tuple = ()    # 0 oder 1 je Knoten bei Netzen aus zwei Hälften, sonst leer


def netz(name: str, n: int, kanten, pos=None, haelfte=()) -> Netz:
    """Netz aus einer Kantenliste; Schleifen, Doppelkanten und Knoten außerhalb 0 … n−1 werden abgewiesen."""
    paare = []
    for u, v in kanten:
        u, v = int(u), int(v)
        if u == v or not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"ungültige Kante ({u}, {v}) bei {n} Knoten")
        paare.append((min(u, v), max(u, v)))
    if len(set(paare)) != len(paare):
        raise ValueError("doppelte Kante")
    if pos is None:
        winkel = 2 * np.pi * np.arange(n) / max(n, 1)
        pos = tuple((float(np.cos(w)), float(np.sin(w))) for w in winkel)
    haelfte = tuple(int(h) for h in haelfte)
    if haelfte and len(haelfte) != n:
        raise ValueError("je Knoten eine Hälfte")
    return Netz(name, n, tuple(sorted(paare)), tuple(pos), haelfte)


def kantenfeld(g: Netz) -> np.ndarray:
    """Kanten als m×2-Feld (auch bei m = 0)."""
    return np.array(g.kanten, dtype=np.int64).reshape(-1, 2)


def adjazenz(g: Netz) -> np.ndarray:
    A = np.zeros((g.n, g.n))
    k = kantenfeld(g)
    A[k[:, 0], k[:, 1]] = 1.0
    A[k[:, 1], k[:, 0]] = 1.0
    return A


def grade(g: Netz) -> np.ndarray:
    return np.bincount(kantenfeld(g).ravel(), minlength=g.n).astype(np.int64)


def nachbarn(g: Netz) -> list:
    nb = [[] for _ in range(g.n)]
    for u, v in g.kanten:
        nb[u].append(v)
        nb[v].append(u)
    return [sorted(x) for x in nb]


def komponenten(g: Netz) -> np.ndarray:
    """Nummer der Zusammenhangskomponente je Knoten (Tiefensuche)."""
    nb = nachbarn(g)
    nummer = np.full(g.n, -1, dtype=np.int64)
    k = 0
    for start in range(g.n):
        if nummer[start] >= 0:
            continue
        nummer[start] = k
        front = [start]
        while front:
            x = front.pop()
            for w in nb[x]:
                if nummer[w] < 0:
                    nummer[w] = k
                    front.append(w)
        k += 1
    return nummer


def ist_zusammenhaengend(g: Netz) -> bool:
    return g.n > 0 and int(komponenten(g).max()) == 0


def groesste_komponente(g: Netz) -> Netz:
    """Das Teilnetz auf der größten Zusammenhangskomponente (bei Gleichstand die mit der kleinsten Knotennummer); Knoten werden neu nummeriert."""
    nummer = komponenten(g)
    gross = int(np.bincount(nummer).argmax())
    alt = np.flatnonzero(nummer == gross)
    if len(alt) == g.n:
        return g
    neu = np.full(g.n, -1, dtype=np.int64)
    neu[alt] = np.arange(len(alt))
    kanten = [(neu[u], neu[v]) for u, v in g.kanten if neu[u] >= 0]
    return netz(g.name, len(alt), kanten, [g.pos[i] for i in alt], [g.haelfte[i] for i in alt] if g.haelfte else ())


def quermaske(g: Netz) -> np.ndarray:
    """Je Kante: verbindet sie die zwei Hälften? (Netze ohne Hälften: nirgends.)"""
    if not g.haelfte:
        return np.zeros(len(g.kanten), dtype=bool)
    h = np.array(g.haelfte)
    k = kantenfeld(g)
    return h[k[:, 0]] != h[k[:, 1]]


def dreiecke(g: Netz) -> int:
    """Zahl der Dreiecke (Spur von A³ durch 6)."""
    A = adjazenz(g)
    return int(round(float(np.trace(A @ A @ A)) / 6))


# ----------------------------------------------------------------------------------------------------------------------------------
# Handnetz, vollständige Netze, Gitterhallen
# ----------------------------------------------------------------------------------------------------------------------------------

HANDNETZ_POS = ((0.0, 1.4), (0.0, 0.0), (1.2, 0.7), (2.8, 0.7), (4.0, 0.0), (4.0, 1.4))
HANDNETZ_KANTEN = ((0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5))


def handnetz() -> Netz:
    """Dreiecke {0,1,2} und {3,4,5}, Tür 2–3."""
    return netz("Handnetz zwei Hallen", 6, HANDNETZ_KANTEN, HANDNETZ_POS, (0, 0, 0, 1, 1, 1))


def vollstaendig(n: int) -> Netz:
    return netz(f"vollständiges Netz mit {n} Knoten", n, [(u, v) for u in range(n) for v in range(u + 1, n)])


def _gitterkanten(a: int, versatz: int) -> list:
    kanten = []
    for z in range(a):
        for s in range(a):
            u = versatz + z * a + s
            if s + 1 < a:
                kanten.append((u, u + 1))
            if z + 1 < a:
                kanten.append((u, u + a))
    return kanten


def zwei_gitterhallen(a: int) -> Netz:
    """Zwei Gitter a×a mit einer Tür in Zeile a // 2."""
    if a < 2:
        raise ValueError("a mindestens 2")
    z = a // 2
    kanten = _gitterkanten(a, 0) + _gitterkanten(a, a * a) + [(z * a + a - 1, a * a + z * a)]
    pos = [(float(s + h * (a + 1)), float(a - 1 - r)) for h in range(2) for r in range(a) for s in range(a)]
    return netz(f"zwei Gitterhallen {a}×{a} mit einer Tür", 2 * a * a, kanten, pos, [0] * (a * a) + [1] * (a * a))


# ----------------------------------------------------------------------------------------------------------------------------------
# Netze aus zwei Hälften
# ----------------------------------------------------------------------------------------------------------------------------------

def _zwei_kreise(h: int) -> list:
    winkel = 2 * np.pi * np.arange(h) / h
    return [(float(np.cos(w)), float(np.sin(w))) for w in winkel] + [(float(2.8 - np.cos(w)), float(np.sin(w))) for w in winkel]


def zwei_vollhaelften(s: int, k: int) -> Netz:
    """Zwei vollständige Hälften K_s; Querverbindung i verbindet den Knoten i·(s // k) links mit demselben rechts."""
    if not 1 <= k <= s:
        raise ValueError("1 bis s Querverbindungen")
    innen = [(u, v) for u in range(s) for v in range(u + 1, s)]
    kanten = innen + [(u + s, v + s) for u, v in innen] + [(i * (s // k), s + i * (s // k)) for i in range(k)]
    return netz(f"zwei vollständige Hälften K{s} mit {k} Querverbindungen", 2 * s, kanten, _zwei_kreise(s), [0] * s + [1] * s)


def _zufallspaare_unabhaengig(n: int, wahrscheinlichkeit, rng: BlockZufall) -> list:
    I, J = np.triu_indices(n, 1)
    wahl = rng.random(len(I)) < wahrscheinlichkeit
    return list(zip(I[wahl].tolist(), J[wahl].tolist()))


def dichte_haelften(h: int, p: float, k: int, seed: int) -> Netz:
    """Zwei Zufallshälften mit je h Knoten (jedes Paar innen mit Wahrscheinlichkeit p) und k verschiedenen zufälligen Querverbindungen."""
    if not 1 <= k <= h * h:
        raise ValueError("1 bis h² Querverbindungen")
    kanten = []
    for halb in (0, 1):
        kanten += [(a + halb * h, b + halb * h) for a, b in _zufallspaare_unabhaengig(h, p, BlockZufall(seed + halb))]
    rng = SplitMix64(seed + 2)
    quer = set()
    while len(quer) < k:
        quer.add((rng.below(h), h + rng.below(h)))
    return groesste_komponente(netz("zwei dichte Zufallshälften", 2 * h, kanten + sorted(quer), _zwei_kreise(h), [0] * h + [1] * h))


def dreiecksfrei_voll(k: int, s: int = 30) -> Netz:
    """Zwei Hälften, je vollständig bipartit K_{s,s}; Querverbindung i verbindet den Knoten 10·i links mit demselben rechts (verschiedene Endknoten)."""
    if not 1 <= k <= (2 * s) // 10:
        raise ValueError("zu viele Querverbindungen für diese Seitengröße")
    h = 2 * s
    innen = [(i, s + j) for i in range(s) for j in range(s)]
    kanten = innen + [(u + h, v + h) for u, v in innen] + [(10 * i, h + 10 * i) for i in range(k)]
    return netz(f"zwei dreiecksfreie Hälften (je K{s},{s}) mit {k} Querverbindungen", 2 * h, kanten, _zwei_kreise(h), [0] * h + [1] * h)


def dreiecksfrei_zufall(s: int, p: float, k: int, seed: int) -> Netz:
    """Zwei zufällige bipartite Hälften (je s + s Knoten, Kantenwahrscheinlichkeit p) mit k zufälligen Querverbindungen.

    Jeder Knoten ist Endknoten höchstens einer Querverbindung: ein Dreieck mit zwei Querverbindungen bräuchte einen gemeinsamen Endknoten, also ist das
    Netz nach Bauart dreiecksfrei (nichts wird verworfen und neu gezogen)."""
    h = 2 * s
    if not 1 <= k <= h:
        raise ValueError("1 bis 2s Querverbindungen")
    kanten = []
    for halb in (0, 1):
        wahl = BlockZufall(seed + halb).random(s * s) < p
        kanten += [(halb * h + int(i) // s, halb * h + s + int(i) % s) for i in np.flatnonzero(wahl)]
    rng = SplitMix64(seed + 2)
    links, rechts = list(range(h)), list(range(h, 2 * h))
    rng.shuffle(links)
    rng.shuffle(rechts)
    kanten += list(zip(links[:k], rechts[:k]))
    return groesste_komponente(netz("zwei dreiecksfreie Zufallshälften", 2 * h, kanten, _zwei_kreise(h), [0] * h + [1] * h))


# ----------------------------------------------------------------------------------------------------------------------------------
# Netze ohne Engpass und straßenähnliches Netz
# ----------------------------------------------------------------------------------------------------------------------------------

def zufallsnetz(n: int, p: float, seed: int) -> Netz:
    """Jedes Knotenpaar ist unabhängig mit Wahrscheinlichkeit p verbunden (Erdős-Rényi), dann die größte Komponente."""
    return groesste_komponente(netz("dichtes Zufallsnetz", n, _zufallspaare_unabhaengig(n, p, BlockZufall(seed))))


def punktnetz(n: int, grad: float, seed: int) -> Netz:
    """n gleichverteilte Punkte im Quadrat; verbunden sind die kürzesten Paare, bis der mittlere Grad erreicht ist; dann die größte Komponente."""
    P = BlockZufall(seed).random(2 * n).reshape(n, 2)
    dx = P[:, 0][:, None] - P[:, 0][None, :]
    dy = P[:, 1][:, None] - P[:, 1][None, :]
    D2 = dx * dx + dy * dy
    I, J = np.triu_indices(n, 1)
    m = min(int(round(grad * n / 2)), len(I))
    wahl = np.argsort(D2[I, J], kind="stable")[:m]
    pos = [(float(x), float(y)) for x, y in P]
    return groesste_komponente(netz("dichtes Punktnetz in der Ebene", n, list(zip(I[wahl].tolist(), J[wahl].tolist())), pos))


def knotenpunktnetz(n: int, m: int, seed: int) -> Netz:
    """Anschluss nach dem Grad (Barabási-Albert): jeder neue Knoten verbindet sich mit m vorhandenen, die ersten m Ziele sind die Knoten 0 … m−1."""
    if not 1 <= m < n:
        raise ValueError("1 ≤ m < n")
    rng = SplitMix64(seed)
    ziele = list(range(m))
    liste, kanten = [], []
    for v in range(m, n):
        kanten += [(u, v) for u in ziele]
        liste += ziele + [v] * m
        wahl = set()
        while len(wahl) < m:
            wahl.add(liste[rng.below(len(liste))])
        ziele = sorted(wahl)
    return groesste_komponente(netz("Netz mit Knotenpunkten", n, kanten))


def _finde(eltern, x):
    while eltern[x] != x:
        eltern[x] = eltern[eltern[x]]
        x = eltern[x]
    return x


def _ausduennen(n: int, kanten: list, ziel_m: int, rng: SplitMix64) -> list:
    """Erst ein Spannwald in zufälliger Reihenfolge (so bleibt der Zusammenhang), dann weitere Kanten bis `ziel_m`."""
    reihe = list(range(len(kanten)))
    rng.shuffle(reihe)
    eltern = list(range(n))
    wald, rest = [], []
    for i in reihe:
        a, b = kanten[i]
        ra, rb = _finde(eltern, a), _finde(eltern, b)
        if ra != rb:
            eltern[ra] = rb
            wald.append((a, b))
        else:
            rest.append((a, b))
    return wald + rest[: max(0, ziel_m - len(wald))]


def strassennetz(n: int, grad: float, seed: int) -> Netz:
    """Zufallspunkte im Quadrat, Delaunay-Triangulierung, zufällig ausgedünnt bis zum mittleren Grad."""
    from scipy.spatial import Delaunay

    P = BlockZufall(seed).random(2 * n).reshape(n, 2)
    kanten = set()
    for s in Delaunay(P).simplices:
        for i, j in ((0, 1), (1, 2), (0, 2)):
            a, b = int(s[i]), int(s[j])
            kanten.add((min(a, b), max(a, b)))
    duenn = _ausduennen(n, sorted(kanten), int(round(grad * n / 2)), SplitMix64(seed + 1))
    return groesste_komponente(netz("straßenähnliches Netz", n, duenn, [(float(x), float(y)) for x, y in P]))
