"""Die Rechnungen der vier Experimente (ohne Streamlit)."""

from dataclasses import dataclass, field

import numpy as np

import adw_algorithm as A
import adw_netze as N
import adw_regeln as G
import adw_scenario as S
import adw_streichen as ST
import adw_widerstand as W
from adw_zufall import ZWECK_STREICHEN, BlockZufall, abgeleitet

LIVE_ZIEHUNGEN = 100
ZUG, PI, BESTE, KANTENZAHL = "zug", "pi", "beste", "kantenzahl"
GEWICHTUNGEN = (ZUG, PI, BESTE, KANTENZAHL)


@dataclass
class Vorbereitet:
    """Alles, was je Netz nur einmal gerechnet wird."""
    g: N.Netz
    kanten: np.ndarray
    r: np.ndarray            # R je Kante
    B: np.ndarray
    quer: np.ndarray
    wald_seed: int
    _verteilungen: dict = field(default_factory=dict)

    def verteilung(self, regel: str) -> G.Verteilung:
        if regel not in self._verteilungen:
            self._verteilungen[regel] = G.verteilung(regel, self.g, self.r, self.wald_seed)
        return self._verteilungen[regel]


def vorbereite(g: N.Netz, wald_seed: int = 0) -> Vorbereitet:
    return Vorbereitet(g, N.kantenfeld(g), W.kantenwiderstand(g), W.weissung(g), N.quermaske(g), wald_seed)


def zufallszahlen(seed: int, ziehungen: int, q: int) -> np.ndarray:
    return BlockZufall(seed).random(ziehungen * q).reshape(ziehungen, q)


def zieh_ziehungen(v: Vorbereitet, regel: str, u: np.ndarray) -> tuple:
    """Je Zeile von u eine Ziehung. Rückgabe (Liste der Ziehungen, Gewichte der ersten Ziehung)."""
    vt = v.verteilung(regel)
    ergebnisse, erste = [], None
    for zeile in u:
        z, w = A.eine_ziehung(v.g.n, v.kanten, v.B, v.quer, vt.p, vt.fest, zeile)
        ergebnisse.append(z)
        if erste is None:
            erste = w
    return ergebnisse, erste


def zelle(vorbereitete: list, regel: str, c: float, ziehungen: int, seeds: list) -> A.Zelle:
    """Eine Zelle über eine oder mehrere Netze einer Familie; `seeds[i]` wählt die Züge auf Netz i."""
    alle = []
    for v, seed in zip(vorbereitete, seeds):
        u = zufallszahlen(seed, ziehungen, A.zuege(v.g.n, c))
        alle += zieh_ziehungen(v, regel, u)[0]
    return A.sammle(alle)


# ----------------------------------------------------------------------------------------------------------------------------------
# Experiment 1
# ----------------------------------------------------------------------------------------------------------------------------------

@dataclass
class Exp1:
    q: int
    zelle: A.Zelle
    gewichte: np.ndarray     # Gewichte der ersten Ziehung (0 = nicht behalten)


def experiment1(v: Vorbereitet, regel: str, c: float, seed: int, schluessel: str, ziehungen: int = LIVE_ZIEHUNGEN) -> Exp1:
    q = A.zuege(v.g.n, c)
    u = zufallszahlen(S.zieh_seed(seed, schluessel, 0, c), ziehungen, q)
    ergebnisse, erste = zieh_ziehungen(v, regel, u)
    return Exp1(q, A.sammle(ergebnisse), erste)


# ----------------------------------------------------------------------------------------------------------------------------------
# Experiment 2: was an den Querverbindungen passiert
# ----------------------------------------------------------------------------------------------------------------------------------

def keine_quer(vt: G.Verteilung, quer: np.ndarray, q: int) -> float | None:
    """Exakte Wahrscheinlichkeit, dass in q Zügen keine Querverbindung gezogen wird und auch keine fest bleibt (None ohne Querverbindungen)."""
    if not quer.any():
        return None
    if vt.fest[quer].any():
        return 0.0
    return float((1.0 - vt.p[quer].sum()) ** q)


