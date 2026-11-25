"""Netzerzeuger: Bauart, Zählungen, Zusammenhang ohne Neuziehen."""

import numpy as np
import pytest

import adw_netze as N
import adw_scenario as S


def test_zwei_vollhaelften_bauart():
    g = N.zwei_vollhaelften(60, 3)
    assert g.n == 120 and len(g.kanten) == 2 * 1770 + 3
    quer = [g.kanten[i] for i in np.flatnonzero(N.quermaske(g))]
    assert quer == [(0, 60), (20, 80), (40, 100)]
    assert N.zwei_vollhaelften(60, 1).kanten.count((0, 60)) == 1


def test_die_netze_mit_zehn_enthalten_nicht_die_mit_drei():
    """Eigene Netzfamilie je k: keine Ergänzung."""
    drei = set(N.zwei_vollhaelften(60, 3).kanten)
    zehn = set(N.zwei_vollhaelften(60, 10).kanten)
    assert not drei <= zehn


@pytest.mark.parametrize("k", [3, 6])
def test_dreiecksfrei_voll(k):
    g = N.dreiecksfrei_voll(k)
    assert g.n == 120 and len(g.kanten) == 1800 + k and N.dreiecke(g) == 0
    enden = [x for i in np.flatnonzero(N.quermaske(g)) for x in g.kanten[i]]
    assert len(set(enden)) == 2 * k                       # lauter verschiedene Endknoten


@pytest.mark.parametrize("seed", range(40))
def test_dreiecksfreie_zufallshaelften_sind_nach_bauart_dreiecksfrei(seed):
    g = N.dreiecksfrei_zufall(20, 0.4, 3, seed)
    assert N.dreiecke(g) == 0 and N.ist_zusammenhaengend(g)
    enden = [x for i in np.flatnonzero(N.quermaske(g)) for x in g.kanten[i]]
    assert len(set(enden)) == len(enden) == 6


def test_dichte_haelften_haben_k_verschiedene_querverbindungen():
    g = N.dichte_haelften(100, 0.4, 10, 3)
    assert int(N.quermaske(g).sum()) == 10 and N.ist_zusammenhaengend(g) and N.dreiecke(g) > 0


def test_gitterhallen():
    g = N.zwei_gitterhallen(10)
    assert g.n == 200 and len(g.kanten) == 2 * 180 + 1 and N.dreiecke(g) == 0
    assert [g.kanten[i] for i in np.flatnonzero(N.quermaske(g))] == [(59, 150)]


def test_groesste_komponente_nimmt_die_haelften_mit():
    g = N.netz("t", 5, [(0, 1), (1, 2), (3, 4)], haelfte=(0, 0, 1, 1, 1))
    t = N.groesste_komponente(g)
    assert t.n == 3 and t.kanten == ((0, 1), (1, 2)) and t.haelfte == (0, 0, 1)


def test_ungueltige_netze():
    with pytest.raises(ValueError):
        N.netz("t", 3, [(0, 0)])
    with pytest.raises(ValueError):
        N.netz("t", 3, [(0, 1), (1, 0)])
    with pytest.raises(ValueError):
        N.netz("t", 3, [(0, 1)], haelfte=(0, 1))
    with pytest.raises(ValueError):
        N.zwei_vollhaelften(5, 6)


def test_knotenpunktnetz_und_punktnetz():
    g = N.knotenpunktnetz(200, 20, 4)
    assert g.n == 200 and len(g.kanten) == 20 * 180 and N.ist_zusammenhaengend(g)
    p = N.punktnetz(200, 40, 4)
    assert len(p.kanten) <= 4000 and N.ist_zusammenhaengend(p)


@pytest.mark.parametrize("i", range(5))
def test_strassennetz(i):
    g = N.strassennetz(150, 2.8, i)
    assert g.n == 150 and len(g.kanten) == 210 and N.ist_zusammenhaengend(g)


@pytest.mark.parametrize("schluessel", S.NETZ_SCHLUESSEL)
def test_jede_familie_ist_zusammenhaengend_und_hoechstens_200_knoten(schluessel):
    g = S.baue(schluessel, 314, 0)
    assert N.ist_zusammenhaengend(g) and 2 <= g.n <= 200
    assert bool(N.quermaske(g).any()) == S.FAMILIEN[schluessel].engpass


def test_gleicher_seed_gleiches_netz_anderer_seed_anderes():
    assert S.baue("dicht3", 1).kanten == S.baue("dicht3", 1).kanten
    assert S.baue("dicht3", 1).kanten != S.baue("dicht3", 2).kanten
