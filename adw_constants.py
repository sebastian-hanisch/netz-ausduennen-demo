"""Konstanten: Regler, Beschriftungen, Farben und Presets (ohne Streamlit)."""

import adw_experimente as X
import adw_regeln as G
import adw_scenario as S
import adw_streichen as ST

SEED_MAX = 999_999
DEFAULT_SEED = 314
DEFAULT_STRASSEN_SEED = 58
ANTEIL_MIN, ANTEIL_MAX, DEFAULT_ANTEIL = 5, S.ANTEIL_HOECHSTENS, 10
# Rechenaufwand live: Experiment 1 und 3 je höchstens 100 bzw. 300 Eigenwertzerlegungen bei n ≤ 200; Experiment 4 höchstens 53 Inversionen (n = 150).
STREU_KANTEN_MAX = 1500           # so viele Kanten innen höchstens im Streubild R gegen Gradterm

NETZ_TEXT = {k: f.text for k, f in S.FAMILIEN.items()}
NETZ_KURZ = {k: f.kurz for k, f in S.FAMILIEN.items()}

REGEL_TEXT = {G.R: "nach R", G.GLEICH: "gleichverteilt", G.GRADTERM: "Gradterm", G.BRUECKEN: "Brückensuche + gleich", G.NACHBARN: "Nachbarn",
              G.MISCHUNG: "Mischung", G.WALD15: "Wälder α = 1,5", G.WALD05: "Wälder α = 0,5"}
REGEL_ERKLAERT = {
    G.R: "p proportional zum effektiven Widerstand R der Kante",
    G.GLEICH: "jede Kante gleich wahrscheinlich",
    G.GRADTERM: "p proportional zu 1/d_u + 1/d_v (die zwei Endgrade)",
    G.BRUECKEN: "jede Brücke bleibt fest mit Gewicht 1 (zusätzlich zu den q Zügen), die Züge gehen gleichverteilt auf den Rest",
    G.NACHBARN: "p proportional zu 1/(1 + Zahl gemeinsamer Nachbarn der Endknoten)",
    G.MISCHUNG: "je zur Hälfte gleichverteilt und „Nachbarn“",
    G.WALD15: "Kanten gierig in Spannwälder zerlegt, p proportional zu (1/Waldnummer)^1,5",
    G.WALD05: "Kanten gierig in Spannwälder zerlegt, p proportional zu (1/Waldnummer)^0,5",
}
WISSEN = (
    ("gleichverteilt", "nichts", "keiner"),
    ("Gradterm", "zwei Grade je Kante", "zählen"),
    ("Brückensuche + gleich", "welche Kanten Brücken sind (ganzes Netz)", "eine Tiefensuche"),
    ("Nachbarn, Mischung", "je Kante die zwei Nachbarlisten", "Listen schneiden"),
    ("Wälder", "ganzes Netz", "gierige Zerlegung, kein Gleichungssystem"),
    ("nach R", "ganzes Netz, alle Umwege", "ein Gleichungssystem (hier exakt gelöst: Wissens- und Rechenvorteil)"),
)
GEWICHT_TEXT = {X.ZUG: "Zuggewichte: Züge/(q·p) (Verfahren)", X.PI: "1/π, π = Wahrscheinlichkeit behalten (ohne Zusage)",
                X.BESTE: "alle 1, beste gemeinsame Skala (mit Kenntnis des Ausgangsnetzes)", X.KANTENZAHL: "alle 1, Skala m/behalten (nur die Kantenzahlen)"}
GEWICHT_KURZ = {X.ZUG: "Zuggewichte", X.PI: "1/π", X.BESTE: "beste Skala", X.KANTENZAHL: "Skala m/behalten"}
FOLGE_TEXT = {ST.KLEIN_EINMAL: "kleinstes R zuerst, einmal gerechnet", ST.KLEIN_NEU: "kleinstes R, nach jeder Streichung neu",
              ST.GROSS_EINMAL: "größtes R zuerst, einmal gerechnet", ST.ZUFAELLIG: "zufällig (Mittel über 50 Folgen)"}
