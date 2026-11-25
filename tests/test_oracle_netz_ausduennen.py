"""Orakel: jede Kerngröße auf einem **anderen Rechenweg** (DEMO-PLAYBOOK §12). Ein größerer Lauf mit denselben Prüfungen (mehrere hundert Netze) ist beim Bau
gelaufen; hier die kleine, schnelle Fassung.

* R je Kante: geerdeter Laplace in Brüchen (eigene Gauß-Elimination) und Anteil der Spannbäume mit der Kante (Aufzählung), gegen den verschobenen Laplace.
* ε: verallgemeinertes Eigenwertproblem auf den geerdeten Matrizen (`scipy.linalg.eigh`), gegen die Transformation mit B.
* Brücken: Entfernen und Zusammenhang prüfen, dazu `networkx.bridges`.
* Gemeinsame Nachbarn: Einträge von A².
* Zusammenhang gezogener Netze und Verlauf beim Streichen: eigene Vereinigungssuche bzw. `networkx`.
* Unverzerrtheit E[L_H] = L, Varianz (1 − p)/(q·p) und π: Aufzählung aller Zugfolgen in Brüchen.
* P(zusammenhängend) am Handnetz: Dynamik über die Menge gezogener Kanten.
"""

import itertools
from fractions import Fraction as F

import numpy as np
import pytest
from scipy.linalg import eigh as verallg_eigh

import adw_algorithm as A
import adw_experimente as X
import adw_hand as H
import adw_netze as N
import adw_regeln as G
import adw_streichen as ST
import adw_widerstand as W
from adw_rng import SplitMix64
from conftest import verbunden_eigen


def zufallsnetz(seed, n_max=8):
    """Kleines zusammenhängendes Zufallsnetz: zufälliger Baum plus weitere Kanten."""
    rng = SplitMix64(seed)
    n = 3 + rng.below(n_max - 2)
    kanten = {(rng.below(v), v) for v in range(1, n)}
    for _ in range(rng.below(2 * n)):
        a, b = rng.below(n), rng.below(n)
        if a != b:
            kanten.add((min(a, b), max(a, b)))
    return N.netz("Orakel", n, sorted(kanten))


def loese(Mx, b):
    n = len(Mx)
    Zl = [list(Mx[i]) + [b[i]] for i in range(n)]
    for s in range(n):
        piv = next(i for i in range(s, n) if Zl[i][s] != 0)
        Zl[s], Zl[piv] = Zl[piv], Zl[s]
        Zl[s] = [x / Zl[s][s] for x in Zl[s]]
        for i in range(n):
            if i != s and Zl[i][s] != 0:
                f = Zl[i][s]
                Zl[i] = [a - f * c for a, c in zip(Zl[i], Zl[s])]
    return [z[n] for z in Zl]


def laplace_bruch(n, kanten, gewichte):
    L = [[F(0)] * n for _ in range(n)]
    for (a, b), w in zip(kanten, gewichte):
        L[a][a] += w
        L[b][b] += w
        L[a][b] -= w
        L[b][a] -= w
    return L


def r_bruch(g, s, t):
    L = laplace_bruch(g.n, g.kanten, [F(1)] * len(g.kanten))
    rest = [i for i in range(g.n) if i != t]
    return loese([[L[i][j] for j in rest] for i in rest], [F(int(i == s)) for i in rest])[rest.index(s)]


@pytest.mark.parametrize("seed", range(30))
def test_widerstand_gegen_brueche(seed):
    g = zufallsnetz(seed)
    ist = W.kantenwiderstand(g)
    assert ist == pytest.approx([float(r_bruch(g, a, b)) for a, b in g.kanten], abs=1e-9)


@pytest.mark.parametrize("seed", range(10))
def test_widerstand_ist_der_anteil_der_spannbaeume(seed):
    g = zufallsnetz(100 + seed, 6)
    baeume = [t for t in itertools.combinations(range(len(g.kanten)), g.n - 1) if verbunden_eigen(g.n, [g.kanten[i] for i in t])]
    anteil = [sum(i in t for t in baeume) / len(baeume) for i in range(len(g.kanten))]
    assert W.kantenwiderstand(g) == pytest.approx(anteil, abs=1e-9)


