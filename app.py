"""Netz ausdünnen - wann braucht man den Widerstand? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Netz soll mit weniger Kanten auskommen: Kanten werden zufällig gezogen und neu gewichtet (Verfahren von Spielman und Srivastava, Ziehen nach dem
effektiven Widerstand R). Die Seite misst, welche einfacheren Regeln wo gleichauf sind, was die neuen Gewichte leisten, was beim Streichen ohne Gewichte
passiert und was eine bezifferte Zusage verlangt. Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import adw_algorithm as A
import adw_constants as C
import adw_daten as D
import adw_evaluation as E
import adw_experimente as X
import adw_hand as H
import adw_karte as K
import adw_regeln as G
import adw_scenario as S
import adw_streichen as ST
import adw_visualization as V
import adw_widerstand as W
import adw_zusage as Z
from adw_layout import dunkles_design, kopf_css
from adw_presets import bounds, init_session_state_defaults, load_permalink_settings, randomize_seed, sidebar_presets, sync_query_params

st.set_page_config(page_title="Netz ausdünnen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return D.laden()


@st.cache_data(show_spinner=False, max_entries=24)
def _vorbereitet(netz, seed):
    return X.vorbereite(S.baue(netz, seed, 0), S.wald_seed(seed, netz, 0))


@st.cache_data(show_spinner=False, max_entries=48)
def _exp1(netz, seed, c, regel):
    return X.experiment1(_vorbereitet(netz, seed), regel, c, seed, netz)


@st.cache_data(show_spinner=False, max_entries=24)
def _exp3(netz, seed, c):
    return X.experiment3(_vorbereitet(netz, seed), c, S.zieh_seed(seed, netz, 1, c))


@st.cache_data(show_spinner=False, max_entries=12)
def _exp4(seed):
    return X.experiment4(seed)


@st.cache_data(show_spinner=False)
def _hand():
    v = H.verteilungen()
    tuer = H.tuer_index()
    zeilen = {r: {"tuer": float(v[r][tuer]), "nie10": H.tuer_nie(v[r], 10), "zus10": H.p_zusammenhaengend(v[r], 10),
                  "zus21": H.p_zusammenhaengend(v[r], 21)} for r in H.HAND_REGELN}
    g = H.netz()
    return {"zeilen": zeilen, "wechsel": H.wechsel_zu_nachbarn(), "r": W.kantenwiderstand(g), "gt": W.grad_term(g), "eps_einmal": H.eps_je_kante_einmal()}


def z(x, stellen=2):
    return E.zahl(x, stellen)


def tabelle(kopf, zeilen):
    """Markdown-Tabelle (scrollt auf dem Telefon über das Stylesheet unten)."""
    teile = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    teile += ["| " + " | ".join(str(c) for c in zeile) + " |" for zeile in zeilen]
    st.markdown("\n".join(teile))


def zelle_kurz(zz):
    return f"{zz['zerfallen']}/{zz['ziehungen']}; {z(zz['eps_median'])}"


def gross(text):
    """Erster Buchstabe groß (Netzbeschreibungen beginnen klein)."""
    return text[0].upper() + text[1:]


daten = _daten()

# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in adw_layout.py).
st.html(kopf_css(dunkles_design()))
st.html('<style>[data-testid="stMarkdownContainer"] table { display: block; overflow-x: auto; max-width: 100%; }</style>')
with st.container(key="kopf"):
    st.title("✂️ Netz ausdünnen – wann braucht man den Widerstand?")
st.markdown(
    """
Die Demo „Widerstand als Netzmaß“ ordnet Knotenpaare und findet, dass R auf dichten Netzen ohne Engpass Nichtnachbarn fast wie die zwei Endgrade ordnet.
Diese Demo stellt eine andere Aufgabe (Kanten zufällig ziehen und umgewichten): An den wenigen Engpasskanten folgt R nicht den Graden, und beim Ziehen
nach R blieb in den gemessenen Netzen ab c = 2 (q = c·n·ln n Züge) jede Ziehung zusammenhängend; wo die Bauart es zulässt, leisten das auch einfachere
Regeln (bei genau einer Tür die Brückensuche, auf dichten Netzen mit vielen Dreiecken das Zählen gemeinsamer Nachbarn), während bei c = 2 auf den
gemessenen dreiecksfreien Hälften ein Teil der gleichverteilten Ziehungen zerfiel und keine nach R (bei je K30,30 mit drei Querverbindungen deutlich; mit
sechs und auf den zufällig verdrahteten Hälften nur wenige). Verglichen sind nur die gezeigten Regeln; dass es auf dreiecksfreien Netzen ohne R nicht
geht, ist damit nicht gezeigt.

**R** ist der **effektive Widerstand** zwischen den zwei Enden einer Kante, wenn jede Kante ein Widerstand von 1 Ohm ist. Die Seite gehört zur Reihe
„Irrfahrten auf Netzen“.

