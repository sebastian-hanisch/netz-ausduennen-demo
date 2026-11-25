"""Garantiegrößen werden nie in die unsichere Richtung gerundet: Ein zugesagtes ε und eine obere Schranke für P(zerfallen) werden aufgerundet angezeigt, eine
Mindestzahl an Zügen ebenfalls. Geprüft wird der **angezeigte** Text, mit der Schranke selbst als zweitem Rechenweg."""

import math
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import adw_algorithm as A
import adw_evaluation as E
import adw_scenario as S
import adw_zusage as Z

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
N_RECHNER = (20, 100, 120, 150, 200, 500, 1000)          # die Auswahl des Zusage-Rechners


def _zahl(text: str) -> float:
    return float(text.replace(" ", "").replace(",", "."))


def test_zugesagtes_eps_im_verdikt_erfuellt_die_schranke_fuer_alle_n_und_c():
    geprueft = 0
    for n in range(3, 1001):
        for c in S.C_WERTE:
            q = A.zuege(n, c)
            e = Z.eps_min(n, q) if q >= 1 else None
            if e is None:
                continue
            text = E.verdict_ziehen(q, c, 0, 100, 0.5, True, e)[1]
            gezeigt = _zahl(re.search(r"ε ≤ ([0-9,]+)", text).group(1))
            assert gezeigt >= e, (n, c, e, gezeigt)
            assert gezeigt - e <= 0.001 + 1e-12, (n, c, e, gezeigt)          # nicht unnötig weit aufgerundet (drei Stellen)
            assert Z.versagen(n, q, min(gezeigt, 1.0)) <= 0.5, (n, c, e, gezeigt)
            geprueft += 1
    assert geprueft > 900


@pytest.mark.parametrize("n", N_RECHNER)
def test_tabelle_des_zusage_rechners_rundet_nie_in_die_unsichere_richtung(n):
    at = AppTest.from_file(APP_PATH, default_timeout=180)
    at.run()
    at.selectbox(key="zusage_n").set_value(n).run()
    assert not at.exception
    tabelle = next(m.value for m in at.markdown if "zugesagt (mit Wahrscheinlichkeit" in m.value)
    zeilen = [[s.strip() for s in z.strip("|").split("|")] for z in tabelle.split("\n")[2:]]
    assert [z[0] for z in zeilen] == ["1", "2", "4"]
    for c_text, q_text, zusage, p_zerfallen in zeilen:
        q = A.zuege(n, int(c_text))
        assert int(q_text.replace(" ", "")) == q
        e = Z.eps_min(n, q)
        if e is None:
            assert zusage == "kein ε unter 1"
        else:
            gezeigt = _zahl(zusage.replace("ε ≤", ""))
            assert gezeigt >= e and Z.versagen(n, q, gezeigt) <= 0.5, (n, c_text, e, gezeigt)
        schranke = Z.zerfall_schranke(n, q)
        assert _zahl(p_zerfallen.replace("%", "")) / 100 >= schranke > 0, (n, c_text, p_zerfallen, schranke)
    text = next(m.value for m in at.markdown if "**Was das heißt.**" in m.value)
    a, b = re.search(r"höchstens ([0-9,]+) % \(n = 120\) bzw\. ([0-9,]+) %", text).groups()
    assert _zahl(a) / 100 >= Z.zerfall_schranke(120, A.zuege(120, 2))
    assert _zahl(b) / 100 >= Z.zerfall_schranke(200, A.zuege(200, 2))


def test_mindestzahl_der_zuege_nach_satz_1_wird_aufgerundet():
    for n in N_RECHNER:
        for i in range(17):                                                  # alle Stellungen des ε-Reglers (0,2 bis 1,0)
            eps = round(0.2 + 0.05 * i, 2)
            genau = 9 * n * math.log(n) / eps ** 2
            assert genau <= Z.q_satz_c1(n, eps) < genau + 1, (n, eps)


def test_mindestzahl_der_zuege_nach_chernoff_ist_die_kleinste_ausreichende():
    for n in N_RECHNER:
        for i in range(16):                                                  # 0,2 bis 0,95; bei 1,0 gilt nur der obere Rand
            eps = round(0.2 + 0.05 * i, 2)
            q = Z.q_min(n, eps)
            assert Z.versagen(n, q, eps) <= 0.5 < Z.versagen(n, q - 1, eps), (n, eps)


def _alle_texte(at):
    teile = [m.value for art in ("markdown", "caption", "success", "info", "warning", "error") for m in getattr(at, art)]
    return "\n".join(t for t in teile if "<style" not in t and "$$" not in t)


@pytest.mark.parametrize("netz", S.NETZ_SCHLUESSEL)
def test_keine_fehlenden_leerzeichen_im_angezeigten_text(netz):
    at = AppTest.from_file(APP_PATH, default_timeout=180)
    at.query_params["netz"] = netz
    at.query_params["netz2"] = netz
    at.run()
    assert not at.exception
    text = _alle_texte(at)
    for muster in (r"[A-Za-zÄÖÜäöüß],\d", r"[ (]=\d", r"[a-zäöüß]R im", r"überR"):
        treffer = re.search(muster, text)
        assert not treffer, (muster, text[max(treffer.start() - 40, 0):treffer.end() + 20])