@pytest.mark.parametrize("seed", range(40))
def test_eps_gegen_verallgemeinertes_eigenwertproblem(seed):
    g = zufallsnetz(200 + seed)
    k = N.kantenfeld(g)
    rng = SplitMix64(900 + seed)
    u = np.array([rng.random() for _ in range(3 * g.n)])
    p = W.kantenwiderstand(g)
    p = p / p.sum()
    z, w = A.eine_ziehung(g.n, k, W.weissung(g), N.quermaske(g), p, np.zeros(len(k), dtype=bool), u)
    L = np.array(laplace_bruch(g.n, g.kanten, [1] * len(g.kanten)), dtype=float)[:-1, :-1]
    LH = W.laplace(g.n, k, w)[:-1, :-1]
    ew = verallg_eigh(LH, L, eigvals_only=True)
    assert z.eps == pytest.approx(max(1 - ew[0], ew[-1] - 1), abs=1e-8)
    assert z.zerfallen == (not verbunden_eigen(g.n, k[w > 0]))
    assert z.behalten == pytest.approx(np.mean(w > 0))


@pytest.mark.parametrize("seed", range(60))
def test_bruecken_und_gemeinsame_nachbarn(seed):
    g = zufallsnetz(300 + seed, 10)
    brute = [not verbunden_eigen(g.n, [e for j, e in enumerate(g.kanten) if j != i]) for i in range(len(g.kanten))]
    assert G.bruecken(g).tolist() == brute
    A2 = N.adjazenz(g) @ N.adjazenz(g)
    assert G.gemeinsame_nachbarn(g).tolist() == [int(A2[a, b]) for a, b in g.kanten]


def test_bruecken_gegen_networkx():
    nx = pytest.importorskip("networkx")
    for seed in range(60):
        g = zufallsnetz(400 + seed, 14)
        soll = {tuple(sorted(e)) for e in nx.bridges(nx.Graph(list(g.kanten)))}
        assert {g.kanten[i] for i in np.flatnonzero(G.bruecken(g))} == soll


@pytest.mark.parametrize("seed", range(20))
def test_verlauf_beim_streichen_gegen_direktes_zaehlen(seed):
    g = zufallsnetz(500 + seed, 12)
    k = N.kantenfeld(g)
    folge = ST.reihenfolge_zufall(len(k), seed)
    ist = ST.verlauf(g.n, k, folge, len(k))
    for schritt in range(len(k) + 1):
        rest = [g.kanten[i] for i in range(len(k)) if i not in set(folge[:schritt].tolist())]
        eltern = list(range(g.n))

        def f(x):
            while eltern[x] != x:
                x = eltern[x]
            return x

        for a, b in rest:
            eltern[f(a)] = f(b)
        wurzeln = [f(i) for i in range(g.n)]
        assert ist[schritt] == pytest.approx(max(wurzeln.count(w) for w in set(wurzeln)) / g.n)


@pytest.mark.parametrize("seed", range(10))
def test_r_komponentenweise_auf_zerfallenem_netz(seed):
    a, b = zufallsnetz(600 + seed, 6), zufallsnetz(700 + seed, 6)
    kanten = list(a.kanten) + [(u + a.n, v + a.n) for u, v in b.kanten]
    ist = ST.r_komponentenweise(a.n + b.n, np.array(kanten))
    soll = [float(r_bruch(a, u, v)) for u, v in a.kanten] + [float(r_bruch(b, u, v)) for u, v in b.kanten]
    assert ist == pytest.approx(soll, abs=1e-9)


def test_neu_gerechnet_gegen_brueche_am_kleinen_netz():
    for seed in range(8):
        g = zufallsnetz(800 + seed, 6)
        anzahl = len(g.kanten) - (g.n - 1)
        folge = ST.reihenfolge_neu(g.n, N.kantenfeld(g), anzahl).tolist()
        rest = list(range(len(g.kanten)))
        for gewaehlt in folge:
            teil = N.netz("t", g.n, [g.kanten[i] for i in rest])
            werte = [r_bruch(teil, *g.kanten[i]) for i in rest]
            kleinstes = rest[min(range(len(rest)), key=lambda j: (werte[j], j))]
            assert gewaehlt == kleinstes
            rest.remove(gewaehlt)