FOLGE_KURZ = {ST.KLEIN_EINMAL: "klein, einmal", ST.KLEIN_NEU: "klein, neu", ST.GROSS_EINMAL: "groß, einmal", ST.ZUFAELLIG: "zufällig"}

# Farben (je Regel bzw. Folge eine, dazu Strichart, damit auch ohne Farbe unterscheidbar)
REGEL_FARBE = {G.R: "#1f6f8b", G.GLEICH: "#8c8c8c", G.GRADTERM: "#b08d57", G.BRUECKEN: "#6a4c93", G.NACHBARN: "#3a7d44", G.MISCHUNG: "#7bb274",
               G.WALD15: "#a23b72", G.WALD05: "#d17ba8"}
FARBE_ZUSAMMEN, FARBE_ZERFALLEN = "#1f6f8b", "#c8553d"
FARBE_INNEN, FARBE_QUER = "rgba(110,110,110,0.45)", "#e07a1f"
FARBE_NICHT = "rgba(200,85,61,0.85)"
FOLGE_FARBE = {ST.KLEIN_EINMAL: "#c8553d", ST.KLEIN_NEU: "#1f6f8b", ST.GROSS_EINMAL: "#6a4c93", ST.ZUFAELLIG: "#8c8c8c"}
FOLGE_STRICH = {ST.KLEIN_EINMAL: "solid", ST.KLEIN_NEU: "dash", ST.GROSS_EINMAL: "dot", ST.ZUFAELLIG: "dashdot"}


def _preset(netz, c, regel, netz2, c2, netz3, c3, anteil=DEFAULT_ANTEIL):
    return {"netz": netz, "c": c, "regel": regel, "seed": DEFAULT_SEED, "netz2": netz2, "c2": c2, "netz3": netz3, "c3": c3, "anteil": anteil,
            "strassenseed": DEFAULT_STRASSEN_SEED}


PRESETS = {
    "Eine Tür": _preset("voll1", 2, G.R, "voll1", 2, "voll1", 2),
    "Drei Querverbindungen": _preset("voll3", 2, G.R, "voll3", 2, "voll3", 2),
    "Zehn Querverbindungen": _preset("voll10", 2, G.R, "voll10", 2, "voll3", 2),
    "Dreiecksfrei": _preset("dreiecksfrei3", 2, G.NACHBARN, "dreiecksfrei3", 2, "voll3", 2),
    "Vollständiges Netz: kein Unterschied": _preset("vollstaendig", 2, G.GLEICH, "vollstaendig", 2, "vollstaendig", 2),
    "Gitterhallen: nichts zu sparen": _preset("hallen", 2, G.R, "hallen", 2, "voll1", 2),
    "Straßenähnlich: Streichen": _preset("voll1", 2, G.R, "voll1", 2, "voll1", 2, anteil=15),
}
PRESET_HELP = {
    "Eine Tür": "Zwei vollständige Hälften K60, eine einzige Querverbindung (eine Brücke), c = 2.",
    "Drei Querverbindungen": "Zwei vollständige Hälften K60 mit drei Querverbindungen, c = 2: hier gibt es keine Brücke mehr.",
    "Zehn Querverbindungen": "Zwei vollständige Hälften K60 mit zehn Querverbindungen, c = 2 (eine eigene Netzfamilie, keine Ergänzung der drei).",
    "Dreiecksfrei": "Zwei Hälften je K30,30 mit drei Querverbindungen: ohne Dreiecke ist die Nachbarnregel dasselbe wie gleichverteiltes Ziehen.",
    "Vollständiges Netz: kein Unterschied": "150 Knoten, jede mit jeder verbunden: R, gleichverteilt, Gradterm und Nachbarn sind dieselbe Verteilung.",
    "Gitterhallen: nichts zu sparen": "Zwei Gitterhallen 10×10 mit einer Tür, c = 2: fast jede Kante wird gezogen.",
    "Straßenähnlich: Streichen": "Experiment 4: 15 % der Kanten eines straßenähnlichen Netzes streichen, ohne neue Gewichte.",
}
