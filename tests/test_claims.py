"""Jede Zahl aus README und App wird hier nachgerechnet oder gegen die gespeicherte Datei geprüft.

* **Neu gerechnet** (mit denselben Zufalls-Seeds, als Band, weil die letzte Stelle der Ziehwahrscheinlichkeiten nach R an der linearen Algebra hängt:
  Zählungen ±3 je 100 Ziehungen, ε-Mediane ±0,03): alle festen Netze bei c = 2 (alle acht Regeln), die Netze mit Zufall bei c = 2 für R und gleichverteilt, die
  Tabellen zu den Gewichten und zum Streichen, die Gegenproben der Zusage, die Abstimmung der Wälderregel und der Zusammenhang mit 10 000 Ziehungen für zwei
  K60 mit 3 Querverbindungen.
* **Gegen die gespeicherte Datei:** die Tabellenzeilen der README (aus der Datei erzeugt) und die Aussagen („gleichauf“, Zählungen) im Text.
"""

import re
from pathlib import Path

import numpy as np
import pytest

import adw_algorithm as A
import adw_constants as C
import adw_daten as D
import adw_evaluation as E
import adw_experimente as X
import adw_hand as H
import adw_regeln as G
import adw_scenario as S
import adw_streichen as ST
import adw_zusage as Z
from adw_zufall import ZWECK_ZUSAMMENHANG, abgeleitet

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
APP = (ROOT / "app.py").read_text(encoding="utf-8")
SPALTEN = (G.R, G.GLEICH, G.GRADTERM, G.BRUECKEN, G.NACHBARN, G.MISCHUNG, G.WALD15, G.WALD05)
DREIECK_NETZE = ("voll1", "voll3", "voll10", "dicht3", "dicht10")


def z(x, s=2):
    return E.zahl(x, s)


def zeile_regeln(d, netz, c):
    zellen = D.regelzellen(d, netz, c)
    return "| " + S.FAMILIEN[netz].kurz + " | " + " | ".join(f"{zellen[r]['zerfallen']}/{zellen[r]['ziehungen']}; {z(zellen[r]['eps_median'])}"
                                                             for r in SPALTEN) + " |"


def tab_engpass_c2(d):
    return [zeile_regeln(d, k, 2) for k in S.ENGPASS]


def tab_engpass_c4(d):
    return [zeile_regeln(d, k, 4) for k in S.ENGPASS]


def tab_ohne_engpass(d):
    zeilen = []
    for k in S.OHNE_ENGPASS:
        for c in (1, 2):
            zeilen.append(zeile_regeln(d, k, c).replace("| " + S.FAMILIEN[k].kurz + " |", f"| {S.FAMILIEN[k].kurz}, c = {c} |"))
    return zeilen


def tab_gewichte(d):
    zeilen = []
    for k in S.GEWICHT_NETZE:
        for c in (2, 4):
            w = d["gewichte"][k][str(c)]["eps_median"]
            zeilen.append(f"| {S.FAMILIEN[k].kurz}, c = {c} | " + " | ".join(z(w[g]) for g in X.GEWICHTUNGEN) + " |")
    return zeilen


def tab_streichen(d):
    t, n = d["streichen"]["tabelle"], d["streichen"]["netze"]
    zeilen = []
    for f in (5, 10, 15, 20, 25):
        teile = []
        for name in ST.FOLGEN:
            w = t[str(f)][name]
            klammer = E.prozent(w["zusammen"]) if name == ST.ZUFAELLIG else f"{w['netze_zusammen']}/{n}"
            teile.append(f"{E.prozent(w['anteil'])} ({klammer})")
        zeilen.append(f"| {f} % | " + " | ".join(teile) + " |")
    return zeilen


def tab_zusammenhang(d):
    zeilen = []
    for k in S.ENGPASS:
        w = d["zusammenhang"][k]
        teile = [f"{E.ganz(w[r]['zerfallen'])}/{E.ganz(w[r]['ziehungen'])}" if r in w else "–" for r in (G.R, G.GLEICH, G.BRUECKEN, G.NACHBARN)]
        zeilen.append(f"| {S.FAMILIEN[k].kurz} | " + " | ".join(teile) + " |")
    return zeilen


def tab_abstimmen(d):
    return [f"| {z(a)} | {E.prozent(d['abstimmen']['werte'][str(a)]['zerfall_anteil'])} | {z(d['abstimmen']['werte'][str(a)]['eps_median_mittel'])} |"
            for a in d["abstimmen"]["alphas"]]


