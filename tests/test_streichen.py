"""Streichen ohne neue Gewichte: Handnetz und Zählregeln."""

import numpy as np
import pytest

import adw_netze as N
import adw_streichen as ST
from conftest import verbunden_eigen


def test_einmal_gerechnet_haengt_knoten_null_ab(hand):
    k = N.kantenfeld(hand)
    r = ST.r_komponentenweise(6, k)
    folge = ST.reihenfolge_einmal(r)
    assert folge[:2].tolist() == [0, 1]                       # gleiches R = 2/3: kleinerer Index zuerst
    assert ST.verlauf(6, k, folge, 2).tolist() == pytest.approx([1, 1, 5 / 6])


def test_sechs_von_fuenfzehn_paaren_gleichrangiger_kanten_trennen(hand):
    gleich = [i for i in range(7) if i != 3]
    trennt = sum(not verbunden_eigen(6, [hand.kanten[x] for x in range(7) if x not in (a, b)])
                 for i, a in enumerate(gleich) for b in gleich[i + 1:])
    assert trennt == 6


def test_neu_gerechnet_bleibt_ein_spannbaum(hand):
    k = N.kantenfeld(hand)
    folge = ST.reihenfolge_neu(6, k, 2)
    rest = [i for i in range(7) if i not in folge.tolist()]
    assert len(rest) == 5 and verbunden_eigen(6, k[rest])
    assert ST.r_komponentenweise(6, k[rest]) == pytest.approx(np.ones(5))


def test_groesstes_r_zuerst(hand):
    r = ST.r_komponentenweise(6, N.kantenfeld(hand))
    assert ST.reihenfolge_einmal(r, True)[0] == 3


def test_anzahl_bei():
    assert ST.anzahl_bei(210, 10) == 21 and ST.anzahl_bei(210, 25) == 52 and ST.anzahl_bei(210, 5) == 10


def test_alle_folgen_und_werte_bei():
    g = N.strassennetz(60, 2.8, 9)
    f = ST.alle_folgen(g, 25, 5, 1)
    assert f["m"] == len(g.kanten) and f["kmax"] == ST.anzahl_bei(len(g.kanten), 25)
    assert f["verlauf"][ST.ZUFAELLIG].shape == (5, f["kmax"] + 1)
    w = ST.werte_bei(f, 10)
    assert w[ST.KLEIN_NEU] == (1.0, 1.0)
    for name in ST.FOLGEN:
        assert 0 < w[name][0] <= 1 and 0 <= w[name][1] <= 1


def test_zufallsfolge_ist_eine_permutation():
    f = ST.reihenfolge_zufall(30, 7)
    assert sorted(f.tolist()) == list(range(30)) and ST.reihenfolge_zufall(30, 7).tolist() == f.tolist()
