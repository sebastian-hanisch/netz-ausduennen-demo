"""Randfälle."""

import numpy as np
import pytest

import adw_algorithm as A
import adw_experimente as X
import adw_netze as N
import adw_regeln as G
import adw_streichen as ST
import adw_widerstand as W


def test_weniger_als_n_minus_eins_zuege_zerfaellt_immer(hand):
    v = X.vorbereite(hand)
    assert X.zerfall_zaehlen(v, G.R, 0.2, 200, 3) == 200                 # q = 2 < 5
    assert A.zuege(6, 0.2) == 2


def test_unzusammenhaengender_eingang_gibt_fehler():
    g = N.netz("zwei Teile", 4, [(0, 1), (2, 3)])
    for f in (W.kantenwiderstand, W.weissung, W.pseudoinverse):
        with pytest.raises(ValueError):
            f(g)


def test_ein_knoten():
    with pytest.raises(ValueError):
        W.kantenwiderstand(N.netz("Punkt", 1, []))


def test_eine_kante():
    g = N.netz("Leitung", 2, [(0, 1)])
    assert W.kantenwiderstand(g) == pytest.approx([1])
    v = X.vorbereite(g)
    z, w = A.eine_ziehung(2, v.kanten, v.B, v.quer, np.array([1.0]), np.zeros(1, dtype=bool), np.array([0.3, 0.9]))
    assert not z.zerfallen and w == pytest.approx([1]) and z.eps == pytest.approx(0, abs=1e-12)


def test_baum_mit_brueckensuche_bleibt_ganz():
    baum = N.netz("Weg", 5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    v = X.vorbereite(baum)
    vt = v.verteilung(G.BRUECKEN)
    assert vt.fest.all() and vt.p.sum() == 0
    z, w = A.eine_ziehung(5, v.kanten, v.B, v.quer, vt.p, vt.fest, np.array([0.5, 0.1]))
    assert not z.zerfallen and z.eps == pytest.approx(0, abs=1e-10) and w.tolist() == [1.0] * 4


def test_gar_keine_kante_behalten(hand):
    v = X.vorbereite(hand)
    lmin, lmax = A.spektrum(v.B, v.kanten, np.zeros(7), False)
    assert (lmin, lmax) == (0.0, 0.0) and A.eps_aus(lmin, lmax) == 1.0
    assert A.beste_skala_eps(0.0, 0.0) == 1.0


def test_beste_skala_bei_zerfallenem_netz_ist_genau_eins():
    assert A.beste_skala_eps(0.0, 3.7) == pytest.approx(1.0)


def test_zu_wenige_kanten_sind_nie_zusammenhaengend():
    assert not A.ist_zusammenhaengend(5, np.array([[0, 1]]))


def test_vier_gewichtungen_bei_zerfallener_ziehung(hand):
    v = X.vorbereite(hand)
    zerfallen, eps, behalten, _ = X.vier_gewichtungen(v, np.full(10, 0.01))      # nur Kante 0–1
    assert zerfallen and behalten == pytest.approx(1 / 7)
    assert all(e >= 1 - 1e-12 for e in eps.values())


def test_r_gegen_gradterm_ohne_haelften():
    v = X.vorbereite(N.vollstaendig(10))
    rg = X.r_gegen_gradterm(v)
    assert "anzahl_quer" not in rg
    assert rg["rel_median"] == pytest.approx(abs(2 / 10 - 2 / 9) / (2 / 10))
    assert X.keine_quer(v.verteilung(G.R), v.quer, 5) is None


def test_streichen_bis_zum_spannbaum_hand(hand):
    k = N.kantenfeld(hand)
    f = ST.reihenfolge_neu(6, k, 2)
    assert ST.verlauf(6, k, f, 2).tolist() == [1.0, 1.0, 1.0]


@pytest.mark.parametrize("schluessel", ["vollstaendig", "dicht3"])
def test_groesstes_netz_am_regler_laeuft(schluessel):
    """Ungünstigster Fall von Experiment 1: größtes Netz, c = 4, alle Regeln des Experiments (nur Laufzeitschutz, keine Zeitprüfung)."""
    import adw_scenario as S

    v = X.vorbereite(S.baue(schluessel, 314, 0))
    for regel in G.EXP1_REGELN:
        e = X.experiment1(v, regel, 4, 314, schluessel)
        assert e.zelle.kennzahlen()["ziehungen"] == 100