TABELLEN = {"engpass_c2": tab_engpass_c2, "engpass_c4": tab_engpass_c4, "ohne_engpass": tab_ohne_engpass, "gewichte": tab_gewichte,
            "streichen": tab_streichen, "zusammenhang": tab_zusammenhang, "abstimmen": tab_abstimmen}


@pytest.mark.parametrize("name", list(TABELLEN))
def test_tabellen_der_readme_stimmen_mit_der_datei(name, daten):
    for zeile in TABELLEN[name](daten):
        assert zeile in README, zeile


# ----------------------------------------------------------------------------------------------------------------------------------
# Neu rechnen
# ----------------------------------------------------------------------------------------------------------------------------------

def band(neu, alt):
    assert neu["ziehungen"] == alt["ziehungen"]
    assert abs(neu["zerfallen"] - alt["zerfallen"]) <= max(3, 0.03 * alt["ziehungen"]), (neu, alt)
    assert neu["eps_median"] == pytest.approx(alt["eps_median"], abs=0.03)
    assert neu["behalten"] == pytest.approx(alt["behalten"], abs=0.005)


def rechne(netz, c, regeln):
    netze = [X.vorbereite(S.baue(netz, S.MESS_SEED, i), S.wald_seed(S.MESS_SEED, netz, i)) for i in range(S.messnetze(netz))]
    seeds = [S.zieh_seed(S.MESS_SEED, netz, i, c) for i in range(len(netze))]
    return {r: X.zelle(netze, r, c, S.messziehungen(netz), seeds).kennzahlen() for r in regeln}


@pytest.mark.parametrize("netz", [k for k in S.NETZ_SCHLUESSEL if not S.FAMILIEN[k].zufaellig])
def test_feste_netze_bei_c2_neu_gerechnet(netz, daten):
    for regel, neu in rechne(netz, 2, G.REGELN).items():
        band(neu, D.zelle(daten, netz, 2, regel))


@pytest.mark.parametrize("netz", [k for k in S.NETZ_SCHLUESSEL if S.FAMILIEN[k].zufaellig])
def test_netze_mit_zufall_bei_c2_neu_gerechnet(netz, daten):
    for regel, neu in rechne(netz, 2, (G.R, G.GLEICH)).items():
        band(neu, D.zelle(daten, netz, 2, regel))


def test_netzeigenschaften(daten):
    for k in S.NETZ_SCHLUESSEL:
        info = D.info(daten, k)
        assert info["netze"] == S.messnetze(k) and info["foster_fehler"] < 1e-9
        assert info["n"][1] <= 200
    for k in ("dreiecksfrei3", "dreiecksfrei6", "dreiecksfrei_zufall", "hallen"):
        assert D.info(daten, k)["dreiecke_max"] == 0
    for k in DREIECK_NETZE:
        assert D.info(daten, k)["dreiecke_max"] > 1000
    for k in S.NETZ_SCHLUESSEL:
        assert set(D.info(daten, k)["bruecken"]) == ({1} if k in ("voll1", "hallen") else {0}), k


@pytest.mark.parametrize("netz", ["voll1", "voll3"])
def test_keine_querverbindung_gezogen_neu_gerechnet(netz, daten):
    v = X.vorbereite(S.baue(netz, S.MESS_SEED, 0), S.wald_seed(S.MESS_SEED, netz, 0))
    for r in G.REGELN:
        assert X.keine_quer(v.verteilung(r), v.quer, A.zuege(v.g.n, 4)) == pytest.approx(D.keine_quer(daten, netz, 4, r), rel=1e-6, abs=1e-300)


def test_gewichte_neu_gerechnet(daten):
    from adw_zufall import ZWECK_ZIEHEN

    for k in S.GEWICHT_NETZE:
        v = X.vorbereite(S.baue(k, S.MESS_SEED, 0), 0)
        for c in (1, 2, 4):
            e = X.experiment3(v, c, abgeleitet(S.MESS_SEED, ZWECK_ZIEHEN, 900_000 + S.FAMILIEN[k].nummer * 10 + c), 100)
            alt = daten["gewichte"][k][str(c)]
            assert abs(e.zerfallen - alt["zerfallen"]) <= 3
            for g, wert in e.mediane().items():
                assert wert == pytest.approx(alt["eps_median"][g], abs=0.03)


