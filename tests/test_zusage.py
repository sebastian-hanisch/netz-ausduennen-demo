"""Die bezifferte Zusage: Handwerte und derselbe Ausdruck in der Potenzschreibweise (zweite, getrennt geschriebene Form, mathematisch dieselbe Schranke)."""

import math

import numpy as np
import pytest

import adw_zusage as Z


def potenzform(n, q, eps):
    d = n - 1
    unten = math.e ** (-eps) / (1 - eps) ** (1 - eps) if eps < 1 else 1 / math.e
    oben = math.e ** eps / (1 + eps) ** (1 + eps)
    return d * (unten ** (q / d) + oben ** (q / d))


@pytest.mark.parametrize("n,q,anteil,q_c1,anteil_c1", [(100, 4931, 0.631, 16579, 0.965), (150, 7964, 0.510, 27058, 0.911),
                                                       (200, 11151, 0.429, 38148, 0.853)])
def test_zugzahlen_fuer_eps_ein_halb(n, q, anteil, q_c1, anteil_c1):
    assert Z.q_min(n, 0.5) == q
    assert potenzform(n, q, 0.5) <= 0.5 < potenzform(n, q - 1, 0.5)
    m = n * (n - 1) // 2
    assert round(Z.behalten_gleich(m, q), 3) == anteil
    assert Z.q_satz_c1(n, 0.5) == q_c1 and round(Z.behalten_gleich(m, q_c1), 3) == anteil_c1


def test_behalten_formel_gegen_ziehen():
    m, q = 4950, 4931
    rng = np.random.default_rng(3)
    gezogen = np.mean([len(np.unique(rng.integers(m, size=q))) / m for _ in range(40)])
    assert abs(Z.behalten_gleich(m, q) - gezogen) < 0.004


def test_gemessene_zugzahlen_bei_120_knoten():
    assert Z.eps_min(120, 574) is None and Z.eps_min(120, 1149) is None
    assert 0.842 < Z.eps_min(120, 2298) <= 0.843
    assert 0.0075 < Z.zerfall_schranke(120, 1149) < 0.0077
    assert Z.zerfall_schranke(120, 100) == 1.0
    assert Z.q_min(120, 0.79) == 2588
    assert Z.q_min(20, 0.5) == 672


def test_eps_min_ist_die_grenze():
    e = Z.eps_min(200, 4239)
    assert Z.versagen(200, 4239, e) <= 0.5 < Z.versagen(200, 4239, e - 1e-6)


def test_zerfall_schranke_ist_der_untere_rand_bei_eins():
    n, q = 100, 1500
    assert Z.zerfall_schranke(n, q) == pytest.approx((n - 1) * (1 / math.e) ** (q / (n - 1)))


@pytest.mark.parametrize("n,q,eps", [(1, 10, 0.5), (10, 0, 0.5), (10, 10, 0.0), (10, 10, 1.1)])
def test_ungueltige_eingaben(n, q, eps):
    with pytest.raises(ValueError):
        Z.versagen(n, q, eps)


def test_mehr_zuege_und_groesseres_eps_senken_die_schranke():
    assert Z.versagen(120, 3000, 0.5) < Z.versagen(120, 2000, 0.5)
    assert Z.versagen(120, 2000, 0.7) < Z.versagen(120, 2000, 0.5)
