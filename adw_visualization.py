"""Diagramme mit Plotly (ohne Streamlit); alle Achsen gesperrt."""

import numpy as np
import plotly.graph_objects as go

import adw_constants as C
import adw_experimente as X
import adw_regeln as G
import adw_streichen as ST


def _gesperrt(fig: go.Figure, hoehe: int, **layout) -> go.Figure:
    fig.update_layout(height=hoehe, margin={"l": 10, "r": 10, "t": 10, "b": 10}, dragmode=False, **layout)
    fig.update_xaxes(fixedrange=True, automargin=True)
    fig.update_yaxes(fixedrange=True, automargin=True)
    return fig


def eps_histogramm(eps: np.ndarray, zerfallen: np.ndarray, hoehe: int = 300) -> go.Figure:
    """Verteilung von ε über die Ziehungen; zerfallene Ziehungen (ε ≥ 1) in eigener Farbe, gestapelt. Linie bei ε = 1."""
    oben = max(1.2, float(np.ceil(eps.max() * 10) / 10))
    breite = 0.025 if oben <= 2 else oben / 80
    bins = {"start": 0.0, "end": oben + breite, "size": breite}
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=eps[~zerfallen], xbins=bins, name="zusammenhängend", marker_color=C.FARBE_ZUSAMMEN))
    fig.add_trace(go.Histogram(x=eps[zerfallen], xbins=bins, name="zerfallen", marker_color=C.FARBE_ZERFALLEN, marker_pattern_shape="/"))
    fig.add_vline(x=1.0, line={"color": "#555555", "dash": "dot", "width": 1})
    fig = _gesperrt(fig, hoehe, barmode="stack", bargap=0.02, legend={"orientation": "h", "y": -0.28, "x": 0})
    fig.update_xaxes(title_text="ε (größte relative Abweichung)", range=[0, oben + breite])
    fig.update_yaxes(title_text="Ziehungen")
    return fig


def regel_balken(zellen: dict, wert: str, titel: str, hoehe: int = 300) -> go.Figure:
    """Ein Balken je Regel: Anteil zerfallener Ziehungen (`wert` = „zerfall“) oder ε-Median (`wert` = „eps“); die Schwelle für „gleichauf“ gestrichelt."""
    namen = [C.REGEL_TEXT[r] for r in G.REGELN]
    if wert == "zerfall":
        werte = [100 * zellen[r]["zerfallen"] / zellen[r]["ziehungen"] for r in G.REGELN]
        grenze = 100 * zellen[G.R]["zerfallen"] / zellen[G.R]["ziehungen"] + 5
        texte = [f"{v:.1f} %".replace(".", ",") for v in werte]
    else:
        werte = [zellen[r]["eps_median"] for r in G.REGELN]
        grenze = zellen[G.R]["eps_median"] + 0.05
        texte = [f"{v:.2f}".replace(".", ",") for v in werte]
    fig = go.Figure(go.Bar(x=werte, y=namen, orientation="h", marker_color=[C.REGEL_FARBE[r] for r in G.REGELN], text=texte, textposition="outside",
                           cliponaxis=False, hoverinfo="skip"))
    fig.add_vline(x=grenze, line={"color": "#c8553d", "dash": "dash", "width": 1})
    fig = _gesperrt(fig, hoehe, showlegend=False)
    fig.update_xaxes(title_text=titel, range=[0, max(max(werte), grenze) * 1.22 + 1e-9])
    fig.update_yaxes(autorange="reversed")
    return fig


def r_gegen_gradterm_bild(r: np.ndarray, gt: np.ndarray, quer: np.ndarray, hoehe: int = 330) -> go.Figure:
    """Je Kante R gegen den Gradterm; Querverbindungen groß hervorgehoben. Von den Kanten innen höchstens STREU_KANTEN_MAX (jede k-te)."""
    innen = np.flatnonzero(~quer)
    schritt = max(1, int(np.ceil(len(innen) / C.STREU_KANTEN_MAX)))
    innen = innen[::schritt]
    oben = float(max(r.max(), gt.max())) * 1.05
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, oben], y=[0, oben], mode="lines", line={"color": "#999999", "dash": "dot", "width": 1}, name="R = Gradterm",
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=gt[innen], y=r[innen], mode="markers", marker={"size": 5, "color": C.FARBE_INNEN}, name="Kanten innen", hoverinfo="skip"))
    if quer.any():
        fig.add_trace(go.Scatter(x=gt[quer], y=r[quer], mode="markers",
                                 marker={"size": 11, "color": C.FARBE_QUER, "symbol": "diamond", "line": {"color": "#333333", "width": 1}},
                                 name="Querverbindungen", hoverinfo="skip"))
    fig = _gesperrt(fig, hoehe, legend={"orientation": "h", "y": -0.28, "x": 0})
    fig.update_xaxes(title_text="Gradterm 1/d_u + 1/d_v", range=[0, oben])
    fig.update_yaxes(title_text="R der Kante", range=[0, oben])
    return fig


def gewicht_balken(mediane: dict, hoehe: int = 240) -> go.Figure:
    namen = [C.GEWICHT_KURZ[k] for k in X.GEWICHTUNGEN]
    werte = [mediane[k] for k in X.GEWICHTUNGEN]
    farben = [C.FARBE_ZUSAMMEN, "#7bb274", "#b08d57", "#c8553d"]
    fig = go.Figure(go.Bar(x=werte, y=namen, orientation="h", marker_color=farben, text=[f"{v:.2f}".replace(".", ",") for v in werte],
                           textposition="outside", cliponaxis=False, hoverinfo="skip"))
    fig = _gesperrt(fig, hoehe, showlegend=False)
    fig.update_xaxes(title_text="ε im Median", range=[0, max(werte) * 1.2 + 0.05])
    fig.update_yaxes(autorange="reversed")
    return fig


def streichen_kurven(folgen: dict, anteil_gewaehlt: int, hoehe: int = 340) -> go.Figure:
    """Anteil der Knoten in der größten Komponente über den gestrichenen Anteil, je Folge (zufällig: Mittel)."""
    m, kmax = folgen["m"], folgen["kmax"]
    x = 100 * np.arange(kmax + 1) / m
    fig = go.Figure()
    for name in ST.FOLGEN:
        v = folgen["verlauf"][name]
        y = v.mean(axis=0) if v.ndim == 2 else v
        fig.add_trace(go.Scatter(x=x, y=100 * y, mode="lines", name=C.FOLGE_TEXT[name],
                                 line={"color": C.FOLGE_FARBE[name], "dash": C.FOLGE_STRICH[name], "width": 2.2}, hoverinfo="skip"))
    fig.add_vline(x=anteil_gewaehlt, line={"color": "#555555", "dash": "dot", "width": 1})
    fig = _gesperrt(fig, hoehe, legend={"orientation": "h", "y": -0.3, "x": 0})
    fig.update_xaxes(title_text="gestrichene Kanten (%)", range=[0, float(x[-1]) + 0.5])
    fig.update_yaxes(title_text="Knoten in der größten Komponente (%)")
    return fig