def test_streichen_neu_gerechnet(daten):
    t = daten["streichen"]["tabelle"]
    je = []
    for i in range(S.STRASSE_NETZE):
        g = S.strasse(S.strasse_seed(i))
        je.append(ST.alle_folgen(g, S.ANTEIL_HOECHSTENS, S.STRASSE_ZUFALLSFOLGEN, S.strasse_seed(1000 + i * 100)))
    for f in (5, 10, 15, 20, 25):
        werte = [ST.werte_bei(x, f) for x in je]
        for name in ST.FOLGEN:
            assert np.mean([w[name][0] for w in werte]) == pytest.approx(t[str(f)][name]["anteil"], abs=0.01)
            assert sum(w[name][1] >= 1 - 1e-12 for w in werte) == pytest.approx(t[str(f)][name]["netze_zusammen"], abs=1)


def test_zusage_gegenprobe_neu_gerechnet(daten):
    from adw_zufall import ZWECK_ZUSAGE
    import adw_netze as N

    for g, q, zugesagt, alt in ((N.vollstaendig(100), Z.q_min(100, 0.5), 0.5, daten["zusage"]["gegenprobe"][0]),
                                (N.zwei_vollhaelften(60, 3), A.zuege(120, 4), Z.eps_min(120, A.zuege(120, 4)), daten["zusage"]["gegenprobe"][1])):
        v = X.vorbereite(g)
        u = X.zufallszahlen(abgeleitet(S.MESS_SEED, ZWECK_ZUSAGE, g.n), 100, q)
        werte = np.array([x.eps for x in X.zieh_ziehungen(v, G.R, u)[0]])
        assert q == alt["q"] and zugesagt == pytest.approx(alt["zugesagt"])
        assert int((werte <= zugesagt).sum()) == alt["darunter"] == 100
        assert werte.max() == pytest.approx(alt["eps_max"], abs=0.03)


def test_abstimmung_neu_gerechnet(daten):
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import vorrechnen

    neu = {}
    vorrechnen.abstimmen(neu)
    assert neu["abstimmen"]["gewaehlt_zusammenhang"] == 1.5 == G.ALPHA[G.WALD15]
    assert neu["abstimmen"]["gewaehlt_eps"] == 0.5 == G.ALPHA[G.WALD05]
    for a in neu["abstimmen"]["alphas"]:
        assert neu["abstimmen"]["werte"][str(a)]["eps_median_mittel"] == pytest.approx(daten["abstimmen"]["werte"][str(a)]["eps_median_mittel"], abs=0.03)


def test_zusammenhang_zwei_k60_mit_drei_neu_gerechnet(daten):
    v = X.vorbereite(S.baue("voll3", S.MESS_SEED, 0), 0)
    for r in (G.R, G.GLEICH):
        zahl = X.zerfall_zaehlen(v, r, 2, 10_000, abgeleitet(S.MESS_SEED, ZWECK_ZUSAMMENHANG, S.FAMILIEN["voll3"].nummer * 1000))
        assert abs(zahl - daten["zusammenhang"]["voll3"][r]["zerfallen"]) <= 60


# ----------------------------------------------------------------------------------------------------------------------------------
# Aussagen im Text
# ----------------------------------------------------------------------------------------------------------------------------------

def zc(d, n, c, r):
    return D.zelle(d, n, c, r)


def test_r_zerfaellt_bei_c2_und_c4_nirgends_und_bei_zehntausend_ziehungen_auch_nicht(daten):
    for k in S.NETZ_SCHLUESSEL:
        for c in (2, 4):
            assert zc(daten, k, c, G.R)["zerfallen"] == 0, (k, c)
    for k in S.ENGPASS:
        assert daten["zusammenhang"][k][G.R] == {"zerfallen": 0, "ziehungen": 10_000}


def test_r_bei_c05_meist_zerfallen_bei_c1_hoechstens_drei_prozent(daten):
    c05 = [zc(daten, k, 0.5, G.R) for k in S.NETZ_SCHLUESSEL]
    anteile = [x["zerfallen"] / x["ziehungen"] for x in c05]
    assert (round(100 * min(anteile), 1), round(100 * max(anteile), 1)) == (56.5, 83.0)
    assert "56,5 bis 83,0 %" in README
    c1 = {k: zc(daten, k, 1, G.R) for k in S.NETZ_SCHLUESSEL}
    schlimm = max(c1, key=lambda k: c1[k]["zerfallen"] / c1[k]["ziehungen"])
    assert (schlimm, c1[schlimm]["zerfallen"], c1[schlimm]["ziehungen"]) == ("knoten", 12, 400)
    assert "höchstens 12 von 400" in README


