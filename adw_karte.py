"""Netzbilder mit Plotly (ohne Streamlit): gezogenes Netz (Strichstärke = neues Gewicht), Handnetz, Straßennetz nach dem Streichen. Achsen gesperrt."""

import numpy as np
import plotly.graph_objects as go

import adw_constants as C
import adw_netze as N

BREITEN = (0.35, 0.8, 1.5, 2.6, 4.0)


def _linien(g: N.Netz, indizes, farbe: str, breite: float, strich: str = "solid", name: str | None = None) -> go.Scatter:
    x, y = [], []
    for i in indizes:
        u, v = g.kanten[int(i)]
        x += [g.pos[u][0], g.pos[v][0], None]
        y += [g.pos[u][1], g.pos[v][1], None]
    return go.Scatter(x=x, y=y, mode="lines", line={"color": farbe, "width": breite, "dash": strich}, hoverinfo="skip",
                      name=name or "", showlegend=name is not None)


def _rahmen(fig: go.Figure, hoehe: int, legende: bool) -> go.Figure:
    fig.update_layout(height=hoehe, margin={"l": 4, "r": 4, "t": 56 if legende else 4, "b": 4}, showlegend=legende,
                      legend={"orientation": "h", "yanchor": "bottom", "y": 1.0, "xanchor": "left", "x": 0}, dragmode=False)
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x")
    return fig


def breitenklasse(w: np.ndarray, bezug: float) -> np.ndarray:
    """Klasse 0 … 4 der Strichstärke: nach dem Verhältnis des Gewichts zum mittleren behaltenen Gewicht (Grenzen 0,75 / 1,5 / 3 / 6)."""
    return np.searchsorted(np.array([0.75, 1.5, 3.0, 6.0]), w / bezug, side="right")


def gezogenes_netz(g: N.Netz, w: np.ndarray, quer: np.ndarray, hoehe: int = 380) -> go.Figure:
    """Behaltene Kanten mit Strichstärke nach dem neuen Gewicht; Querverbindungen orange, nicht gezogene Querverbindungen rot gepunktet."""
    fig = go.Figure()
    behalten = w > 0
    bezug = float(np.median(w[behalten & ~quer])) if (behalten & ~quer).any() else 1.0
    klasse = breitenklasse(w, bezug)
    for k, breite in enumerate(BREITEN):
        idx = np.flatnonzero(behalten & ~quer & (klasse == k))
        if len(idx):
            fig.add_trace(_linien(g, idx, "rgba(90,110,130,0.45)", breite))
    if quer.any():
        for k, breite in enumerate(BREITEN):
            idx = np.flatnonzero(behalten & quer & (klasse == k))
            if len(idx):
                fig.add_trace(_linien(g, idx, C.FARBE_QUER, max(breite, 1.5)))
        gezogen_q, fehlt = np.flatnonzero(behalten & quer), np.flatnonzero(~behalten & quer)
        if len(fehlt):
            fig.add_trace(_linien(g, fehlt, C.FARBE_NICHT, 2.0, "dot"))
        for anzahl, farbe, strich, name in ((len(gezogen_q), C.FARBE_QUER, "solid", "Querverbindungen behalten"),
                                            (len(fehlt), C.FARBE_NICHT, "dot", "nicht gezogen")):
            # Legendeneintrag als eigene Spur mit leerem Punkt: eine Spur ganz ohne Punkte zeigt Plotly in der Legende nicht
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line={"color": farbe, "width": 3.0, "dash": strich},
                                     name=f"{name}: {anzahl}", showlegend=True, hoverinfo="skip"))
    x, y = zip(*g.pos)
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", marker={"size": 4 if g.n > 60 else 14, "color": "#33566b"}, hoverinfo="skip", showlegend=False))
    return _rahmen(fig, hoehe, bool(quer.any()))


def handnetz_bild(g: N.Netz, hoehe: int = 220) -> go.Figure:
    """Handnetz mit R und Gradterm an jeder Kante (Beschriftungen als Annotationen)."""
    fig = go.Figure()
    tuer = g.kanten.index((2, 3))
    fig.add_trace(_linien(g, [i for i in range(len(g.kanten)) if i != tuer], "rgba(110,110,110,0.8)", 2.0))
    fig.add_trace(_linien(g, [tuer], C.FARBE_QUER, 4.0))
    x, y = zip(*g.pos)
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", marker={"size": 24, "color": "#33566b"}, hoverinfo="skip", showlegend=False))
    for i, (px, py) in enumerate(g.pos):
        fig.add_annotation(x=px, y=py, text=str(i), showarrow=False, font={"color": "#ffffff", "size": 12})
    for (u, v), text, dx, dy in (((2, 3), "Tür: R = 1", 0.0, 0.28), ((0, 1), "R = ⅔", -0.45, 0.0), ((4, 5), "R = ⅔", 0.45, 0.0)):
        fig.add_annotation(x=(g.pos[u][0] + g.pos[v][0]) / 2 + dx, y=(g.pos[u][1] + g.pos[v][1]) / 2 + dy, text=text, showarrow=False,
                           bgcolor="rgba(255,255,255,0.88)", font={"color": "#222222", "size": 12})
    fig = _rahmen(fig, hoehe, False)
    fig.update_xaxes(range=[-0.9, 4.9])
    fig.update_yaxes(range=[-0.35, 1.75])
    return fig


def strassenbild(g: N.Netz, gestrichen, hoehe: int = 330) -> go.Figure:
    """Straßennetz ohne die gestrichenen Kanten (rot gepunktet); Knoten außerhalb der größten Komponente rot."""
    weg = {int(i) for i in gestrichen}
    rest = [i for i in range(len(g.kanten)) if i not in weg]
    teil = N.netz("Rest", g.n, [g.kanten[i] for i in rest], g.pos)
    nummer = N.komponenten(teil)
    gross = int(np.bincount(nummer).argmax())
    fig = go.Figure()
    fig.add_trace(_linien(g, rest, "rgba(60,90,110,0.85)", 1.3))
    if weg:
        fig.add_trace(_linien(g, sorted(weg), C.FARBE_NICHT, 1.3, "dot"))
    farben = ["#33566b" if nummer[i] == gross else C.FARBE_ZERFALLEN for i in range(g.n)]
    x, y = zip(*g.pos)
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", marker={"size": 5, "color": farben}, hoverinfo="skip", showlegend=False))
    return _rahmen(fig, hoehe, False)
