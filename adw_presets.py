"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio). Alle Regler stehen in jedem Lauf in der Seitenleiste."""

import random
from dataclasses import dataclass

import streamlit as st

import adw_constants as C
import adw_regeln as G
import adw_scenario as S


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: object
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None


_STANDARD = C.PRESETS[next(iter(C.PRESETS))]


def _zahl_c(text):
    """„0.5“, „1“, „2“, „4“ -> der gleiche Wert, wie er in den Auswahlmöglichkeiten steht (0.5, 1, 2, 4)."""
    wert_ = float(text)
    for c in S.C_WERTE:
        if wert_ == c:
            return c
    raise ValueError(f"unbekanntes c: {text}")


def _spec(state_key, url, caster, lo=None, hi=None, options=None):
    return state_key, SettingSpec(url, caster, _STANDARD[state_key], lo, hi, options)


SETTING_SPECS = dict([
    _spec("netz", "netz", str, options=S.NETZ_SCHLUESSEL),
    _spec("c", "c", _zahl_c, options=S.C_WERTE),
    _spec("regel", "regel", str, options=G.EXP1_REGELN),
    _spec("seed", "seed", int, 0, C.SEED_MAX),
    _spec("netz2", "netz2", str, options=S.NETZ_SCHLUESSEL),
    _spec("c2", "c2", _zahl_c, options=S.C_WERTE),
    _spec("netz3", "netz3", str, options=S.GEWICHT_NETZE),
    _spec("c3", "c3", _zahl_c, options=(1, 2, 4)),
    _spec("anteil", "anteil", int, C.ANTEIL_MIN, C.ANTEIL_MAX),
    _spec("strassenseed", "sseed", int, 0, C.SEED_MAX),
])
PRESET_KEYS = {key: key for key in SETTING_SPECS}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def eingerastet(spec: SettingSpec, wert_):
    """Zahlen auf die Grenzen begrenzt; ein Wert außerhalb der Auswahlmöglichkeiten gibt None."""
    if spec.options is not None:
        return wert_ if wert_ in spec.options else None
    if spec.lo is not None:
        wert_ = max(spec.lo, wert_)
    if spec.hi is not None:
        wert_ = min(spec.hi, wert_)
    return wert_


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                wert_ = eingerastet(spec, spec.caster(qp[spec.url_param]))
            except (ValueError, TypeError):
                continue
            if wert_ is not None:
                st.session_state[state_key] = wert_
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name][key]


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos, über alle Regler aus SETTING_SPECS)."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(state_key, spec.default) == preset.get(state_key, spec.default) for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed"] = random.randint(0, C.SEED_MAX)