Weiter unten: **❓ Kernfragen**, vier **🔬 Experimente**, der Expander **🧮 Die Zusage**, **🚧 Wo die Annahmen enden** und die Expander
**⚠️ Annahmen, Grenzen und bekannte Probleme** und **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert Netz ausdünnen", expanded=True):
    st.markdown(
        """
1. **Ziehen.** q-mal wird mit Zurücklegen eine Kante gezogen, mit q = c·n·ln n (n Knoten). Kante e wird je Zug mit Wahrscheinlichkeit p_e getroffen; die
   **Ziehregel** legt p_e fest. Nie gezogene Kanten fallen weg.
2. **Umgewichten.** Jeder Zug einer Kante gibt ihr 1/(q·p_e) Gewicht dazu. So hat jede Kante im Mittel wieder das Gewicht 1: selten gezogene Kanten
   zählen, wenn sie gezogen werden, mehr.
3. **Vergleichen.** Das neue Netz H wird mit dem alten G über die quadratische Form verglichen (die Summe über alle Kanten von Gewicht mal quadriertem
   Wertunterschied der zwei Enden). **ε** ist die größte relative Abweichung über alle Werteverteilungen. ε = 0 heißt gleich; ein **zerfallenes** H hat
   immer ε ≥ 1. Bei den hier gemessenen Zugzahlen ist ε noch groß: beim Ziehen nach R im Median je nach Netz 0,78 bis 0,84 bei c = 2 und 0,53 bis 0,58
   bei c = 4, also weicht die Form für manche Werteverteilung um mehr als die Hälfte ab.
4. **Ziehen nach R** (Spielman und Srivastava): p_e proportional zu R. R einer Kante ist der Anteil der Spannbäume, die sie enthalten (Demo
   [Zufällige Spannbäume](https://sebastianhanisch-random-spanning-tree-demo.streamlit.app/)); eine Brücke hat R = 1, die Summe aller R ist n − 1.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("✂️ Experiment 1: ziehen und umgewichten")
    st.selectbox("Netz", S.NETZ_SCHLUESSEL, key="netz", format_func=C.NETZ_TEXT.get, help="Netze mit Zufall wählt der Zufalls-Seed.")
    st.radio("c (Zahl der Züge q = c·n·ln n)", S.C_WERTE, key="c", format_func=E.c_text, horizontal=True)
    st.radio("Ziehregel", G.EXP1_REGELN, key="regel", format_func=C.REGEL_TEXT.get, help="Die übrigen Regeln vergleicht Experiment 2.")
    st.number_input("Zufalls-Seed", *bounds("seed"), key="seed", step=1,
                    help="Wählt die Züge in den Experimenten 1 und 3 und bei Netzen mit Zufall auch das Netz.")
    st.button("🎲 Neuen Zufalls-Seed ziehen", width="stretch", on_click=randomize_seed)

    st.header("🚪 Experiment 2: die Tür")
    st.selectbox("Netz (Regelvergleich)", S.NETZ_SCHLUESSEL, key="netz2", format_func=C.NETZ_TEXT.get,
                 help="Alle acht Regeln, vorgerechnet (festes Netz: 200 Ziehungen; Netz mit Zufall: 40 Netze zu je 10).")
    st.radio("c (Regelvergleich)", S.C_WERTE, key="c2", format_func=E.c_text, horizontal=True)

    st.header("⚖️ Experiment 3: Gewichte")
    st.selectbox("Netz (Gewichte)", S.GEWICHT_NETZE, key="netz3", format_func=C.NETZ_TEXT.get)
    st.radio("c (Gewichte)", (1, 2, 4), key="c3", format_func=E.c_text, horizontal=True)

    st.header("🗑️ Experiment 4: streichen")
    st.slider("Gestrichener Anteil (%)", *bounds("anteil"), key="anteil", help="Anteil der Kanten eines straßenähnlichen Netzes (150 Knoten, 210 Kanten).")
    st.number_input("Zufalls-Seed (Straßennetz)", *bounds("strassenseed"), key="strassenseed", step=1,
                    help="Wählt das straßenähnliche Netz und die 50 zufälligen Streichfolgen.")

aktuell = {key: st.session_state[key] for key in ("netz", "c", "regel", "seed", "netz2", "c2", "netz3", "c3", "anteil", "strassenseed")}
sync_query_params(aktuell)
netz, c, regel, seed = aktuell["netz"], aktuell["c"], aktuell["regel"], int(aktuell["seed"])
netz2, c2 = aktuell["netz2"], aktuell["c2"]
netz3, c3 = aktuell["netz3"], aktuell["c3"]
anteil, sseed = int(aktuell["anteil"]), int(aktuell["strassenseed"])

with st.spinner("Ziehe 100 Netze und rechne ihre Eigenwerte (bis zu wenige Sekunden) …"):
    v1 = _vorbereitet(netz, seed)
    e1 = _exp1(netz, seed, c, regel)
with st.spinner("Vergleiche vier Gewichtungen auf 100 gezogenen Netzen (wenige Sekunden) …"):
    v3 = _vorbereitet(netz3, seed)
    e3 = _exp3(netz3, seed, c3)
with st.spinner("Streiche Kanten und rechne R nach jeder Streichung neu …"):
    g4, folgen = _exp4(sseed)

k1 = e1.zelle.kennzahlen()
zusage1 = Z.eps_min(v1.g.n, e1.q) if regel == G.R else None
zellen2 = D.regelzellen(daten, netz2, c2)
info2 = D.info(daten, netz2)
med3 = e3.mediane()

# --- Kernfragen ------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfragen")
st.caption("Voraussetzungen aller Messungen: ungewichtete, zusammenhängende Ausgangsnetze mit höchstens 200 Knoten; gemessen wird die quadratische Form, "
           "nicht Wege oder Flüsse. Der Zusage-Rechner wertet nur Formeln aus, auch für 500 und 1 000 Knoten.")
st.markdown("**1. Welche Kanten darf man verlieren?**")
rg1 = X.r_gegen_gradterm(v1)
art, text = E.verdict_welche(f"Netz aus Experiment 1 ({C.NETZ_KURZ[netz]})", rg1)
getattr(st, art)(text)
st.markdown("**2. Braucht man dafür den Widerstand?**")
art, text = E.verdict_regeln(zellen2, c2, info2)
getattr(st, art)(f"Netz aus Experiment 2 ({C.NETZ_KURZ[netz2]}, vorgerechnet): " + text)
st.markdown("**3. Wozu die neuen Gewichte?**")
art, text = E.verdict_gewichte(med3, e3.zerfallen, e3.ziehungen, c3)
getattr(st, art)(f"Netz aus Experiment 3 ({C.NETZ_KURZ[netz3]}): " + text)

st.markdown("---")

# --- Experiment 1 ------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Ziehen und umgewichten")
st.markdown(f"**{gross(C.NETZ_TEXT[netz])}:** {v1.g.n} Knoten, {E.ganz(len(v1.g.kanten))} Kanten. Regel **{C.REGEL_TEXT[regel]}**: {C.REGEL_ERKLAERT[regel]}. "
            f"Gezogen werden q = {E.ganz(e1.q)} Kanten (c = {E.c_text(c)}), 100-mal.")
m1, m2, m3, m4 = st.columns(4)
m1.metric("zerfallen", f"{k1['zerfallen']}/100")
m2.metric("behalten", E.prozent(k1["behalten"]))
m3.metric("ε im Median", z(k1["eps_median"]))
m4.metric("Querschnitt-Fehler", "–" if k1["quer_median"] is None else z(k1["quer_median"]), help="Median über die 100 Ziehungen.")
links, rechts = st.columns(2)
with links:
    st.plotly_chart(K.gezogenes_netz(v1.g, e1.gewichte, v1.quer), width="stretch", key="netz_gezogen")
    st.caption("Die erste der 100 Ziehungen: dickere Linie = größeres neues Gewicht. Querverbindungen zwischen den zwei Hälften orange; rot gepunktet eine "
               "Querverbindung, die nicht gezogen wurde. Lage der Knoten nur zur Anschauung.")
with rechts:
    st.plotly_chart(V.eps_histogramm(e1.zelle.eps, e1.zelle.zerfallen), width="stretch", key="eps_hist")
    st.caption("ε je Ziehung; zerfallene Netze (ε ≥ 1) schraffiert. Gepunktet ε = 1. Es gibt keinen Deckel bei 1."
               + (" Der Querschnitt-Fehler ist |neues Gewicht aller Querverbindungen − ihre Zahl| / ihre Zahl." if v1.quer.any() else ""))
art, text = E.verdict_ziehen(e1.q, c, k1["zerfallen"], k1["ziehungen"], k1["behalten"], regel == G.R, zusage1)
getattr(st, art)(text)

st.markdown("---")

# --- Experiment 2 ------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Die Tür – wann braucht man R?")
st.markdown("**Die Tür auf sechs Knoten.** Zwei Dreiecke {0,1,2} und {3,4,5}, verbunden durch die eine Kante 2–3. R ist 2/3 auf den sechs "
            "Dreieckskanten und 1 auf der Tür. Der **Gradterm** 1/d_u + 1/d_v gibt der Tür dagegen den **kleinsten** Wert (2/3 gegen 5/6 und 1): an der "
            "Tür kehrt sich die Rangfolge um.")
hand = _hand()
links, rechts = st.columns([1, 1.5])
with links:
    st.plotly_chart(K.handnetz_bild(H.netz()), width="stretch", key="hand_bild")
with rechts:
    tabelle(["Regel", "p der Tür je Zug", "Tür in 10 Zügen nie", "zusammenhängend, q = 10", "zusammenhängend, q = 21"],
            [[C.REGEL_TEXT[r], z(hand["zeilen"][r]["tuer"], 3), z(hand["zeilen"][r]["nie10"], 4), z(hand["zeilen"][r]["zus10"], 4),
              z(hand["zeilen"][r]["zus21"], 4)] for r in H.HAND_REGELN])
    st.caption("Exakt über alle Mengen gezogener Kanten.")
st.markdown(f"Für q = 5 bis 40 Züge hängt das gezogene Handnetz nach R häufiger zusammen als gleichverteilt, und gleichverteilt häufiger als nach dem "
            f"Gradterm. Ab q = {hand['wechsel']} (bis 40) liegt aber die Nachbarnregel vorn: R ist **nicht** für jede Zugzahl die beste Ziehverteilung für "
            "den Zusammenhang. Wird bei 7 Zügen nach R jede Kante genau einmal gezogen, sind die Gewichte 15/14 (Dreiecke) und 5/7 (Tür), ε = 2/7.")

st.markdown(f"**{gross(C.NETZ_TEXT[netz2])}** bei c = {E.c_text(c2)} (q = {E.ganz(D.q(daten, netz2, c2))} im ersten Netz). Vorgerechnet: "
            + (f"{info2['netze']} Netze dieser Familie zu je {S.messziehungen(netz2)} Ziehungen" if info2["netze"] > 1
               else f"ein festes Netz, {S.messziehungen(netz2)} Ziehungen")
            + "; alle Regeln bekommen dieselben Zufallszahlen (gepaarte Ziehungen).")
zeilen2 = []
for r in G.REGELN:
    zz = zellen2[r]
    marke = "—" if r == G.R else ("ja" if E.gleichauf(zz, zellen2[G.R]) and not E.r_unzuverlaessig(zellen2[G.R]) else
                                  ("offen" if E.r_unzuverlaessig(zellen2[G.R]) else "nein"))
    zeilen2.append([C.REGEL_TEXT[r], f"{zz['zerfallen']}/{zz['ziehungen']}", z(zz["eps_median"], 3), E.prozent(zz["behalten"]),
                    "–" if zz["quer_median"] is None else z(zz["quer_median"]), E.wahrsch(D.keine_quer(daten, netz2, c2, r)), marke])
tabelle(["Regel", "zerfallen", "ε Median", "behalten", "Querschnitt-Fehler", "keine Querverbindung gezogen", "gleichauf mit R"], zeilen2)
st.caption("Gleichauf mit R: ε-Median höchstens 0,05 darüber und höchstens 5 von 100 Ziehungen mehr zerfallen. „Keine Querverbindung gezogen“ ist die "
           "exakte Wahrscheinlichkeit auf dem ersten vorgerechneten Netz; bei der Brückensuche bleibt eine Brücke immer. Gleiches q heißt nicht gleich "
           "viele Kanten. ε ≥ 1 kann auch ein zusammenhängendes Netz haben.")
b1, b2 = st.columns(2)
with b1:
    st.plotly_chart(V.regel_balken(zellen2, "zerfall", "zerfallen (% der Ziehungen)"), width="stretch", key="balken_zerfall")
with b2:
    st.plotly_chart(V.regel_balken(zellen2, "eps", "ε im Median"), width="stretch", key="balken_eps")
st.caption("Rot gestrichelt: die Grenze für „gleichauf mit R“.")
art, text = E.verdict_regeln(zellen2, c2, info2)
getattr(st, art)(text)

st.markdown("**Was jede Regel weiß**")
tabelle(["Regel", "weiß", "Aufwand"], [list(zeile) for zeile in C.WISSEN])

st.markdown("**Warum: wo R nicht den Graden folgt**")
v2 = _vorbereitet(netz2, S.MESS_SEED)
rg2 = X.r_gegen_gradterm(v2)
st.plotly_chart(V.r_gegen_gradterm_bild(v2.r, W.grad_term(v2.g), v2.quer), width="stretch", key="r_gt_bild")
if "anzahl_quer" in rg2:
    st.caption(f"Erstes vorgerechnetes Netz. Auf den Querverbindungen ist R im Median {z(rg2['r_ueber_gt_quer'], 1)}-mal so groß wie der Gradterm, innen "
               f"{z(rg2['r_ueber_gt_innen'], 2)}-mal. |R − Gradterm|/R ist innen im Median {E.prozent(rg2['rel_innen'])}, quer {E.prozent(rg2['rel_quer'])}. "
               f"Jede Querverbindung hat ein größeres R als {E.prozent(rg2['r_rang_quer'], 0)} der Kanten innen.")
else:
    st.caption(f"Erstes vorgerechnetes Netz ohne Engpass: |R − Gradterm|/R im Median {E.prozent(rg2['rel_median'])}, höchstens "
               f"{E.prozent(rg2['rel_max'])}.")

zv = daten["zusammenhang"]


def cell(netz_, c_, regel_):
    return D.zelle(daten, netz_, c_, regel_)


dreieck_netze = ("voll1", "voll3", "voll10", "dicht3", "dicht10")
zehn = [(n_, c_) for n_ in dreieck_netze for c_ in (2, 4)]
misch_abstand = max(cell(n_, c_, G.MISCHUNG)["eps_median"] - cell(n_, c_, G.R)["eps_median"] for n_, c_ in zehn)
nb_gleich = sum(E.gleichauf(cell(n_, c_, G.NACHBARN), cell(n_, c_, G.R)) for n_, c_ in zehn)
st.markdown("**Ehrlicher Negativbefund: oft braucht man R nicht.**")
st.warning(
    f"Im anschaulichsten Fall, **genau einer Tür**, braucht man R nicht: bei der Brückensuche mit gleichverteiltem Rest zerfielen bei c = 2 (zwei K60) "
    f"{cell('voll1', 2, G.BRUECKEN)['zerfallen']} von 200 gezogenen Netzen, nach R {cell('voll1', 2, G.R)['zerfallen']}, rein gleichverteilt "
    f"{cell('voll1', 2, G.GLEICH)['zerfallen']} (ε-Median Brückensuche {z(cell('voll1', 2, G.BRUECKEN)['eps_median'])} gegen R "
    f"{z(cell('voll1', 2, G.R)['eps_median'])}). Auf den **dichten Netzen mit vielen Dreiecken** (zwei K60 mit 1, 3, 10 und dichte "
    f"Zufallshälften mit 3, 10 Querverbindungen, c = 2 und 4, zehn Zellen) lag die **Mischung** in keiner Zelle mehr als {z(misch_abstand)} über "
    f"R im ε-Median, und {sum(cell(n_, c_, G.MISCHUNG)['zerfallen'] for n_, c_ in zehn)} ihrer gezogenen Netze waren zerfallen; **Nachbarn** allein war "
    f"in {nb_gleich} von 10 Zellen gleichauf – nicht bei zwei K60 mit 10 und "
    f"c = 2 (ε {z(cell('voll10', 2, G.NACHBARN)['eps_median'])} gegen {z(cell('voll10', 2, G.R)['eps_median'])}, behalten "
    f"{E.prozent(cell('voll10', 2, G.NACHBARN)['behalten'])} gegen {E.prozent(cell('voll10', 2, G.R)['behalten'])}). Und auf den dünnen **Gitterhallen** "
    f"werden bei c = 2 {E.prozent(cell('hallen', 2, G.R)['behalten'])} der Kanten behalten: da gibt es nichts auszudünnen."
)
st.markdown(
    f"**„R wird gebraucht“ ist eine Aussage mit Netz und c.** Auf zwei dreiecksfreien Hälften je K30,30 mit 3 Querverbindungen ist die Nachbarnregel "
    f"nach Bauart gleichverteiltes Ziehen; bei c = 2 zerfiel es in {cell('dreiecksfrei3', 2, G.GLEICH)['zerfallen']} von 200 Ziehungen, nach R in "
    f"{cell('dreiecksfrei3', 2, G.R)['zerfallen']}, und keine der gezeigten Regeln war gleichauf (bei den Wäldern mit α = 1,5 zerfielen "
    f"{cell('dreiecksfrei3', 2, G.WALD15)['zerfallen']}, aber mit ε-Median {z(cell('dreiecksfrei3', 2, G.WALD15)['eps_median'])}). "
    f"**Mit c = 4 war gleichverteilt dort gleichauf** "
    f"({cell('dreiecksfrei3', 4, G.GLEICH)['zerfallen']} von 200, ε {z(cell('dreiecksfrei3', 4, G.GLEICH)['eps_median'])} gegen "
    f"{z(cell('dreiecksfrei3', 4, G.R)['eps_median'])}), ebenso bei c = 2 mit 6 Querverbindungen "
    f"({cell('dreiecksfrei6', 2, G.GLEICH)['zerfallen']} von 200) und auf den zufälligen dreiecksfreien Hälften "
    f"({cell('dreiecksfrei_zufall', 2, G.GLEICH)['zerfallen']} von 400, ε {z(cell('dreiecksfrei_zufall', 2, G.GLEICH)['eps_median'])} gegen "
    f"{z(cell('dreiecksfrei_zufall', 2, G.R)['eps_median'])}; diese letzte Zelle liegt nahe an der Grenze von „gleichauf“ und kann mit anderen Netzen und "
    "Ziehungen die Seite wechseln). Bei c = 1 ist der Abstand auf den zufälligen groß (R "
    f"{cell('dreiecksfrei_zufall', 1, G.R)['zerfallen']}, gleichverteilt {cell('dreiecksfrei_zufall', 1, G.GLEICH)['zerfallen']} von 400 zerfallen). "
    "Dass ohne Gleichungssystem auf dreiecksfreien Netzen nichts mit R gleichzieht, behauptet die Seite nicht: gemessen sind nur die gezeigten Regeln."
)

with st.expander(f"Alle {len(S.NETZ_SCHLUESSEL)} Netze bei c = {E.c_text(c2)} (zerfallen/Ziehungen; ε-Median)"):
    tabelle(["Netz"] + [C.REGEL_TEXT[r] for r in G.REGELN],
            [[C.NETZ_KURZ[k]] + [zelle_kurz(cell(k, c2, r)) for r in G.REGELN] for k in S.NETZ_SCHLUESSEL])
    st.markdown("Wo ein Netz keine Dreiecke hat, sind die Spalten gleichverteilt, Nachbarn und Mischung gleich; wo es keine Brücke hat, auch die "
                "Brückensuche. Im vollständigen Netz sind außer den Wäldern alle Regeln dieselbe Verteilung.")

with st.expander("Wie zuverlässig ist R selbst? Und der Zusammenhang mit 10 000 Ziehungen"):
    r_c1 = [(cell(k, 1, G.R), k) for k in S.NETZ_SCHLUESSEL]
    r_c05 = [cell(k, 0.5, G.R) for k in S.NETZ_SCHLUESSEL]
    schlimm, schlimm_netz = max(r_c1, key=lambda t: t[0]["zerfallen"] / t[0]["ziehungen"])
    st.markdown(
        f"Bei **c = 0,5** war auch das Ziehen nach R auf allen 13 gemessenen Netzen oder Familien meist zerfallen "
        f"({E.prozent(min(x['zerfallen'] / x['ziehungen'] for x in r_c05))} bis {E.prozent(max(x['zerfallen'] / x['ziehungen'] for x in r_c05))} der "
        f"Ziehungen), bei **c = 1** höchstens in {schlimm['zerfallen']} von {schlimm['ziehungen']} ({C.NETZ_KURZ[schlimm_netz]}). Bei c = 2 und 4 zerfiel "
        "nach R keine der vorgerechneten Ziehungen. Das ist eine Messung, keine Garantie."
    )
    zeilen_z = []
    for k in S.ENGPASS:
        spalten = [C.NETZ_KURZ[k]]
        for r in (G.R, G.GLEICH, G.BRUECKEN, G.NACHBARN):
            spalten.append(f"{E.ganz(zv[k][r]['zerfallen'])}/{E.ganz(zv[k][r]['ziehungen'])}" if r in zv[k] else "–")
        zeilen_z.append(spalten)
    tabelle(["Netz (c = 2, nur Zusammenhang)", "nach R", "gleichverteilt", "Brückensuche", "Nachbarn"], zeilen_z)

with st.expander("Wie die Wälderregel eingestellt wurde"):
    ab = daten["abstimmen"]
    tabelle(["α", "zerfallen (Mittel dreier Netze)", "ε-Median (Mittel dreier Netze)"],
            [[z(a, 2), E.prozent(ab["werte"][str(a)]["zerfall_anteil"]), z(ab["werte"][str(a)]["eps_median_mittel"])] for a in ab["alphas"]])
    st.markdown(f"Abgestimmt auf eigenen Netzen mit eigenen Zufalls-Seeds (zwei K50 mit 2 und 5 Querverbindungen, dichte Hälften je 80 Knoten mit 2; "
                f"c = 2, je 100 Ziehungen), nach zwei Zielen getrennt: nach dem Zusammenhang α = {z(ab['gewaehlt_zusammenhang'], 1)}, nach ε "
                f"α = {z(ab['gewaehlt_eps'], 1)}. Beide werden gezeigt. Beim Zusammenhang lagen α = 1,5 und 2, der obere Rand des Rasters 0,25 bis 2, "
                "gleichauf (0,0 % zerfallen); gewählt ist 1,5 wegen des kleineren ε-Medians. Das ist **diese** einfache Wälderregel, keine Aussage über Verfahren dieser Art. "
                "Die Nachbarnregel und die Mischung (halb und halb) haben keine Stellgröße; sie sind in Kenntnis der Netzbauart entworfen, gemessen "
                "hier mit neuen Zufalls-Seeds.")

st.markdown("---")

# --- Experiment 3 ------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Wozu die neuen Gewichte?")
st.markdown("Gezogen wird nach R; **dieselbe gezogene Kantenmenge** wird auf vier Arten gewichtet. Die **beste gemeinsame Skala** wird aus den Eigenwerten "
            "gegen das **Ausgangsnetz** bestimmt: ein **Wissensvorteil**, den niemand hat, der ausdünnt, um zu sparen. 1/π und die zwei Fassungen mit "
            "Gewicht 1 haben **keine Zusage**; die bezifferte Zusage gilt nur für die Zuggewichte.")
tabelle(["Gewichtung", f"ε im Median ({e3.ziehungen} Ziehungen)"], [[C.GEWICHT_TEXT[k], z(med3[k], 3)] for k in X.GEWICHTUNGEN])
st.plotly_chart(V.gewicht_balken(med3), width="stretch", key="gewicht_balken")
st.caption(f"{gross(C.NETZ_TEXT[netz3])}: {v3.g.n} Knoten, {E.ganz(len(v3.g.kanten))} Kanten, c = {E.c_text(c3)}, q = {E.ganz(e3.q)}, im Mittel "
           f"{E.prozent(e3.behalten)} behalten, {e3.zerfallen} von {e3.ziehungen} Ziehungen zerfallen. Ob H zusammenhängt, hängt nur an der "
           "Kantenmenge, nicht an den Gewichten.")
art, text = E.verdict_gewichte(med3, e3.zerfallen, e3.ziehungen, c3)
getattr(st, art)(text)

gew = daten["gewichte"]
alle_gew = [(k, str(cc), gew[k][str(cc)]["eps_median"]) for k in S.GEWICHT_NETZE for cc in (1, 2, 4)]
pi_besser = sum(m[X.PI] < m[X.ZUG] for _, _, m in alle_gew)
zug_beste = sum(m[X.ZUG] <= min(m.values()) for _, _, m in alle_gew)
k60 = gew["voll1"]["2"]["eps_median"]
st.markdown(
    f"**Über die vorgerechneten 15 Zellen** (fünf Netze, c = 1, 2, 4, je 100 Ziehungen): 1/π lag in {pi_besser} von 15 unter den Zuggewichten, die "
    f"Zuggewichte waren in {zug_beste} von 15 die beste der vier. 1/π ist aber **nicht** die Gewichtung, für die die Zusage gilt. Mit der Skala nach "
    f"Kantenzahl wird die Tür falsch gewichtet (zwei K60 mit einer Tür, c = 2: ε {z(k60[X.KANTENZAHL])} gegen {z(k60[X.ZUG])} mit Zuggewichten): "
    "Sie bekommt dasselbe Gewicht wie alle behaltenen Kanten, nötig wäre 1. Ohne Umgewichten ist das Ergebnis also **nicht pauschal** schlecht; am "
    "Engpass ist es mit der Skala, die man tatsächlich kennt, aber viel schlechter."
)
with st.expander("Vorgerechnet: vier Gewichtungen (ε im Median)"):
    zeilen_g = []
    for k in S.GEWICHT_NETZE:
        for cc in (1, 2, 4):
            w = gew[k][str(cc)]
            zeilen_g.append([C.NETZ_KURZ[k], str(cc), f"{w['zerfallen']}/{w['ziehungen']}"] + [z(w["eps_median"][g_]) for g_ in X.GEWICHTUNGEN])
    tabelle(["Netz", "c", "zerfallen"] + [C.GEWICHT_KURZ[g_] for g_ in X.GEWICHTUNGEN], zeilen_g)

st.markdown("---")

# --- Experiment 4 ------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Streichen statt ziehen")
st.markdown("Hier werden Kanten **ohne neue Gewichte** gestrichen. Das ist **nicht** das Verfahren von Spielman und Srivastava. Gezählt wird nur, welcher "
            "Anteil der Knoten in der größten zusammenhängenden Komponente bleibt. Wer nach jeder Streichung R neu rechnet und das kleinste streicht, "
            "trifft nie eine Brücke, solange es Kreise gibt: R einer Kante ist der Anteil der Spannbäume, die sie enthalten, also genau für Brücken 1 und "
            "sonst kleiner.")
werte = ST.werte_bei(folgen, anteil)
anzahl = ST.anzahl_bei(folgen["m"], anteil)
spalten = st.columns(4)
for spalte, name in zip(spalten, ST.FOLGEN):
    spalte.metric(C.FOLGE_KURZ[name], E.prozent(werte[name][0]), help=C.FOLGE_TEXT[name])
st.caption(f"Anteil der Knoten in der größten Komponente: {g4.n} Knoten, {len(g4.kanten)} Kanten, {anzahl} gestrichen ({anteil} %).")
st.plotly_chart(V.streichen_kurven(folgen, anteil), width="stretch", key="streich_kurven")
links, rechts = st.columns(2)
with links:
    st.markdown("**Einmal gerechnet** (kleinstes R zuerst)")
    st.plotly_chart(K.strassenbild(g4, ST.reihenfolge_einmal(folgen["r"])[:anzahl]), width="stretch", key="karte_einmal")
with rechts:
    st.markdown("**Nach jeder Streichung neu gerechnet**")
    st.plotly_chart(K.strassenbild(g4, folgen["neu_folge"][:anzahl]), width="stretch", key="karte_neu")
st.caption("Gestrichene Kanten rot gepunktet, Knoten außerhalb der größten Komponente rot.")
tab4 = daten["streichen"]["tabelle"]
netze4 = daten["streichen"]["netze"]
art, text = E.verdict_streichen(anteil, tab4[str(anteil)][ST.KLEIN_EINMAL]["netze_zusammen"], netze4, tab4[str(anteil)][ST.KLEIN_NEU]["netze_zusammen"])
getattr(st, art)(text)
st.markdown(f"**Vorgerechnet über {netze4} straßenähnliche Netze** (ausgedünnte Delaunay-Triangulierung, 150 Knoten, 210 Kanten): Anteil der Knoten in der "
            "größten Komponente, in Klammern die Zahl der Netze, die noch zusammenhängen (bei „zufällig“: Anteil zusammenhängender Fälle über 50 Folgen "
            "je Netz).")
zeilen_s = []
for f in (5, 10, 15, 20, 25):
    zeile = [f"{f} %"]
    for name in ST.FOLGEN:
        w = tab4[str(f)][name]
        zeile.append(f"{E.prozent(w['anteil'])} ({E.prozent(w['zusammen'])})" if name == ST.ZUFAELLIG
                     else f"{E.prozent(w['anteil'])} ({w['netze_zusammen']}/{netze4})")
    zeilen_s.append(zeile)
tabelle(["gestrichen"] + [C.FOLGE_TEXT[n_] for n_ in ST.FOLGEN], zeilen_s)
ueber_zufall = sum(tab4[str(f)][ST.KLEIN_EINMAL]["anteil"] > tab4[str(f)][ST.ZUFAELLIG]["anteil"] for f in range(5, 26))
st.markdown(
    f"Bei der einmal gerechneten Folge waren bei 7 % noch {tab4['7'][ST.KLEIN_EINMAL]['netze_zusammen']} von {netze4} Netzen zusammen, bei 10 % noch "
    f"{tab4['10'][ST.KLEIN_EINMAL]['netze_zusammen']} und ab 17 % keines. Warum "
    "das passieren kann, zeigt das Handnetz: Die zwei ersten Kandidaten (alle Dreieckskanten haben R = 2/3, bei Gleichstand der kleinere Index) liegen "
    "im selben Dreieck und hängen Knoten 0 ab. Nach dem Anteil in der größten Komponente liegt die einmal gerechnete Folge auf diesen Netzen aber bei "
    f"{ueber_zufall} von 21 Anteilen (5 bis 25 %) **über** zufälligem Streichen. Ein Preprint (J. Shen, *When Edge Importance Disagrees*, arXiv "
    "2609.29540; **nur die Zusammenfassung gelesen**) vergleicht auf 27 Stadtstraßennetzen zufälliges Streichen mit Streichen nach kleiner "
    "Kanten-Zwischenzentralität und nach kleinem Widerstand. Laut Zusammenfassung erhält das Widerstands-Streichen die Konnektivität nur unter 10 % gut und "
    "fällt darüber in immer mehr Städten hinter zufälliges Streichen zurück; die Zwischenzentralität ist dort auf allen drei Maßen bei jedem Anteil die beste "
    "der drei. „Konnektivität“ ist dort anders gemessen als hier: Das reine Topologiemaß der Zusammenfassung ist der Erhalt des zweitkleinsten Eigenwerts des "
    "normierten Laplace in der größten Komponente, nicht der Anteil der Knoten in dieser Komponente. Mit der Tabelle oben lässt sich die Aussage deshalb nicht "
    "vergleichen. Die Zwischenzentralität ist hier nicht gemessen; ob dort neu gerechnet wurde, sagt die Zusammenfassung nicht."
)

st.markdown("---")

# --- Zusage ------------------------------------------------------------------------------------------------------------------------------

with st.expander("🧮 Die Zusage: wie viele Züge verlangt eine Garantie?"):
    st.markdown(
        "**Satz 1 von Spielman und Srivastava** verlangt q = 9·C²·n·log n / ε² Züge (Erfolg mindestens ½, 1/√n < ε ≤ 1, n groß genug). Die Konstante "
        "**C ist nicht beziffert**, so lässt sich der Satz nicht auswerten. Die erste Rechnung setzt **C = 1** und den natürlichen Logarithmus – eine "
        "Annahme. Die zweite wendet die **Matrix-Chernoff-Ungleichung** (Tropp, Theorem 1.1) auf dasselbe Ziehen an. Das ist eine **eigene Anwendung** "
        "einer Standardungleichung und kein Satz aus dem Aufsatz von Spielman und Srivastava. Tropps Satz ist mit der Quelle abgeglichen; die Anwendung hat ein "
        "unabhängiger KI-Prüfer neu hergeleitet und in einer Gegenbeispielsuche auf kleinen Netzen keine Verletzung gefunden. **Eine Begutachtung durch "
        "Fachleute ist das nicht.**"
    )
    sp1, sp2 = st.columns(2)
    zn = sp1.selectbox("Knoten n (vollständiges Netz)", (20, 100, 120, 150, 200, 500, 1000), index=4, key="zusage_n")
    zeps = sp2.slider("Gewünschtes ε", 0.2, 1.0, 0.5, 0.05, key="zusage_eps")
    zm = zn * (zn - 1) // 2
    q_c1, q_ch = Z.q_satz_c1(zn, zeps), Z.q_min(zn, zeps)
    tabelle(["Rechnung (vollständiges Netz)", "Züge q", "q im Vergleich zu m", "erwartet behalten"],
            [["Satz 1 mit der Annahme C = 1", E.ganz(q_c1), z(q_c1 / zm), E.prozent(Z.behalten_gleich(zm, q_c1))],
             ["Matrix-Chernoff (eigene Anwendung)", E.ganz(q_ch), z(q_ch / zm), E.prozent(Z.behalten_gleich(zm, q_ch))]])
    st.caption(f"m = {E.ganz(zm)} Kanten. Im vollständigen Netz sind alle Kanten beim Ziehen nach R gleich wahrscheinlich."
               + (f" Für n = {zn} liegt ε = {z(zeps)} nicht über 1/√n: Satz 1 gilt dort nicht." if zeps <= zn ** -0.5 else ""))
    zeilen_q = []
    for cc in (1, 2, 4):
        qq = A.zuege(zn, cc)
        e_zu = Z.eps_min(zn, qq)
        zeilen_q.append([str(cc), E.ganz(qq), "kein ε unter 1" if e_zu is None else f"ε ≤ {E.zahl_auf(e_zu, 3)}",
                         E.prozent_auf(Z.zerfall_schranke(zn, qq), 2)])
    tabelle(["c (gemessene Zugzahlen)", "q", "zugesagt (mit Wahrscheinlichkeit ≥ ½)", "P(zerfallen) höchstens"], zeilen_q)
    st.caption("Zugesagte ε und die Schranke für P(zerfallen) sind aufgerundet.")
    faktoren = []
    for k_, cc in (("voll3", 2), ("voll3", 4), ("vollstaendig", 2), ("vollstaendig", 4)):
        em = D.zelle(daten, k_, cc, G.R)["eps_median"]
        faktoren.append(Z.q_min(D.info(daten, k_)["n"][0], em) / D.q(daten, k_, cc))
    gp = daten["zusage"]["gegenprobe"]
    st.markdown(
        "**Was das heißt.** Ob die bezifferte Garantie Kanten spart, hängt am Netz. Mit der Zugzahl, die sie für ε = 0,5 verlangt, bleiben beim Ziehen "
        f"nach R im vollständigen Netz mit 200 Knoten erwartet {E.prozent(Z.behalten_gleich(19900, Z.q_min(200, 0.5)))} der Kanten, mit 150 Knoten "
        f"{E.prozent(Z.behalten_gleich(11175, Z.q_min(150, 0.5)))}. Auf den übrigen 12 Netzen und Familien der Seite (vorgerechnete Netze) sind es "
        "erwartet mehr: rund 82 % auf den drei Netzen aus zwei K60, 91,4 bis 99,6 % auf den dreiecksfreien und den übrigen Netzen mit Zufall und "
        "gerundet 100 % auf den Gitterhallen. Sie verlangt außerdem ein Mehrfaches der gemessenen Züge: Für das **gemessene** ε "
        f"(Median) verlangt sie das {z(min(faktoren), 1)}- bis {z(max(faktoren), 1)}-Fache der Züge (zwei K60 mit 3 Querverbindungen und das "
        "vollständige Netz mit 150 Knoten, c = 2 und 4). Für den **Zusammenhang allein** reicht eine schwächere Schranke: bei c = 2 ist P(zerfallen) "
        f"höchstens {E.prozent_auf(Z.zerfall_schranke(120, A.zuege(120, 2)), 2)} (n = 120) bzw. "
        f"{E.prozent_auf(Z.zerfall_schranke(200, A.zuege(200, 2)), 2)} "
        "(n = 200); bei c = 1 sagt sie praktisch nichts. Das ist eine Schranke, keine Messung. Gegenprobe am Netz: "
        + "; ".join(f"{w['netz']}: in {w['darunter']} von {w['ziehungen']} Ziehungen unter der Zusage (größtes ε {z(w['eps_max'])})" for w in gp)
        + ". R wird hier exakt gerechnet; ein schnelles Näherungsverfahren für R kommt nicht vor, eine Rechenzeitersparnis wird nicht behauptet."
    )

# --- Grenzen ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
tabelle(["Annahme", "Was passiert, wenn sie nicht gilt", "Stand"], [
    ["Ausgangsnetz **ungewichtet**", "Mit Gewichten ändern sich R und die einfachen Regeln", "nicht gemessen"],
    ["höchstens **200 Knoten**", "Wie oft das Netz bei festem c zerfällt, wenn n wächst", "nicht gemessen"],
    ["Ziel ist die **quadratische Form**", "Sie begrenzt Schnitte, **nicht** Weglängen; Wege oder Flüsse auf H wurden nicht gerechnet", "nicht gemessen"],
    ["**R exakt** gelöst", "Mit Näherungslösern oder gezogenen Spannbäumen wird R ungenau", "nicht gemessen"],
    ["nur die **gezeigten Regeln ohne Gleichungssystem**", "Andere Zählregeln (Umwege), Zertifikats-Wälder oder Kantenstärken könnten besser sein",
     "nicht gemessen, dazu keine Literatur gelesen"],
    ["Streichen: Maß **Zusammenhang**", "ε oder die algebraische Konnektivität nach dem Streichen", "nicht gemessen"],
    ["**Modellnetze**", "Echte Straßen-, Strom- oder Datennetze können sich anders verhalten; ein Einsatz ist nicht belegt", "nicht gemessen"],
])
st.markdown(
    "**Namensfalle.** „Ausdünnen“ heißt in anderen Demos des Portfolios das Verwerfen von Ankünften oder Messwerten. Hier ist das **spektrale Ausdünnen** "
    "gemeint (spectral sparsification): weniger Kanten, ähnliche quadratische Form."
)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(
        """
**Annahmen.** Ungerichtete, ungewichtete, einfache und zusammenhängende Ausgangsnetze; bei Netzen mit Zufall zählt die größte zusammenhängende Komponente,
nie wird neu gezogen, bis ein Netz zusammenhängt. Alle Regeln bekommen dieselbe Zugzahl q und (in den vorgerechneten Vergleichen) dieselben Zufallszahlen.
Die Brückensuche bekommt ihre Brücken zusätzlich zu den q Zügen (kleiner Vorteil).

**Grenzen.** Feste Netze mit je 200, Netze mit Zufall mit je 40 Netzen zu 10 Ziehungen; Experiment 1 und 3 rechnen 100 Ziehungen mit dem gewählten
Zufalls-Seed, die Zahlen dort können von den vorgerechneten abweichen. „Zerfallen in 0 Ziehungen“ ist keine Garantie. Experiment 4 benutzt nur
straßenähnliche Netze mit 150 Knoten.

**Bekannte Probleme und Unsicherheiten.** Die Nachbarnregel und die Mischung wurden in Kenntnis der Netzbauart entworfen. Die Grenze „gleichauf“ (0,05 und
5 von 100) ist gesetzt; Werte nahe der Grenze können mit anderen Ziehungen die Seite wechseln. Bei gleichem Zufalls-Seed hängt die letzte Stelle der
Ziehwahrscheinlichkeiten nach R an der linearen Algebra. Die Anwendung der Matrix-Chernoff-Ungleichung ist eigen; geprüft hat sie ein unabhängiger
KI-Prüfer, keine Fachleute. Die Literaturangaben nennen, welche Teile gelesen sind.
        """
    )

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein zusammenhängendes, ungerichtetes, ungewichtetes Netz G mit $n$ Knoten und $m$ Kanten und eine Zugzahl $q$. Gesucht ist ein
gewichtetes Netz H mit weniger Kanten, dessen quadratische Form nah an der von G liegt.

| Symbol | Bedeutung |
|---|---|
| $d_u$ | Grad von $u$ |
| $L$, $L_H$ | Laplace-Matrix von G bzw. von H |
| $L^{+}$ | Pseudoinverse von $L$ |
| $b_e$ | Vektor $e_u - e_v$ der Kante $e = uv$ |
| $R_e$ | effektiver Widerstand der Kante $e$ |
| $p_e$ | Wahrscheinlichkeit je Zug |
| $k_e$ | Zahl der Züge, die $e$ treffen |
| $w_e$ | neues Gewicht |
| $\varepsilon$ | größte relative Abweichung |

**Effektiver Widerstand** einer Kante ($J$ = Matrix aus Einsen):

$$
L^{+} = \left(L + \tfrac1n J\right)^{-1} - \tfrac1n J
$$

$$
R_e = b_e^\top L^{+} b_e
$$

Für ungewichtete zusammenhängende Netze ist die Summe aller $R_e$ gleich $n-1$.

**Ziehen nach R und Zuggewichte:**

$$
p_e = \frac{R_e}{n-1}
$$

$$
w_e = \frac{k_e}{q\,p_e}
$$

Der Erwartungswert von $w_e$ ist 1, also ist der Erwartungswert von $L_H$ gleich $L$.

**Abweichung** über alle $x$ senkrecht zum Einsvektor:

$$
\lambda_{\min} = \min_{x \perp \mathbf 1} \frac{x^\top L_H x}{x^\top L x}
$$

$$
\lambda_{\max} = \max_{x \perp \mathbf 1} \frac{x^\top L_H x}{x^\top L x}
$$

$$
\varepsilon = \max(1 - \lambda_{\min},\ \lambda_{\max} - 1)
$$

Zerfällt H, ist das kleinste Verhältnis 0, also $\varepsilon \ge 1$. Gerechnet wird mit $B$, deren Spalten die Eigenvektoren von $L$ zu positiven
Eigenwerten durch die Wurzel des Eigenwerts sind: die gesuchten Werte sind der kleinste und der größte Eigenwert von $B^\top L_H B$.

**Weitere Gewichtungen** derselben Kantenmenge: $1/\pi_e$ mit

$$
\pi_e = 1 - (1-p_e)^q
$$

oder alle Gewichte 1, mit der Skala $m$ durch die Zahl behaltener Kanten oder mit der besten gemeinsamen Skala, dann ist

$$
\varepsilon^{*} = \frac{\lambda_{\max} - \lambda_{\min}}{\lambda_{\max} + \lambda_{\min}}
$$

**Matrix-Chernoff** (eigene Anwendung; von einem unabhängigen KI-Prüfer nachgerechnet, nicht von Fachleuten begutachtet). Jeder Zug ist ein unabhängiger Summand mit größtem Eigenwert $(n-1)/q$;
die Erwartung der Summe ist die Einheitsmatrix der Dimension $n-1$. Daraus für $0 < \varepsilon < 1$:

$$
P_{\text{unten}} \le (n-1) \left(\frac{e^{-\varepsilon}}{(1-\varepsilon)^{1-\varepsilon}}\right)^{\frac{q}{n-1}}
$$

$$
P_{\text{oben}} \le (n-1) \left(\frac{e^{\varepsilon}}{(1+\varepsilon)^{1+\varepsilon}}\right)^{\frac{q}{n-1}}
$$

Zugesagt wird $\varepsilon$, wenn die Summe beider Schranken höchstens ½ ist. Nur für den Zusammenhang (unterer Rand gegen $\varepsilon = 1$):

$$
P(\text{zerfallen}) \le (n-1)\, e^{-\frac{q}{n-1}}
$$

**Literatur.** D. Spielman, N. Srivastava: *Graph Sparsification by Effective Resistances*, arXiv 0803.0929 (gelesen: Abschnitt 1, Satz 1 und der Beginn des
Beweises): Ziehen mit Zurücklegen proportional zu Gewicht mal R, Zuggewichte, Satz 1. J. Tropp, arXiv 1004.4389, Theorem 1.1 (Matrix-Chernoff; nur ein Teil
des Textes gelesen). J. Shen: *When Edge Importance Disagrees*, Preprint, arXiv 2609.29540 (nur die Zusammenfassung gelesen).
        """
    )

st.markdown(
    "Verwandte Demos: [Zufällige Spannbäume](https://sebastianhanisch-random-spanning-tree-demo.streamlit.app/) (R als Anteil der Spannbäume, Foster, "
    "Zuverlässigkeit), [Spektrale Schnitte](https://sebastianhanisch-spektrale-schnitte-demo.streamlit.app/) (die quadratische Form), "
    "[Brücken](https://sebastianhanisch-bridges-demo.streamlit.app/) (Brückensuche), "
    "[Gomory-Hu-Baum](https://sebastianhanisch-gomory-hu-demo.streamlit.app/) und [Satz von Menger](https://sebastianhanisch-menger-demo.streamlit.app/) "
    "(kleine Schnitte), [Zusammenhang verstärken](https://sebastianhanisch-zusammenhang-verstaerken-demo.streamlit.app/) (das billigste brückenfreie "
    "Teilnetz)."
)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Irrfahrten auf Netzen: Trefferzeit bis Schnitt](https://sebastianhanisch.net/konzepte-irrfahrten.html)."
)