def test_eps_ist_bei_den_gemessenen_zugzahlen_gross(daten):
    for c, spanne in ((2, (0.78, 0.84)), (4, (0.53, 0.58))):
        werte = [zc(daten, k, c, G.R)["eps_median"] for k in S.NETZ_SCHLUESSEL]
        assert (round(min(werte), 2), round(max(werte), 2)) == spanne
    for text in (README, APP):
        flach = " ".join(text.split())
        assert "0,78 bis 0,84 bei c = 2 und 0,53 bis 0,58 bei c = 4" in flach


def test_kante_gleichverteilt_zerfaellt_auf_den_dreiecksfreien_haelften(daten):
    assert [(zc(daten, k, 2, G.GLEICH)["zerfallen"], zc(daten, k, 2, G.GLEICH)["ziehungen"]) for k in ("dreiecksfrei3", "dreiecksfrei6",
            "dreiecksfrei_zufall")] == [(23, 200), (3, 200), (12, 400)]
    assert [daten["zusammenhang"][k][G.GLEICH]["zerfallen"] for k in ("dreiecksfrei3", "dreiecksfrei6", "dreiecksfrei_zufall", "hallen")] == [
        1452, 206, 427, 27]


def test_kante_einfachere_regeln_halten_zusammen_wo_die_bauart_es_zulaesst(daten):
    for k in ("voll1", "hallen"):
        for c in (2, 4):
            assert zc(daten, k, c, G.BRUECKEN)["zerfallen"] == 0
        assert daten["zusammenhang"][k][G.BRUECKEN]["zerfallen"] == 0
    for k in DREIECK_NETZE:
        for c in (2, 4):
            assert zc(daten, k, c, G.NACHBARN)["zerfallen"] == 0 and zc(daten, k, c, G.MISCHUNG)["zerfallen"] == 0
        assert daten["zusammenhang"][k][G.NACHBARN]["zerfallen"] == 0


def test_r_folgt_an_den_querverbindungen_nicht_den_graden(daten):
    """R/Gradterm quer 2 bis 30, innen nahe 1; R der Querverbindungen größer als jedes R innen (erstes Netz je Familie)."""
    faktoren = {k: D.info(daten, k)["r_gradterm_netz0"]["r_ueber_gt_quer"] for k in S.ENGPASS}
    assert (round(min(faktoren.values()), 1), round(max(faktoren.values()), 1)) == (2.0, 30.0)
    for k in S.ENGPASS:
        info = D.info(daten, k)["r_gradterm_netz0"]
        assert 0.98 <= info["r_ueber_gt_innen"] <= 1.02 and info["r_rang_quer"] == 1.0
        if k != "hallen":
            assert info["rel_innen"] < 0.02
    assert D.info(daten, "hallen")["r_gradterm_netz0"]["rel_innen_max"] == pytest.approx(0.194, abs=0.001)
    voll3 = D.info(daten, "voll3")["r_gradterm_netz0"]
    assert (round(voll3["rel_median"], 3), round(voll3["rel_max"], 2)) == (0.017, 0.91)


def test_mischung_und_nachbarn_auf_den_netzen_mit_dreiecken(daten):
    zehn = [(n, c) for n in DREIECK_NETZE for c in (2, 4)]
    ab = {r: [zc(daten, n, c, r)["eps_median"] - zc(daten, n, c, G.R)["eps_median"] for n, c in zehn] for r in (G.MISCHUNG, G.NACHBARN)}
    assert max(ab[G.MISCHUNG]) <= 0.03
    nicht = [(n, c) for n, c in zehn if not E.gleichauf(zc(daten, n, c, G.NACHBARN), zc(daten, n, c, G.R))]
    assert nicht == [("voll10", 2)]
    assert round(zc(daten, "voll10", 2, G.NACHBARN)["eps_median"], 2) == 0.87 and "0,87 gegen 0,79" in README
    assert round(100 * zc(daten, "voll10", 2, G.NACHBARN)["behalten"], 1) == 24.5 and round(100 * zc(daten, "voll10", 2, G.R)["behalten"], 1) == 27.6
    for r in (G.WALD15, G.WALD05):
        assert not any(E.gleichauf(zc(daten, n, c, r), zc(daten, n, c, G.R)) for n, c in zehn)
    # c = 1: Mischung höchstens 0,04 darüber, zerfallen höchstens 3 von 200 bzw. 4 von 400
    assert max(zc(daten, n, 1, G.MISCHUNG)["eps_median"] - zc(daten, n, 1, G.R)["eps_median"] for n in DREIECK_NETZE) <= 0.04
    assert [zc(daten, n, 1, G.MISCHUNG)["zerfallen"] for n in DREIECK_NETZE] == [1, 2, 3, 4, 3]


