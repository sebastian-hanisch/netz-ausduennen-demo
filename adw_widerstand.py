"""Effektiver Widerstand je Kante und die Umrechnung für den Vergleich zweier Netze (ohne Streamlit, nur numpy).

Grundlage: Kopie des Bausteins `wdn_widerstand` der Demo „Widerstand als Netzmaß“, ergänzt um `kantenwiderstand`, `grad_term` und `weissung`.
Jede Kante hat den Widerstand 1 Ohm. Gerechnet wird über den um J/n verschobenen Laplace (J = Matrix aus lauter Einsen): L⁺ = (L + J/n)⁻¹ − J/n.
Das gilt nur für zusammenhängende Netze; für andere gibt es einen Fehler statt einer stillen Zahl (kein `pinv`).
Zweite Rechenwege (geerdeter Laplace in Brüchen, Spannbaum-Zählung) stehen in den Tests.
"""

import numpy as np

import adw_netze as N


def laplace(n: int, kanten: np.ndarray, gewichte: np.ndarray) -> np.ndarray:
    """Gewichtete Laplace-Matrix; `kanten` ist ein m×2-Feld, `gewichte` hat die Länge m."""
    a, b = kanten[:, 0], kanten[:, 1]
    L = -np.bincount(np.concatenate([a * n + b, b * n + a]), weights=np.concatenate([gewichte, gewichte]), minlength=n * n).reshape(n, n)
    L[np.diag_indices(n)] += np.bincount(np.concatenate([a, b]), weights=np.concatenate([gewichte, gewichte]), minlength=n)
    return L


def _pruefe_zusammenhang(g: N.Netz) -> None:
    if g.n < 2 or not N.ist_zusammenhaengend(g):
        raise ValueError("R nur für zusammenhängende Netze mit mindestens 2 Knoten")


def pseudoinverse(g: N.Netz) -> np.ndarray:
    """L⁺ eines zusammenhängenden Netzes."""
    _pruefe_zusammenhang(g)
    A = N.adjazenz(g)
    J = 1.0 / g.n
    return np.linalg.inv(np.diag(A.sum(axis=1)) - A + J) - J


def kantenwiderstand(g: N.Netz) -> np.ndarray:
    """R je Kante: L⁺_uu + L⁺_vv − 2·L⁺_uv."""
    Lp = pseudoinverse(g)
    k = N.kantenfeld(g)
    u, v = k[:, 0], k[:, 1]
    return Lp[u, u] + Lp[v, v] - 2 * Lp[u, v]


def grad_term(g: N.Netz) -> np.ndarray:
    """Gradterm 1/d_u + 1/d_v je Kante."""
    d = N.grade(g)
    k = N.kantenfeld(g)
    return 1.0 / d[k[:, 0]] + 1.0 / d[k[:, 1]]


def weissung(g: N.Netz) -> np.ndarray:
    """Matrix B (n × (n−1)) mit Bᵀ·L·B = Einheitsmatrix: die Spalten sind Eigenvektoren von L zu Eigenwerten > 0, geteilt durch die Wurzel des Eigenwerts.

    Die Eigenwerte von Bᵀ·L_H·B sind dann die Werte, die xᵀ·L_H·x / xᵀ·L·x über x senkrecht zur Eins annimmt (an den Rändern). Welche Eigenvektoren bei
    mehrfachen Eigenwerten gewählt werden, ändert diese Werte nicht."""
    _pruefe_zusammenhang(g)
    k = N.kantenfeld(g)
    lam, U = np.linalg.eigh(laplace(g.n, k, np.ones(len(k))))
    return U[:, 1:] / np.sqrt(lam[1:])
