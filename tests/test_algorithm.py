"""Der Kern am Handnetz „zwei Hallen“ mit einer Tür: jeder Erwartungswert ist von Hand bzw. in Brüchen gerechnet (siehe README, „Verifikation“)."""

from fractions import Fraction as F

import numpy as np
import pytest

import adw_algorithm as A
import adw_hand as H
import adw_netze as N
import adw_regeln as G
import adw_widerstand as W

TUER = 3   # Kante 2–3 in der Kantenfolge 01, 02, 12, 23, 34, 35, 45


def spektrum(g, w):
    k = N.kantenfeld(g)
    return A.spektrum(W.weissung(g), k, np.asarray(w, dtype=float), A.ist_zusammenhaengend(g.n, k[np.asarray(w) > 0]))


def test_kantenfolge(hand):
    assert hand.kanten == ((0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5))
    assert hand.kanten[TUER] == (2, 3)


def test_widerstand_je_kante_und_gradterm_kehren_sich_an_der_tuer_um(hand):
    r, gt = W.kantenwiderstand(hand), W.grad_term(hand)
    assert r == pytest.approx([2 / 3] * 3 + [1] + [2 / 3] * 3)
    assert gt == pytest.approx([1, 5 / 6, 5 / 6, 2 / 3, 5 / 6, 5 / 6, 1])
    assert r.sum() == pytest.approx(5)                      # Foster: n − 1
    assert gt.sum() == pytest.approx(6)                     # Summe der Gradterme = n
    assert r[TUER] == r.max() and gt[TUER] == gt.min()


def test_ziehwahrscheinlichkeiten_der_tuer(hand):
    v = H.verteilungen()
    soll = {G.R: F(1, 5), G.GLEICH: F(1, 7), G.GRADTERM: F(1, 9), G.NACHBARN: F(1, 4)}
    for regel, wert in soll.items():
        assert v[regel][TUER] == pytest.approx(float(wert), abs=1e-12)
        assert v[regel].sum() == pytest.approx(1)


@pytest.mark.parametrize("regel,soll", [(G.R, 0.1074), (G.GLEICH, 0.2141), (G.GRADTERM, 0.3079), (G.NACHBARN, 0.0563)])
def test_tuer_in_zehn_zuegen_nie(regel, soll):
    assert round(H.tuer_nie(H.verteilungen()[regel], 10), 4) == soll


@pytest.mark.parametrize("q,soll", [(10, (0.6619, 0.6166, 0.5544, 0.6559)), (21, (0.9820, 0.9557, 0.9118, 0.9836))])
def test_wahrscheinlichkeit_dass_das_handnetz_zusammenhaengt(q, soll):
    v = H.verteilungen()
    assert tuple(round(H.p_zusammenhaengend(v[r], q), 4) for r in (G.R, G.GLEICH, G.GRADTERM, G.NACHBARN)) == soll


def test_ordnung_von_5_bis_40_zuegen_und_wechsel_bei_15():
    v = H.verteilungen()
    for q in range(5, 41):
        r, gleich, gt = (H.p_zusammenhaengend(v[x], q) for x in (G.R, G.GLEICH, G.GRADTERM))
        assert r > gleich > gt, q
    assert H.wechsel_zu_nachbarn() == 15
    assert H.p_zusammenhaengend(v[G.R], 4) == pytest.approx(0, abs=1e-12)    # mit 4 Zügen nie: 5 Kanten nötig


def test_jede_kante_einmal_gibt_eps_zwei_siebtel(hand):
    p = W.kantenwiderstand(hand) / 5
    w = A.gewichte_zug(np.ones(7, dtype=int), p, 7, np.zeros(7, dtype=bool))
    assert w == pytest.approx([15 / 14] * 3 + [5 / 7] + [15 / 14] * 3)
    lmin, lmax = spektrum(hand, w)
    assert (lmin, lmax) == pytest.approx((5 / 7, 15 / 14))
    assert A.eps_aus(lmin, lmax) == pytest.approx(2 / 7)
    assert H.eps_je_kante_einmal() == pytest.approx(2 / 7)


