"""Die vorgerechneten Zahlen (daten/vorgerechnet.json, erzeugt von tools/vorrechnen.py) laden und abfragen (ohne Streamlit)."""

import json
from pathlib import Path

import adw_regeln as G

DATEI = Path(__file__).resolve().parent / "daten" / "vorgerechnet.json"


def laden() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


def schluessel_c(c) -> str:
    """„0.5“, „1“, „2“, „4“."""
    return f"{float(c):g}"


def zelle(daten: dict, netz: str, c, regel: str) -> dict:
    return daten["wuerfel"][netz]["zellen"][f"{schluessel_c(c)}|{regel}"]


def regelzellen(daten: dict, netz: str, c) -> dict:
    """Alle acht Regeln eines Netzes bei einem c."""
    return {r: zelle(daten, netz, c, r) for r in G.REGELN}


def info(daten: dict, netz: str) -> dict:
    """Eigenschaften der vorgerechneten Netze; „symmetrisch“ nur beim vollständigen Netz (alle Kanten gleichwertig)."""
    return {**daten["wuerfel"][netz]["info"], "symmetrisch": netz == "vollstaendig"}


def q(daten: dict, netz: str, c) -> int:
    return daten["wuerfel"][netz]["q"][schluessel_c(c)]


def keine_quer(daten: dict, netz: str, c, regel: str):
    return info(daten, netz)["keine_quer"][schluessel_c(c)][regel]