def test_dreiecksfrei_gleichauf_nur_bei_mehr_zuegen_oder_mehr_querverbindungen(daten):
    def gleich(n, c):
        return E.gleichauf(zc(daten, n, c, G.GLEICH), zc(daten, n, c, G.R))

    assert not gleich("dreiecksfrei3", 2) and gleich("dreiecksfrei3", 4) and gleich("dreiecksfrei6", 2) and gleich("dreiecksfrei_zufall", 2)
    assert (zc(daten, "dreiecksfrei_zufall", 1, G.R)["zerfallen"], zc(daten, "dreiecksfrei_zufall", 1, G.GLEICH)["zerfallen"]) == (5, 84)
    for n in ("dreiecksfrei3", "dreiecksfrei6", "dreiecksfrei_zufall", "hallen"):
        for c in S.C_WERTE:
            for r in (G.NACHBARN, G.MISCHUNG):
                assert zc(daten, n, c, r) == zc(daten, n, c, G.GLEICH)


def test_vollstaendiges_netz_alle_ausser_waeldern_dieselbe_verteilung(daten):
    for c in S.C_WERTE:
        for r in (G.GLEICH, G.GRADTERM, G.BRUECKEN, G.NACHBARN, G.MISCHUNG):
            a, b = zc(daten, "vollstaendig", c, r), zc(daten, "vollstaendig", c, G.R)
            assert a["zerfallen"] == b["zerfallen"] and a["eps_median"] == pytest.approx(b["eps_median"], abs=0.001)


def test_ohne_engpass(daten):
    for k in S.OHNE_ENGPASS:
        for c in (1, 2, 4):
            assert E.gleichauf(zc(daten, k, c, G.GRADTERM), zc(daten, k, c, G.R)), (k, c)
    for k in ("vollstaendig", "zufall"):
        for c in (1, 2, 4):
            assert E.gleichauf(zc(daten, k, c, G.GLEICH), zc(daten, k, c, G.R)), (k, c)
    assert [zc(daten, k, 1, G.GLEICH)["zerfallen"] for k in ("punktnetz", "knoten")] == [65, 58]
    assert [zc(daten, k, 1, G.R)["zerfallen"] for k in ("punktnetz", "knoten")] == [5, 12]


def test_bruecke_und_waelder_zahlen(daten):
    assert [zc(daten, "voll1", c, G.GLEICH)["zerfallen"] for c in (2, 4)] == [146, 102]
    assert [zc(daten, "voll3", c, G.GLEICH)["zerfallen"] for c in (2, 4)] == [81, 25]
    assert (zc(daten, "voll3", 2, G.GRADTERM)["zerfallen"], zc(daten, "voll3", 2, G.R)["zerfallen"]) == (77, 0)
    assert (round(zc(daten, "voll3", 2, G.WALD15)["eps_median"], 2), zc(daten, "voll3", 2, G.WALD05)["zerfallen"]) == (2.34, 23)
    assert [round(100 * zc(daten, "voll1", 4, r)["behalten"]) for r in (G.R, G.WALD15, G.WALD05)] == [48, 26, 45]
    assert (round(D.zelle(daten, "voll3", 2, G.R)["quer_median"], 2), D.zelle(daten, "voll3", 2, G.GLEICH)["quer_median"]) == (0.22, 1.0)
    assert round(100 * zc(daten, "hallen", 2, G.R)["behalten"], 1) == 99.7


def test_keine_querverbindung_zahlen(daten):
    assert E.wahrsch(D.keine_quer(daten, "voll1", 4, G.R)) == "3,8·10⁻⁹" and E.wahrsch(D.keine_quer(daten, "voll1", 4, G.GLEICH)) == "52,3 %"
    assert E.wahrsch(D.keine_quer(daten, "voll1", 4, G.GRADTERM)) == "52,8 %"
    assert E.wahrsch(D.keine_quer(daten, "voll10", 4, G.R)) == "1,3·10⁻¹¹" and E.wahrsch(D.keine_quer(daten, "voll10", 4, G.GLEICH)) == "0,15 %"


