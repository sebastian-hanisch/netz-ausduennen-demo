"""Was eine Garantie verlangt (ohne Streamlit, nur numpy/Standardbibliothek).

Zwei Rechnungen:
1. **Satz 1 von Spielman und Srivastava:** q = 9·C²·n·log n / ε² Züge reichen (Erfolg mit Wahrscheinlichkeit mindestens ½, 1/√n < ε ≤ 1, n groß genug). Die
   Konstante C ist nicht beziffert; hier wird sie nur zum Rechnen auf 1 gesetzt und der natürliche Logarithmus genommen. Das ist eine Annahme, keine Aussage
   des Satzes.
2. **Matrix-Chernoff-Ungleichung** (Tropp, Theorem 1.1), auf dasselbe Ziehverfahren angewandt. Jeder Zug liefert den Summanden X = v·vᵀ/(q·p_e) mit dem
   größten Eigenwert (n − 1)/q (bei p_e = R_e/(n − 1)); die Erwartung der Summe ist die Einheitsmatrix der Dimension n − 1. Das ist eine **eigene Anwendung**
   einer Standardungleichung und kein Satz aus dem Aufsatz von Spielman und Srivastava. Tropps Satz ist mit der Quelle abgeglichen; die Anwendung hat ein
   unabhängiger KI-Prüfer neu hergeleitet und in einer Gegenbeispielsuche auf kleinen Netzen keine Verletzung gefunden (keine Begutachtung durch Fachleute).
   Sie gilt nur für Ziehen proportional zu R mit den Zuggewichten.
"""

import math


def versagen(n: int, q: int, eps: float) -> float:
    """Obere Schranke für P(ε des gezogenen Netzes > eps) bei q Zügen nach R auf n Knoten (0 < eps ≤ 1; bei eps = 1 nur der obere Rand und Zerfall)."""
    if n < 2 or q < 1 or not 0 < eps <= 1:
        raise ValueError("n ≥ 2, q ≥ 1 und 0 < ε ≤ 1")
    d = n - 1
    unten = -eps - ((1 - eps) * math.log(1 - eps) if eps < 1 else 0.0)
    oben = eps - (1 + eps) * math.log(1 + eps)
    return d * (math.exp(unten * q / d) + math.exp(oben * q / d))


def q_min(n: int, eps: float) -> int:
    """Kleinste Zugzahl, ab der die Schranke höchstens ½ ist (Bisektion)."""
    lo, hi = 1, 2
    while versagen(n, hi, eps) > 0.5:
        hi *= 2
    while lo < hi:
        mitte = (lo + hi) // 2
        if versagen(n, mitte, eps) > 0.5:
            lo = mitte + 1
        else:
            hi = mitte
    return lo


def eps_min(n: int, q: int) -> float | None:
    """Kleinstes ε < 1, das die Schranke bei q Zügen mit Wahrscheinlichkeit mindestens ½ zusagt; None, wenn es keines unter 1 gibt."""
    grenze = 1 - 1e-9
    if versagen(n, q, grenze) > 0.5:
        return None
    lo, hi = 1e-9, grenze
    for _ in range(60):
        mitte = (lo + hi) / 2
        if versagen(n, q, mitte) > 0.5:
            lo = mitte
        else:
            hi = mitte
    return hi


def zerfall_schranke(n: int, q: int) -> float:
    """Nur der Zusammenhang (unterer Rand bei ε → 1): P(zerfallen) ≤ (n − 1)·e^(−q/(n − 1)), höchstens 1."""
    return min(1.0, (n - 1) * math.exp(-q / (n - 1)))


def q_satz_c1(n: int, eps: float) -> int:
    """9·n·ln n / ε², aufgerundet (eine Mindestzahl an Zügen): Satz 1 mit der Setzung C = 1 und natürlichem Logarithmus (Annahme)."""
    return math.ceil(9 * n * math.log(n) / eps ** 2)


def behalten_gleich(m: int, q: int) -> float:
    """Erwarteter Anteil behaltener Kanten, wenn alle m Kanten gleich wahrscheinlich sind (vollständiges Netz)."""
    return 1.0 - (1.0 - 1.0 / m) ** q
