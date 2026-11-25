"""Gemeinsame Fixtures: das Handnetz „zwei Hallen“ (DEMO-PLAYBOOK §1b), die vorgerechneten Zahlen und kleine Hilfen als zweiter Rechenweg."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import adw_daten as D  # noqa: E402
import adw_netze as N  # noqa: E402


@pytest.fixture
def hand():
    """Dreiecke {0,1,2} und {3,4,5}, Tür 2–3. Kantenfolge: 01, 02, 12, 23, 34, 35, 45."""
    return N.handnetz()


@pytest.fixture(scope="session")
def daten():
    return D.laden()


def verbunden_eigen(n, kanten):
    """Zweiter Rechenweg für den Zusammenhang: eigene Vereinigungssuche."""
    eltern = list(range(n))

    def f(x):
        while eltern[x] != x:
            x = eltern[x]
        return x

    for a, b in kanten:
        eltern[f(int(a))] = f(int(b))
    return len({f(i) for i in range(n)}) == 1