def test_gewichte_aussagen(daten):
    zellen = [daten["gewichte"][k][str(c)] for k in S.GEWICHT_NETZE for c in (1, 2, 4)]
    assert len(zellen) == 15
    assert all(w["eps_median"][X.PI] < w["eps_median"][X.ZUG] for w in zellen)
    assert not any(w["eps_median"][X.ZUG] <= min(w["eps_median"].values()) for w in zellen)
    assert all(daten["gewichte"][k][str(c)]["zerfallen"] == 0 for k in S.GEWICHT_NETZE for c in (2, 4))
    for k in ("voll1", "voll3"):
        for c in ("2", "4"):
            w = daten["gewichte"][k][c]["eps_median"]
            assert w[X.BESTE] > w[X.ZUG]
    for k in ("vollstaendig", "punktnetz", "knoten"):
        for c in ("2", "4"):
            w = daten["gewichte"][k][c]["eps_median"]
            assert w[X.BESTE] < w[X.ZUG]
    w1 = daten["gewichte"]["voll1"]["2"]
    k1 = w1["eps_median"]
    assert (round(k1[X.KANTENZAHL], 2), round(k1[X.ZUG], 2)) == (2.64, 0.77)
    # die Tür bekommt das Gewicht m/behalten: allein der Türschnitt gibt dann ε = m/behalten − 1
    assert round(1 / w1["behalten"], 1) == 3.6 and k1[X.KANTENZAHL] == pytest.approx(1 / w1["behalten"] - 1, abs=0.01)
    for k in ("voll1", "voll3"):
        for c in ("2", "4"):
            w = daten["gewichte"][k][c]["eps_median"]
            assert 0.01 <= w[X.BESTE] - w[X.ZUG] <= 0.02


def test_waelder_auf_den_gitterhallen(daten):
    for c in (2, 4):
        assert E.gleichauf(zc(daten, "hallen", c, G.WALD05), zc(daten, "hallen", c, G.R))
    assert D.info(daten, "hallen")["r_gradterm_netz0"]["rel_innen"] == pytest.approx(0.032, abs=0.001)
    assert [zc(daten, "voll10", 2, r)["zerfallen"] for r in (G.GLEICH, G.GRADTERM)] == [10, 11]
    assert [zc(daten, "hallen", 2, r)["zerfallen"] for r in (G.GLEICH, G.GRADTERM)] == [0, 0]


def test_streichen_aussagen(daten):
    t = daten["streichen"]["tabelle"]
    for f in range(5, 26):
        assert t[str(f)][ST.KLEIN_NEU]["netze_zusammen"] == 10
        assert t[str(f)][ST.KLEIN_EINMAL]["anteil"] > t[str(f)][ST.ZUFAELLIG]["anteil"]
    assert [t[str(f)][ST.KLEIN_EINMAL]["netze_zusammen"] for f in (5, 7, 10, 17, 25)] == [10, 9, 4, 0, 0]
    assert daten["streichen"]["n"] == [150] * 10 and daten["streichen"]["m"] == [210] * 10


