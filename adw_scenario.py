"""Die Netze der Experimente und die festgeschriebene Instanzmenge der vorgerechneten Zahlen (ohne Streamlit).

Netzschlüssel, Beschreibung und Erzeuger stehen an einer Stelle. „Fest“ heißt: das Netz hat keinen Zufall; „zufällig“ heißt: der Zufalls-Seed wählt das Netz.
Die vorgerechneten Zahlen (`daten/vorgerechnet.json`) benutzen `MESS_SEED` und je zufälliger Familie 40 Netze; die Seite selbst benutzt den Zufalls-Seed aus der
Seitenleiste.
"""

from dataclasses import dataclass

import adw_netze as N
from adw_zufall import ZWECK_NETZ, ZWECK_WALD, ZWECK_ZIEHEN, abgeleitet

MESS_SEED = 71_025                 # Zufalls-Seed der vorgerechneten Messungen
ABSTIMM_SEED = 52_019              # Zufalls-Seed der Abstimm-Netze der Wälderregel (getrennt von der Bewertung)
C_WERTE = (0.5, 1, 2, 4)
FEST_ZIEHUNGEN = 200               # festes Netz: so viele Ziehungen je Zelle
ZUFALL_NETZE, ZUFALL_ZIEHUNGEN = 40, 10   # zufällige Familie: 40 Netze zu je 10 Ziehungen je Zelle


@dataclass(frozen=True)
class Familie:
    nummer: int
    text: str            # Auswahltext
    kurz: str            # Tabellenzeile
    zufaellig: bool
    engpass: bool        # zwei Hälften mit wenigen Querverbindungen
    bau: object          # Funktion(seed) -> Netz


FAMILIEN = {
    "voll1": Familie(1, "zwei vollständige Hälften K60 mit 1 Querverbindung (eine Tür)", "zwei K60, 1 Tür", False, True,
                     lambda seed: N.zwei_vollhaelften(60, 1)),
    "voll3": Familie(2, "zwei vollständige Hälften K60 mit 3 Querverbindungen", "zwei K60, 3 Querverbindungen", False, True,
                     lambda seed: N.zwei_vollhaelften(60, 3)),
    "voll10": Familie(3, "zwei vollständige Hälften K60 mit 10 Querverbindungen", "zwei K60, 10 Querverbindungen", False, True,
                      lambda seed: N.zwei_vollhaelften(60, 10)),
    "dreiecksfrei3": Familie(4, "zwei dreiecksfreie Hälften (je K30,30) mit 3 Querverbindungen", "dreiecksfrei je K30,30, 3", False, True,
                             lambda seed: N.dreiecksfrei_voll(3)),
    "dreiecksfrei6": Familie(5, "zwei dreiecksfreie Hälften (je K30,30) mit 6 Querverbindungen", "dreiecksfrei je K30,30, 6", False, True,
                             lambda seed: N.dreiecksfrei_voll(6)),
    "dreiecksfrei_zufall": Familie(6, "zwei dreiecksfreie Zufallshälften (je 50+50, 0,4) mit 3 Querverbindungen", "dreiecksfrei zufällig, 3", True, True,
                                   lambda seed: N.dreiecksfrei_zufall(50, 0.4, 3, seed)),
    "dicht3": Familie(7, "zwei dichte Zufallshälften (je 100 Knoten, 0,4) mit 3 Querverbindungen", "dichte Hälften, 3", True, True,
                      lambda seed: N.dichte_haelften(100, 0.4, 3, seed)),
    "dicht10": Familie(8, "zwei dichte Zufallshälften (je 100 Knoten, 0,4) mit 10 Querverbindungen", "dichte Hälften, 10", True, True,
                       lambda seed: N.dichte_haelften(100, 0.4, 10, seed)),
    "hallen": Familie(9, "zwei Gitterhallen 10×10 mit einer Tür", "zwei Gitterhallen 10×10, 1 Tür", False, True,
                      lambda seed: N.zwei_gitterhallen(10)),
    "vollstaendig": Familie(10, "vollständiges Netz mit 150 Knoten", "vollständig, 150 Knoten", False, False,
                            lambda seed: N.vollstaendig(150)),
    "zufall": Familie(11, "dichtes Zufallsnetz (200 Knoten, Kantenanteil 0,2)", "dichtes Zufallsnetz", True, False,
                      lambda seed: N.zufallsnetz(200, 0.2, seed)),
    "punktnetz": Familie(12, "dichtes Punktnetz in der Ebene (200 Knoten, mittlerer Grad 40)", "dichtes Punktnetz, Grad 40", True, False,
                         lambda seed: N.punktnetz(200, 40, seed)),
    "knoten": Familie(13, "Netz mit Knotenpunkten (200 Knoten, je 20 Anschlüsse)", "Netz mit Knotenpunkten", True, False,
                      lambda seed: N.knotenpunktnetz(200, 20, seed)),
}
NETZ_SCHLUESSEL = tuple(FAMILIEN)
ENGPASS = tuple(k for k, f in FAMILIEN.items() if f.engpass)
OHNE_ENGPASS = tuple(k for k, f in FAMILIEN.items() if not f.engpass)
GEWICHT_NETZE = ("vollstaendig", "voll1", "voll3", "punktnetz", "knoten")


def netz_seed(seed: int, schluessel: str, i: int = 0) -> int:
    return abgeleitet(seed, ZWECK_NETZ, FAMILIEN[schluessel].nummer * 1000 + i)


def wald_seed(seed: int, schluessel: str, i: int = 0) -> int:
    return abgeleitet(seed, ZWECK_WALD, FAMILIEN[schluessel].nummer * 1000 + i)


def zieh_seed(seed: int, schluessel: str, i: int, c: float) -> int:
    """Zufalls-Seed der Züge: je Netz und c, für alle Regeln derselbe (gepaarte Ziehungen)."""
    return abgeleitet(seed, ZWECK_ZIEHEN, (FAMILIEN[schluessel].nummer * 1000 + i) * 100 + int(round(10 * c)))


def baue(schluessel: str, seed: int, i: int = 0):
    f = FAMILIEN[schluessel]
    return f.bau(netz_seed(seed, schluessel, i) if f.zufaellig else 0)


def messnetze(schluessel: str) -> int:
    """Zahl der Netze je vorgerechneter Zelle."""
    return ZUFALL_NETZE if FAMILIEN[schluessel].zufaellig else 1


def messziehungen(schluessel: str) -> int:
    """Ziehungen je Netz in einer vorgerechneten Zelle."""
    return ZUFALL_ZIEHUNGEN if FAMILIEN[schluessel].zufaellig else FEST_ZIEHUNGEN


# Straßenähnliche Netze (Experiment 4)
STRASSE_N, STRASSE_GRAD = 150, 2.8
STRASSE_NETZE = 10
STRASSE_ZUFALLSFOLGEN = 50
ANTEIL_HOECHSTENS = 25


def strasse(seed: int):
    return N.strassennetz(STRASSE_N, STRASSE_GRAD, seed)


def strasse_seed(i: int) -> int:
    from adw_zufall import ZWECK_STREICHEN

    return abgeleitet(MESS_SEED, ZWECK_STREICHEN, i)