def r_gegen_gradterm(v: Vorbereitet) -> dict:
    """R und Gradterm je Kante: relative Abweichung |R − Gradterm| / R über alle Kanten und, bei zwei Hälften, innen und quer."""
    gt = W.grad_term(v.g)
    rel = np.abs(v.r - gt) / v.r
    erg = {"rel_median": float(np.median(rel)), "rel_max": float(rel.max())}
    if v.quer.any():
        innen = ~v.quer
        erg.update({
            "r_quer": float(np.median(v.r[v.quer])), "r_innen": float(np.median(v.r[innen])),
            "gt_quer": float(np.median(gt[v.quer])), "gt_innen": float(np.median(gt[innen])),
            "rel_quer": float(np.median(rel[v.quer])), "rel_innen": float(np.median(rel[innen])), "rel_innen_max": float(rel[innen].max()),
            "r_ueber_gt_quer": float(np.median(v.r[v.quer] / gt[v.quer])), "r_ueber_gt_innen": float(np.median(v.r[innen] / gt[innen])),
            "anzahl_quer": int(v.quer.sum()),
            "gt_rang_quer": float(np.mean([np.mean(gt[innen] < g) for g in gt[v.quer]])),
            "r_rang_quer": float(np.mean([np.mean(v.r[innen] < x) for x in v.r[v.quer]])),
        })
    return erg


# ----------------------------------------------------------------------------------------------------------------------------------
# Experiment 3: vier Gewichtungen auf derselben gezogenen Kantenmenge (gezogen nach R)
# ----------------------------------------------------------------------------------------------------------------------------------

def vier_gewichtungen(v: Vorbereitet, u: np.ndarray) -> tuple:
    """Eine Ziehung nach R mit den Zufallszahlen u: ε je Gewichtung. Rückgabe (zerfallen, {Gewichtung: ε}, Anteil behalten, Skalen)."""
    p = v.verteilung(G.R).p
    q = len(u)
    zahl = A.ziehe_zahlen(p, u)
    gezogen = zahl > 0
    zusammen = A.ist_zusammenhaengend(v.g.n, v.kanten[gezogen])
    eps = {}
    for name, w in ((ZUG, A.gewichte_zug(zahl, p, q, np.zeros(len(p), dtype=bool))), (PI, A.gewichte_pi(zahl, p, q))):
        eps[name] = A.eps_aus(*A.spektrum(v.B, v.kanten, w, zusammen))
    lmin, lmax = A.spektrum(v.B, v.kanten, gezogen.astype(float), zusammen)
    skala = len(p) / int(gezogen.sum())
    eps[BESTE] = A.beste_skala_eps(lmin, lmax)
    eps[KANTENZAHL] = A.eps_skala(lmin, lmax, skala)
    return not zusammen, eps, float(gezogen.mean()), (2.0 / (lmin + lmax), skala)


@dataclass
class Exp3:
    q: int
    zerfallen: int
    ziehungen: int
    eps: dict                # Gewichtung -> Feld je Ziehung
    behalten: float

    def mediane(self) -> dict:
        return {k: float(np.median(v)) for k, v in self.eps.items()}


def experiment3(v: Vorbereitet, c: float, zug_seed: int, ziehungen: int = LIVE_ZIEHUNGEN) -> Exp3:
    q = A.zuege(v.g.n, c)
    u = zufallszahlen(zug_seed, ziehungen, q)
    ergebnisse = [vier_gewichtungen(v, zeile) for zeile in u]
    return Exp3(q, sum(int(e[0]) for e in ergebnisse), ziehungen, {k: np.array([e[1][k] for e in ergebnisse]) for k in GEWICHTUNGEN},
                float(np.mean([e[2] for e in ergebnisse])))


# ----------------------------------------------------------------------------------------------------------------------------------
# Experiment 4: streichen ohne neue Gewichte
# ----------------------------------------------------------------------------------------------------------------------------------

def experiment4(seed: int) -> tuple:
    """(Netz, Folgen) eines straßenähnlichen Netzes mit dem Zufalls-Seed der Seite."""
    g = S.strasse(abgeleitet(seed, ZWECK_STREICHEN, 1_000))
    folgen = ST.alle_folgen(g, S.ANTEIL_HOECHSTENS, S.STRASSE_ZUFALLSFOLGEN, abgeleitet(seed, ZWECK_STREICHEN, 2_000))
    return g, folgen


# ----------------------------------------------------------------------------------------------------------------------------------
# Nur der Zusammenhang (viele Ziehungen, ohne Eigenwerte)
# ----------------------------------------------------------------------------------------------------------------------------------

def zerfall_zaehlen(v: Vorbereitet, regel: str, c: float, ziehungen: int, seed: int) -> int:
    """Wie viele von `ziehungen` gezogenen Netzen sind zerfallen? Ohne Eigenwerte, also für viele Ziehungen."""
    vt = v.verteilung(regel)
    q = A.zuege(v.g.n, c)
    rng = BlockZufall(seed)
    zahl = 0
    for _ in range(ziehungen):
        w = A.ziehe_zahlen(vt.p, rng.random(q))
        behalten = (w > 0) | vt.fest
        zahl += not A.ist_zusammenhaengend(v.g.n, v.kanten[behalten])
    return zahl
