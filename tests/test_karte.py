"""Die Bilder: Zahl der gezeichneten Querverbindungen, Legendeneinträge, gesperrte Achsen."""

import numpy as np
import pytest

import adw_karte as K
import adw_netze as N
import adw_streichen as ST


def namen(fig):
    return [t.name for t in fig.data if t.showlegend]


def test_gezogenes_netz_nennt_behaltene_und_fehlende_querverbindungen():
    g = N.zwei_vollhaelften(10, 3)
    quer = N.quermaske(g)
    w = np.ones(len(g.kanten))
    w[np.flatnonzero(quer)[0]] = 0
    fig = K.gezogenes_netz(g, w, quer)
    assert namen(fig) == ["Querverbindungen behalten: 2", "nicht gezogen: 1"]
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
    alle = K.gezogenes_netz(g, np.ones(len(g.kanten)), quer)
    assert namen(alle) == ["Querverbindungen behalten: 3", "nicht gezogen: 0"]
    assert all(len(t.x) > 0 for t in alle.data)


def test_gezogenes_netz_ohne_haelften_hat_keine_legende():
    g = N.vollstaendig(8)
    fig = K.gezogenes_netz(g, np.ones(len(g.kanten)), N.quermaske(g))
    assert not fig.layout.showlegend


def test_breitenklasse_grenzen():
    assert K.breitenklasse(np.array([0.5, 1.0, 2.0, 4.0, 9.0]), 1.0).tolist() == [0, 1, 2, 3, 4]


def test_strassenbild_zeichnet_gestrichene_kanten_und_faerbt_abgehaengte_knoten(hand):
    fig = K.strassenbild(hand, [0, 1])
    punkte = fig.data[-1]
    assert list(punkte.marker.color).count("#c8553d") == 1                # Knoten 0 abgehängt
    assert len(K.strassenbild(hand, []).data) == 2


def test_handnetz_bild_beschriftet_die_tuer():
    fig = K.handnetz_bild(N.handnetz())
    assert any(a.text == "Tür: R = 1" for a in fig.layout.annotations)


@pytest.mark.parametrize("name", ["eps", "kurven"])
def test_diagramme_haben_gesperrte_achsen(name, daten):
    import adw_daten as D
    import adw_visualization as V

    if name == "eps":
        figs = [V.eps_histogramm(np.array([0.4, 1.3]), np.array([False, True])), V.regel_balken(D.regelzellen(daten, "voll3", 2), "zerfall", "x"),
                V.regel_balken(D.regelzellen(daten, "voll3", 2), "eps", "x"), V.gewicht_balken(daten["gewichte"]["voll1"]["2"]["eps_median"]),
                V.r_gegen_gradterm_bild(np.array([0.1, 0.5]), np.array([0.1, 0.1]), np.array([False, True]))]
    else:
        g = N.strassennetz(60, 2.8, 1)
        figs = [V.streichen_kurven(ST.alle_folgen(g, 25, 3, 1), 10)]
    for fig in figs:
        assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
