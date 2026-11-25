"""Verdikte als reine Funktionen: Schwellen (inklusive Grenze) und jede Zahl im Text an handgesetzten Werten."""

import pytest

import adw_evaluation as E
import adw_experimente as X
import adw_regeln as G


def zelle(zerfallen=0, ziehungen=200, eps=0.8):
    return {"zerfallen": zerfallen, "ziehungen": ziehungen, "eps_median": eps}


@pytest.mark.parametrize("eps,zerfallen,soll", [(0.85, 0, True), (0.8501, 0, False), (0.80, 10, True), (0.80, 11, False), (0.70, 0, True)])
def test_gleichauf_grenzen_sind_eingeschlossen(eps, zerfallen, soll):
    assert E.gleichauf(zelle(zerfallen, eps=eps), zelle(0, eps=0.80)) is soll


def test_gleichauf_zaehlt_anteile_bei_verschiedenen_ziehungszahlen():
    assert E.gleichauf(zelle(40, 400), zelle(10, 200))           # 10 % gegen 5 %: genau 5 Punkte
    assert not E.gleichauf(zelle(41, 400), zelle(10, 200))


def test_r_unzuverlaessig_ab_mehr_als_fuenf_prozent():
    assert not E.r_unzuverlaessig(zelle(10, 200)) and E.r_unzuverlaessig(zelle(11, 200))


INFO = {"dreiecke_max": 100, "bruecken": [1]}


def alle(**abweichend):
    z = {r: zelle(100, eps=1.0) for r in G.REGELN}
    z[G.R] = zelle(0, eps=0.8)
    for r, v in abweichend.items():
        z[r] = v
    return z


def test_verdict_regeln_nennt_die_gleichaufen_und_die_zahlen_von_r():
    art, text = E.verdict_regeln(alle(bruecken=zelle(0, eps=0.81), nachbarn=zelle(0, eps=0.82)), 2, INFO)
    assert art == "info" and "gleichauf mit R: Brückensuche + gleich, Nachbarn." in text
    assert "c = 2" in text and "0 von 200" in text and "0,80" in text


def test_verdict_regeln_keine():
    art, text = E.verdict_regeln(alle(), 2, INFO)
    assert art == "success" and "keine gleichauf" in text


def test_verdict_regeln_wenn_r_selbst_zu_oft_zerfaellt():
    z = alle()
    z[G.R] = zelle(21, eps=1.1)
    art, text = E.verdict_regeln(z, 0.5, INFO)
    assert art == "warning" and "hält auch R das Netz nicht zuverlässig zusammen" in text and "21 von 200" in text and "c = 0,5" in text


def test_bauart_hinweise():
    assert len(E.bauart_hinweise({"dreiecke_max": 0, "bruecken": [0]})) == 2
    assert E.bauart_hinweise(INFO) == []
    assert "dieselbe Verteilung" in E.bauart_hinweise({"symmetrisch": True, "dreiecke_max": 9, "bruecken": [0]})[0]


def test_verdict_ziehen_arten_und_zahlen():
    art, text = E.verdict_ziehen(1149, 2, 0, 100, 0.276, True, None)
    assert art == "success" and "q = 1 149" in text and "0 von 100" in text and "27,6 %" in text and "kein ε unter 1" in text
    assert E.verdict_ziehen(1149, 2, 5, 100, 0.2, False, None)[0] == "info"
    art, text = E.verdict_ziehen(1149, 2, 6, 100, 0.2, False, None)
    assert art == "warning" and "Ungleichung" not in text                      # nur beim Ziehen nach R
    assert "ε ≤ 0,843 " in E.verdict_ziehen(2298, 4, 0, 100, 0.5, True, 0.8427)[1]
    assert "ε ≤ 0,842 " in E.verdict_ziehen(3006, 4, 0, 100, 0.5, True, 0.84107)[1]            # aufgerundet, nicht 0,841
    assert E.zahl_auf(0.84, 2) == "0,84" and E.zahl_auf(0.8400001, 2) == "0,85" and E.prozent_auf(0.00762488, 2) == "0,77 %"
    assert E.prozent_auf(8e-7, 2) == "0,01 %" and E.prozent_auf(1.0, 2) == "100,00 %"


def test_kaum_ausgeduennt_erst_ueber_neunzig_prozent():
    assert "kaum etwas" not in E.verdict_ziehen(10, 1, 0, 100, 0.9, False, None)[1]
    assert "kaum etwas" in E.verdict_ziehen(10, 1, 0, 100, 0.901, False, None)[1]


@pytest.mark.parametrize("pi,wort", [(0.66, "besser als"), (0.90, "schlechter als"), (0.771, "gleich gut wie")])
def test_verdict_gewichte_vergleich(pi, wort):
    art, text = E.verdict_gewichte({X.ZUG: 0.773, X.PI: pi, X.BESTE: 0.7, X.KANTENZAHL: 2.62}, 0, 100, 2)
    assert art == "warning" and wort in text and "2,62" in text and "0,77" in text and "nur für die Zuggewichte" in text


def test_verdict_gewichte_ohne_engpass_ist_info_und_zerfall_wird_genannt():
    m = {X.ZUG: 0.78, X.PI: 0.74, X.BESTE: 0.61, X.KANTENZAHL: 0.74}
    assert E.verdict_gewichte(m, 0, 100, 2)[0] == "info"
    art, text = E.verdict_gewichte(m, 3, 100, 1)
    assert art == "warning" and text.startswith("In 3 von 100")


def test_verdict_streichen():
    art, text = E.verdict_streichen(10, 4, 10, 10)
    assert art == "warning" and "4 von 10" in text and "solange es Kreise gibt" in text and "Güte der Gewichte" in text
    assert E.verdict_streichen(5, 10, 10, 10)[0] == "info"
    assert "in 9 von 10 Netzen zusammen" in E.verdict_streichen(5, 4, 10, 9)[1]


def test_verdict_welche():
    art, text = E.verdict_welche("Netz", {"anzahl_quer": 1, "r_quer": 1.0, "r_innen": 0.0333, "gt_quer": 0.0333, "gt_innen": 0.0339})
    assert "die eine Querverbindung hat" in text and "R = 1,000" in text and "0,034" in text
    assert "3 Querverbindungen haben" in E.verdict_welche("N", {"anzahl_quer": 3, "r_quer": 1, "r_innen": 1, "gt_quer": 1, "gt_innen": 1})[1]
    assert "keinen Engpass" in E.verdict_welche("N", {"rel_median": 0.007, "rel_max": 0.02})[1]


@pytest.mark.parametrize("p,soll", [(None, "–"), (0.0, "0 (fest)"), (0.523, "52,3 %"), (0.0028, "0,28 %"), (3.78e-9, "3,8·10⁻⁹")])
def test_wahrsch(p, soll):
    assert E.wahrsch(p) == soll


def test_zahlformate():
    assert E.ganz(10000) == "10 000" and E.zahl(0.5, 1) == "0,5" and E.prozent(0.4290) == "42,9 %" and E.c_text(0.5) == "0,5" and E.c_text(4) == "4"