def test_zusage_zahlen(daten):
    for n, q_c, anteil in ((100, 4931, 63.1), (150, 7964, 51.0), (200, 11151, 42.9)):
        assert Z.q_min(n, 0.5) == q_c and round(100 * Z.behalten_gleich(n * (n - 1) // 2, q_c), 1) == anteil
    zugesagt = [E.zahl_auf(Z.eps_min(n, A.zuege(n, 4)), 3) for n in (120, 150, 200)]
    assert zugesagt == ["0,843", "0,842", "0,839"]
    assert all(Z.versagen(n, A.zuege(n, 4), float(w.replace(",", "."))) <= 0.5 for n, w in zip((120, 150, 200), zugesagt))
    assert "ε ≤ 0,843 (n = 120), 0,842 (150), 0,839 (200;" in README and "(zugesagt ε ≤ 0,843)" in README
    assert all(Z.eps_min(n, A.zuege(n, c)) is None for n in (120, 150, 200) for c in (0.5, 1, 2))
    zerfall = [E.prozent_auf(Z.zerfall_schranke(n, A.zuege(n, 2)), 2) for n in (120, 200)]
    assert zerfall == ["0,77 %", "0,48 %"] and "höchstens 0,77 % (n = 120) bzw. 0,48 % (200;" in README
    assert min(Z.zerfall_schranke(n, A.zuege(n, 1)) for n in (120, 150, 200)) > 0.95
    faktoren = [Z.q_min(D.info(daten, k)["n"][0], zc(daten, k, c, G.R)["eps_median"]) / D.q(daten, k, c)
                for k, c in (("voll3", 2), ("voll3", 4), ("vollstaendig", 2), ("vollstaendig", 4))]
    assert (round(min(faktoren), 1), round(max(faktoren), 1)) == (2.2, 2.3)
    for text in ("4 931 / 7 964 / 11 151", "63,1 / 51,0 / 42,9 %", "2,2- bis 2,3-Fache"):
        assert text in README, text


def _erwartet_behalten(netz, i, eps=0.5):
    """Erwarteter Anteil behaltener Kanten beim Ziehen nach R mit der Zugzahl, die die bezifferte Ungleichung für `eps` verlangt."""
    v = X.vorbereite(S.baue(netz, S.MESS_SEED, i), 0)
    p = v.verteilung(G.R).p
    return float(np.mean(-np.expm1(Z.q_min(v.g.n, eps) * np.log1p(-p))))


def test_ob_die_garantie_kanten_spart_haengt_am_netz():
    """Satz in App und README: vollständiges Netz gegen die übrigen 12 Netze und Familien, alle vorgerechneten Netze."""
    werte = {k: [_erwartet_behalten(k, i) for i in range(S.messnetze(k))] for k in S.NETZ_SCHLUESSEL}
    zwei_k60 = [w for k in ("voll1", "voll3", "voll10") for w in werte[k]]
    mitte = [w for k in ("dreiecksfrei3", "dreiecksfrei6", "dreiecksfrei_zufall", "dicht3", "dicht10", "zufall", "punktnetz", "knoten")
             for w in werte[k]]
    assert len(S.NETZ_SCHLUESSEL) == 13 and set(werte) - {"vollstaendig"} == set(S.NETZ_SCHLUESSEL) - {"vollstaendig"}
    assert all(round(100 * w) == 82 for w in zwei_k60)
    assert (E.prozent(min(mitte)), E.prozent(max(mitte))) == ("91,4 %", "99,6 %")
    assert E.prozent(min(werte["hallen"])) == "100,0 %"
    assert E.prozent(werte["vollstaendig"][0]) == "51,0 %"
    for text in (README, APP):
        flach = " ".join(text.replace('"\n', "").replace('        "', "").split())
        for teil in ("rund 82 % auf den drei Netzen aus zwei K60", "91,4 bis 99,6 %", "gerundet 100 % auf den Gitterhallen"):
            assert teil in flach, teil


def test_handnetz_zahlen_in_der_readme():
    v = H.verteilungen()
    for text in ("0,1074", "0,2141", "0,3079", "0,0563", "0,6619", "0,6166", "0,5544", "0,6559", "0,9820", "0,9836", "ab q = 15", "ε = 2/7",
                 "2,142"):
        assert text in README, text
    assert z(H.tuer_nie(v[G.R], 10), 4) == "0,1074"


def test_testzahl_in_der_readme_stimmt():
    """Die Zahl im README („Gesamt: N Tests“) ist die der gesammelten Suite."""
    import subprocess
    import sys

    aus = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(ROOT / "tests")],
                         capture_output=True, text=True, cwd=ROOT, stdin=subprocess.DEVNULL).stdout
    gesammelt = int(re.search(r"(\d+) tests? collected", aus).group(1))
    assert f"**{gesammelt} Tests**" in README


def test_keine_verbotenen_woerter():
    for text in (README, APP, "\n".join(C.PRESET_HELP.values())):
        for wort in ("Stück ", "trägt", "tragen", "läuft lokal", "Pilot", "Phase 0", "Korrekturrunde", "Saatwert"):
            assert wort not in text, wort


def test_chernoff_wird_als_eigene_anwendung_ohne_fachbegutachtung_bezeichnet():
    for text in (README, APP):
        assert "eigene Anwendung" in text and "KI-Prüfer" in text
        assert "Eine Begutachtung durch" in text and "nicht gegen eine Quelle gegengelesen" not in text
