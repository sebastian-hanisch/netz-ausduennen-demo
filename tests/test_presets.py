"""Presets: vollständig, gültige Werte, Standard-Preset = Standardeinstellungen; die Gegenproben der Verdikte je Preset."""

import adw_constants as C
import adw_daten as D
import adw_evaluation as E
import adw_presets as P
import adw_regeln as G


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_valid():
    for preset in C.PRESETS.values():
        for key, wert in preset.items():
            assert P.eingerastet(P.SETTING_SPECS[key], wert) == wert, key


def test_default_preset_equals_the_default_settings():
    erstes = C.PRESETS[next(iter(C.PRESETS))]
    assert all(erstes[k] == s.default for k, s in P.SETTING_SPECS.items())


def test_zahl_c_nimmt_nur_die_angebotenen_werte():
    assert P._zahl_c("2") == 2 and P._zahl_c("2.0") == 2 and P._zahl_c("0.5") == 0.5
    try:
        P._zahl_c("3")
    except ValueError:
        return
    raise AssertionError("c = 3 ist nicht angeboten")


def regelverdikt(daten, netz, c):
    return E.verdict_regeln(D.regelzellen(daten, netz, c), c, D.info(daten, netz))[1]


def gleiche(daten, netz, c):
    z = D.regelzellen(daten, netz, c)
    return {r for r in G.REGELN if r != G.R and E.gleichauf(z[r], z[G.R])}


def test_gegenprobe_eine_tuer_nennt_die_brueckensuche(daten):
    assert "Brückensuche + gleich" in regelverdikt(daten, "voll1", 2)


def test_gegenprobe_drei_querverbindungen_nennt_nachbarn_und_mischung(daten):
    assert gleiche(daten, "voll3", 2) == {G.NACHBARN, G.MISCHUNG}


def test_gegenprobe_dreiecksfrei_drei_bei_c2_keine(daten):
    assert gleiche(daten, "dreiecksfrei3", 2) == set()
    assert "keine gleichauf" in regelverdikt(daten, "dreiecksfrei3", 2)


def test_gegenprobe_vollstaendig_gleichverteilt_gleichauf(daten):
    assert {G.GLEICH, G.GRADTERM, G.NACHBARN, G.MISCHUNG, G.BRUECKEN} <= gleiche(daten, "vollstaendig", 2)


def test_jedes_preset_hat_die_erwartete_verdiktart(daten):
    soll = {"Eine Tür": "info", "Drei Querverbindungen": "info", "Zehn Querverbindungen": "info", "Dreiecksfrei": "success",
            "Vollständiges Netz: kein Unterschied": "info", "Gitterhallen: nichts zu sparen": "info", "Straßenähnlich: Streichen": "info"}
    for name, preset in C.PRESETS.items():
        art, _ = E.verdict_regeln(D.regelzellen(daten, preset["netz2"], preset["c2"]), preset["c2"], D.info(daten, preset["netz2"]))
        assert art == soll[name], name
