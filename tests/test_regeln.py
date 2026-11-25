"""Die Ziehregeln an kleinen Netzen mit Handwerten."""

import numpy as np
import pytest

import adw_netze as N
import adw_regeln as G
import adw_widerstand as W


def test_bruecken_am_handnetz_ist_nur_die_tuer(hand):
    assert G.bruecken(hand).tolist() == [False, False, False, True, False, False, False]


def test_bruecken_baum_alle_kreis_keine():
    baum = N.netz("Weg", 5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    kreis = N.netz("Kreis", 5, [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)])
    assert G.bruecken(baum).all() and not G.bruecken(kreis).any()
    assert int(G.bruecken(N.zwei_vollhaelften(8, 1)).sum()) == 1
    assert int(G.bruecken(N.zwei_vollhaelften(8, 2)).sum()) == 0


def test_brueckensuche_laesst_bruecken_fest_und_zieht_den_rest_gleich(hand):
    v = G.bruecken_fest(G.bruecken(hand))
    assert v.fest.tolist() == [False, False, False, True, False, False, False]
    assert v.p[3] == 0 and v.p[[0, 1, 2, 4, 5, 6]] == pytest.approx([1 / 6] * 6)


def test_gemeinsame_nachbarn_und_nachbarregel_am_handnetz(hand):
    gem = G.gemeinsame_nachbarn(hand)
    assert gem.tolist() == [1, 1, 1, 0, 1, 1, 1]
    # Gewichte 1/2 auf den Dreieckskanten, 1 auf der Tür: Summe 4
    assert G.nach_nachbarn(gem).p == pytest.approx([1 / 8] * 3 + [1 / 4] + [1 / 8] * 3)
    assert G.mischung(gem).p == pytest.approx(0.5 / 7 + 0.5 * G.nach_nachbarn(gem).p)


def test_ohne_dreiecke_ist_nachbarn_bitgleich_gleichverteilt():
    g = N.dreiecksfrei_voll(3)
    gem = G.gemeinsame_nachbarn(g)
    assert not gem.any()
    gleich = G.gleichverteilt(len(g.kanten)).p
    assert np.array_equal(G.nach_nachbarn(gem).p, gleich) and np.array_equal(G.mischung(gem).p, gleich)


def test_ohne_bruecken_ist_die_brueckensuche_bitgleich_gleichverteilt():
    g = N.zwei_vollhaelften(20, 3)
    v = G.bruecken_fest(G.bruecken(g))
    assert not v.fest.any() and np.array_equal(v.p, G.gleichverteilt(len(g.kanten)).p)


def test_waldnummern_sind_waelder_und_gierig():
    g = N.zwei_vollhaelften(10, 2)
    nummer = G.waldnummern(g, 5)
    assert nummer.min() == 1
    for j in range(1, nummer.max() + 1):
        teil = N.netz("Wald", g.n, [g.kanten[i] for i in np.flatnonzero(nummer == j)])
        komponenten = int(N.komponenten(teil).max()) + 1
        assert len(teil.kanten) == g.n - komponenten            # ein Wald: Kanten = Knoten − Komponenten
    assert int((nummer == 1).sum()) == g.n - 1                    # der erste Wald ist ein Spannbaum


def test_waldnummern_am_baum_sind_alle_eins_und_haengen_am_seed():
    baum = N.netz("Stern", 5, [(0, i) for i in range(1, 5)])
    assert G.waldnummern(baum, 1).tolist() == [1, 1, 1, 1]
    g = N.zwei_vollhaelften(10, 2)
    assert not np.array_equal(G.waldnummern(g, 1), G.waldnummern(g, 2))


def test_waelderregel_gewichtet_nach_waldnummer():
    v = G.nach_wald(np.array([1, 4, 1]), 0.5)
    assert v.p == pytest.approx([0.4, 0.2, 0.4])
    assert G.nach_wald(np.array([1, 4]), 1.5).p == pytest.approx([8 / 9, 1 / 9])


def test_ziehen_nach_widerstand_ist_proportional_zu_r(hand):
    r = W.kantenwiderstand(hand)
    assert G.nach_widerstand(r).p == pytest.approx(r / 5)


@pytest.mark.parametrize("regel", G.REGELN)
def test_jede_regel_ist_eine_verteilung(regel):
    g = N.dichte_haelften(30, 0.4, 3, 11)
    v = G.verteilung(regel, g, W.kantenwiderstand(g), 3)
    assert v.p.sum() == pytest.approx(1) and (v.p >= 0).all() and v.p[v.fest].sum() == 0


def test_unbekannte_regel(hand):
    with pytest.raises(ValueError):
        G.verteilung("magie", hand, W.kantenwiderstand(hand), 0)