def test_unverzerrt_und_varianz_ueber_alle_zugfolgen(hand):
    """q = 2 am Handnetz: alle 49 Folgen, in Brüchen gewichtet, mit den Gewichten des Kerns."""
    p = [F(2, 15)] * 3 + [F(1, 5)] + [F(2, 15)] * 3
    q = 2
    erwartung = [[F(0)] * 6 for _ in range(6)]
    m1, m2 = [0.0] * 7, [0.0] * 7
    for folge in itertools.product(range(7), repeat=q):
        w = p[folge[0]] * p[folge[1]]
        zahl = np.bincount(folge, minlength=7)
        gew = A.gewichte_zug(zahl, np.array([float(x) for x in p]), q, np.zeros(7, dtype=bool))
        bruch = [F(int(zahl[i])) / (q * p[i]) for i in range(7)]
        assert gew == pytest.approx([float(x) for x in bruch])
        L = laplace_bruch(6, hand.kanten, bruch)
        for a in range(6):
            for b in range(6):
                erwartung[a][b] += w * L[a][b]
        for i in range(7):
            m1[i] += float(w) * gew[i]
            m2[i] += float(w) * gew[i] ** 2
    assert erwartung == laplace_bruch(6, hand.kanten, [F(1)] * 7)
    for i in range(7):
        assert m1[i] == pytest.approx(1) and m2[i] - 1 == pytest.approx(float((1 - p[i]) / (q * p[i])))


def test_pi_ist_die_wahrscheinlichkeit_behalten_zu_werden():
    p = np.array([0.5, 0.3, 0.2])
    q = 3
    behalten = np.zeros(3)
    for folge in itertools.product(range(3), repeat=q):
        w = np.prod(p[list(folge)])
        behalten[list(set(folge))] += w
    assert 1.0 / A.gewichte_pi(np.ones(3, dtype=int), p, q) == pytest.approx(behalten)


def mengen_dynamik(p, q, m=7):
    vert = {0: 1.0}
    for _ in range(q):
        neu = {}
        for s, w in vert.items():
            for i in range(m):
                neu[s | (1 << i)] = neu.get(s | (1 << i), 0.0) + w * p[i]
        vert = neu
    return vert


@pytest.mark.parametrize("regel", H.HAND_REGELN)
def test_zusammenhang_am_handnetz_gegen_mengendynamik(regel, hand):
    p = H.verteilungen()[regel]
    for q in (5, 8, 12):
        vert = mengen_dynamik(p, q)
        soll = sum(w for s, w in vert.items() if verbunden_eigen(6, [hand.kanten[i] for i in range(7) if s >> i & 1]))
        assert H.p_zusammenhaengend(p, q) == pytest.approx(soll, abs=1e-10)
        assert H.tuer_nie(p, q) == pytest.approx(sum(w for s, w in vert.items() if not s >> 3 & 1), abs=1e-12)


@pytest.mark.parametrize("seed", range(6))
def test_zerfall_zaehlen_gegen_eigene_vereinigungssuche(seed):
    g = zufallsnetz(900 + seed, 12)
    v = X.vorbereite(g)
    q = A.zuege(g.n, 1)
    ist = X.zerfall_zaehlen(v, G.GLEICH, 1, 50, seed)
    u = X.zufallszahlen(seed, 50, q)
    kum = np.cumsum(v.verteilung(G.GLEICH).p)
    kum[-1] = 1.0
    soll = sum(not verbunden_eigen(g.n, [g.kanten[int(np.sum(kum <= x))] for x in zeile]) for zeile in u)
    assert ist == soll


def test_keine_quer_gegen_aufzaehlung():
    g = N.zwei_vollhaelften(3, 1)
    v = X.vorbereite(g)
    vt = v.verteilung(G.R)
    m = len(g.kanten)
    soll = sum(np.prod(vt.p[list(f)]) for f in itertools.product(range(m), repeat=3) if not v.quer[list(f)].any())
    assert X.keine_quer(vt, v.quer, 3) == pytest.approx(float(soll))
    assert X.keine_quer(v.verteilung(G.BRUECKEN), v.quer, 3) == 0.0
