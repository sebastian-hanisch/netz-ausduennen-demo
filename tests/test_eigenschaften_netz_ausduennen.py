"""Eigenschaften, die ohne bekanntes Ergebnis gelten müssen (je 30 Netze)."""

import numpy as np
import pytest

import adw_algorithm as A
import adw_netze as N
import adw_regeln as G
import adw_streichen as ST
import adw_widerstand as W
from adw_rng import SplitMix64
from test_oracle_netz_ausduennen import zufallsnetz


def umnummeriert(g, seed):
    perm = list(range(g.n))
    SplitMix64(seed).shuffle(perm)
    neu = [(min(perm[a], perm[b]), max(perm[a], perm[b])) for a, b in g.kanten]
    reihe = sorted(range(len(neu)), key=lambda i: neu[i])
    return N.netz("um", g.n, [neu[i] for i in reihe]), np.array(reihe)


@pytest.mark.parametrize("seed", range(30))
def test_umnummerieren_aendert_weder_r_noch_eps(seed):
    g = zufallsnetz(1000 + seed, 10)
    h, reihe = umnummeriert(g, seed)
    assert W.kantenwiderstand(h) == pytest.approx(W.kantenwiderstand(g)[reihe])
    gewichte = np.array([SplitMix64(seed + i).random() * 2 for i in range(len(g.kanten))])
    erst = A.spektrum(W.weissung(g), N.kantenfeld(g), gewichte, True)
    danach = A.spektrum(W.weissung(h), N.kantenfeld(h), gewichte[reihe], True)
    assert danach == pytest.approx(erst, abs=1e-9)


@pytest.mark.parametrize("seed", range(30))
def test_gleiche_skala_aller_gewichte_skaliert_das_spektrum(seed):
    g = zufallsnetz(1100 + seed)
    k = N.kantenfeld(g)
    B = W.weissung(g)
    lmin, lmax = A.spektrum(B, k, np.full(len(k), 2.5), True)
    assert (lmin, lmax) == pytest.approx((2.5, 2.5), abs=1e-9)
    assert A.eps_aus(*A.spektrum(B, k, np.ones(len(k)), True)) == pytest.approx(0, abs=1e-9)


@pytest.mark.parametrize("seed", range(30))
def test_baum_zieht_nach_r_gleichverteilt(seed):
    rng = SplitMix64(seed)
    n = 3 + rng.below(12)
    baum = N.netz("Baum", n, [(rng.below(v), v) for v in range(1, n)])
    assert G.nach_widerstand(W.kantenwiderstand(baum)).p == pytest.approx(np.full(n - 1, 1 / (n - 1)))


@pytest.mark.parametrize("seed", range(30))
def test_summe_der_widerstaende_ist_n_minus_eins(seed):
    g = zufallsnetz(1200 + seed, 15)
    assert W.kantenwiderstand(g).sum() == pytest.approx(g.n - 1)


@pytest.mark.parametrize("seed", range(30))
def test_zerfallen_heisst_eps_mindestens_eins(seed):
    g = zufallsnetz(1300 + seed, 10)
    k = N.kantenfeld(g)
    rng = SplitMix64(seed)
    w = np.array([rng.random() * 3 if rng.random() < 0.6 else 0.0 for _ in range(len(k))])
    zusammen = A.ist_zusammenhaengend(g.n, k[w > 0])
    lmin, lmax = A.spektrum(W.weissung(g), k, w, zusammen)
    if not zusammen:
        assert lmin == 0 and A.eps_aus(lmin, lmax) >= 1
    else:
        assert lmin > 1e-9


@pytest.mark.parametrize("seed", range(30))
def test_neu_gerechnetes_streichen_trennt_nie_solange_es_kreise_gibt(seed):
    g = zufallsnetz(1400 + seed, 12)
    k = N.kantenfeld(g)
    anzahl = len(k) - (g.n - 1)
    folge = ST.reihenfolge_neu(g.n, k, anzahl)
    assert ST.verlauf(g.n, k, folge, anzahl).tolist() == [1.0] * (anzahl + 1)


@pytest.mark.parametrize("seed", range(10))
def test_ohne_dreiecke_gleiche_ziehung_wie_gleichverteilt(seed):
    g = N.dreiecksfrei_zufall(12, 0.4, 3, seed)
    r = W.kantenwiderstand(g)
    u = np.array([SplitMix64(seed + 3).random() for _ in range(80)])
    ergebnisse = [A.ziehe_zahlen(G.verteilung(x, g, r, 0).p, u).tolist() for x in (G.GLEICH, G.NACHBARN, G.MISCHUNG)]
    assert ergebnisse[0] == ergebnisse[1] == ergebnisse[2]