def test_zerfallene_ziehung_hat_eps_ueber_eins_ohne_deckel(hand):
    """q = 10 nach R: Kante 0–1 sechsmal, 1–2, 3–4, 3–5, 4–5 je einmal, die Tür nie. Gewicht 9/2 auf 0–1."""
    zahl = np.array([6, 0, 1, 0, 1, 1, 1])
    p = W.kantenwiderstand(hand) / 5
    w = A.gewichte_zug(zahl, p, 10, np.zeros(7, dtype=bool))
    assert w[0] == pytest.approx(9 / 2)
    lmin, lmax = spektrum(hand, w)
    assert lmin == 0.0
    assert round(A.eps_aus(lmin, lmax), 3) == 2.142          # größter Eigenwert 3,142
    assert A.eps_aus(lmin, lmax) >= 9 / 4 - 1                # Indikator von Knoten 0: Quotient 9/4


def test_eine_dreieckskante_gestrichen_beste_skala(hand):
    w = np.ones(7)
    w[0] = 0
    lmin, lmax = spektrum(hand, w)
    assert (lmin, lmax) == pytest.approx((1 / 3, 1))
    assert A.beste_skala_eps(lmin, lmax) == pytest.approx(0.5)
    assert A.eps_skala(lmin, lmax, 1.5) == pytest.approx(0.5)
    raster = min(A.eps_skala(lmin, lmax, s) for s in np.linspace(0.5, 3, 2501))
    assert raster == pytest.approx(0.5, abs=1e-3)


def test_ziehe_zahlen_von_hand():
    p = np.array([0.2, 0.3, 0.5])
    u = np.array([0.0, 0.1999, 0.2, 0.4999, 0.5, 0.999999])
    assert A.ziehe_zahlen(p, u).tolist() == [2, 2, 2]


def test_kanten_ohne_wahrscheinlichkeit_werden_nie_gezogen():
    p = np.array([0.5, 0.0, 0.5, 0.0])
    u = np.linspace(0, 1, 1001)[:-1]
    z = A.ziehe_zahlen(p, u)
    assert z[1] == 0 and z[3] == 0 and z.sum() == 1000
    assert A.ziehe_zahlen(np.zeros(3), u).tolist() == [0, 0, 0]


def test_feste_kanten_haben_gewicht_eins():
    w = A.gewichte_zug(np.array([0, 3]), np.array([0.0, 1.0]), 3, np.array([True, False]))
    assert w.tolist() == [1.0, 1.0]


def test_gewichte_pi_von_hand():
    """p = (0,5; 0,5), q = 2: π = 1 − 0,25 = 0,75, Gewicht 4/3; nie gezogene Kanten bekommen 0."""
    assert A.gewichte_pi(np.array([2, 0]), np.array([0.5, 0.5]), 2) == pytest.approx([4 / 3, 0])
    assert A.gewichte_pi(np.array([3]), np.array([1.0]), 3) == pytest.approx([1])


def test_zahl_der_zuege():
    assert A.zuege(120, 2) == 1149 and A.zuege(120, 4) == 2298 and A.zuege(200, 2) == 2119 and A.zuege(150, 0.5) == 376


def test_sammle_und_kennzahlen():
    z = A.sammle([A.Ziehung(False, 0.5, 0.2, 0.1), A.Ziehung(True, 1.5, 0.4, 0.9), A.Ziehung(False, 0.7, 0.3, 0.2)])
    k = z.kennzahlen()
    assert (k["zerfallen"], k["ziehungen"], k["eps_median"], k["eps_max"], k["quer_median"]) == (1, 3, 0.7, 1.5, 0.2)
    assert k["behalten"] == pytest.approx(0.3)
