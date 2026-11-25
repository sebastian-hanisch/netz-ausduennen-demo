"""AppTest: Standard, jeder Button, jedes Preset mit seinen Verdikten, jede Option, Regler an den Rändern, Permalink, alle vier Experimente und der Zusage-Rechner."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import adw_constants as C
import adw_presets as P
import adw_regeln as G
import adw_scenario as S

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "180"))


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def verdikte(at):
    return [e.value for art in ("success", "info", "warning", "error") for e in getattr(at, art)]


def ok(at):
    assert not at.exception, [str(e) for e in at.exception]


def test_app_laedt_und_zeigt_die_vier_experimente():
    at = _fresh_app()
    titel = [s.value for s in at.subheader]
    for i in (1, 2, 3, 4):
        assert any(f"Experiment {i}" in t for t in titel), i
    assert len(verdikte(at)) >= 7
    assert not at.error


def test_jeder_button():
    labels = [b.label for b in _fresh_app().button]
    assert labels
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        ok(at)


def test_jeder_slider_an_den_raendern():
    labels = [s.label for s in _fresh_app().slider]
    assert labels
    for index in range(len(labels)):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run()
            ok(at)


PRESET_ZEILEN = {
    "Eine Tür": ["sind gleichauf mit R: Brückensuche + gleich, Nachbarn, Mischung.", "in 0 von 100 Ziehungen zerfallen"],
    "Drei Querverbindungen": ["sind gleichauf mit R: Nachbarn, Mischung.", "die 3 Querverbindungen haben"],
    "Zehn Querverbindungen": ["sind gleichauf mit R: gleichverteilt, Brückensuche + gleich, Mischung.", "die 10 Querverbindungen haben"],
    "Dreiecksfrei": ["ist von den gezeigten Regeln keine gleichauf mit R.", "Das Netz hat keine Dreiecke"],
    "Vollständiges Netz: kein Unterschied": ["dieselbe Verteilung", "hier gibt es keinen Engpass"],
    "Gitterhallen: nichts zu sparen": ["Hier wird kaum etwas ausgedünnt.", "Wälder α = 0,5"],
    "Straßenähnlich: Streichen": ["bei 15 % gestrichenen Kanten in 2 von 10 Netzen noch zusammen"],
}


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_verdikte(name):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    ok(at)
    text = "\n".join(verdikte(at))
    for erwartet in PRESET_ZEILEN[name]:
        assert erwartet in text, (name, erwartet)


@pytest.mark.parametrize("netz", S.NETZ_SCHLUESSEL)
def test_jedes_netz_in_experiment_eins(netz):
    at = _fresh_app()
    at.sidebar.selectbox(key="netz").set_value(netz).run()
    ok(at)


@pytest.mark.parametrize("regel", G.EXP1_REGELN)
@pytest.mark.parametrize("c", S.C_WERTE)
def test_jede_regel_und_jedes_c_in_experiment_eins(regel, c):
    at = _fresh_app()
    at.sidebar.radio(key="regel").set_value(regel)
    at.sidebar.radio(key="c").set_value(c).run()
    ok(at)
    text = "\n".join(verdikte(at))
    assert ("bezifferte Ungleichung" in text) == (regel == G.R)


@pytest.mark.parametrize("netz2", S.NETZ_SCHLUESSEL)
def test_jedes_netz_in_experiment_zwei_mit_jedem_c(netz2):
    at = _fresh_app()
    at.sidebar.selectbox(key="netz2").set_value(netz2).run()
    for c in S.C_WERTE:
        at.sidebar.radio(key="c2").set_value(c).run()
        ok(at)


@pytest.mark.parametrize("netz3", S.GEWICHT_NETZE)
def test_experiment_drei(netz3):
    at = _fresh_app()
    at.sidebar.selectbox(key="netz3").set_value(netz3).run()
    for c in (1, 4):
        at.sidebar.radio(key="c3").set_value(c).run()
        ok(at)
        assert any("Die Zusage gilt nur für die Zuggewichte." in v for v in verdikte(at))


def test_experiment_vier_seed_und_anteile():
    at = _fresh_app()
    for seed in (0, C.SEED_MAX):
        at.sidebar.number_input(key="strassenseed").set_value(seed).run()
        ok(at)
    for anteil in (C.ANTEIL_MIN, 17, C.ANTEIL_MAX):
        at.sidebar.slider(key="anteil").set_value(anteil).run()
        ok(at)
    assert any("0 von 10 Netzen" in v for v in verdikte(at))


def test_zufalls_seed_aendert_experiment_eins():
    at = _fresh_app()
    vorher = [m.value for m in at.metric][:4]
    at.sidebar.selectbox(key="netz").set_value("dicht3")
    at.sidebar.number_input(key="seed").set_value(5).run()
    ok(at)
    eins = [m.value for m in at.metric][:4]
    at.sidebar.number_input(key="seed").set_value(6).run()
    assert eins != [m.value for m in at.metric][:4] and eins != vorher


@pytest.mark.parametrize("n", [20, 1000])
def test_zusage_rechner_an_den_raendern(n):
    at = _fresh_app()
    at.selectbox(key="zusage_n").set_value(n).run()
    for eps in (0.2, 1.0):
        at.slider(key="zusage_eps").set_value(eps).run()
        ok(at)


def test_zusage_rechner_warnt_ausserhalb_des_bereichs_des_satzes():
    at = _fresh_app()
    at.selectbox(key="zusage_n").set_value(20)
    at.slider(key="zusage_eps").set_value(0.2).run()
    assert any("Satz 1 gilt dort nicht" in c.value for c in at.caption)


def test_permalink_wird_uebernommen_und_begrenzt():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in {"netz": "hallen", "c": "0.5", "regel": "gleich", "seed": "12", "netz2": "dreiecksfrei6", "c2": "4", "netz3": "knoten", "c3": "1",
                 "anteil": "99", "sseed": "-4"}.items():
        at.query_params[k] = v
    at.run()
    ok(at)
    s = at.session_state
    assert (s["netz"], s["c"], s["regel"], s["seed"], s["netz2"], s["c2"], s["netz3"], s["c3"], s["anteil"], s["strassenseed"]) == (
        "hallen", 0.5, "gleich", 12, "dreiecksfrei6", 4, "knoten", 1, 25, 0)


def test_unsinniger_permalink_wird_verworfen():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in {"netz": "mond", "c": "3", "regel": "wald15", "anteil": "x"}.items():
        at.query_params[k] = v
    at.run()
    ok(at)
    assert at.session_state["netz"] == P.SETTING_SPECS["netz"].default and at.session_state["c"] == 2 and at.session_state["regel"] == G.R


def test_worst_case_groesstes_netz_mit_den_meisten_zuegen():
    at = _fresh_app()
    at.sidebar.selectbox(key="netz").set_value("dicht3")
    at.sidebar.radio(key="c").set_value(4)
    at.sidebar.selectbox(key="netz3").set_value("punktnetz")
    at.sidebar.radio(key="c3").set_value(4)
    at.sidebar.slider(key="anteil").set_value(C.ANTEIL_MAX).run()
    ok(at)


def test_alle_formelbloecke_stehen_einzeln():
    """Jede Anzeigeformel ist ein eigener $$-Block mit Leerzeilen davor und danach (sonst überläuft sie bei 375 px)."""
    quelle = Path(APP_PATH).read_text(encoding="utf-8")
    zeilen = quelle.split("\n")
    marken = [i for i, z in enumerate(zeilen) if z.strip() == "$$"]
    assert marken and len(marken) % 2 == 0
    for auf, zu in zip(marken[::2], marken[1::2]):
        assert zeilen[auf - 1].strip() == "" and zeilen[zu + 1].strip() == ""
    assert "$$" not in "\n".join(z for z in zeilen if z.strip() != "$$")
