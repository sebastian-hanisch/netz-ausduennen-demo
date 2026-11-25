"""Kennzahlen als Text und die Verdikte als reine Funktionen (ohne Streamlit). Jedes Verdikt gibt (Art, Text) zurück; die App ruft `getattr(st, Art)(Text)`.

**Gleichauf mit R** (Regel für Verdikt und Befunde): ε-Median höchstens 0,05 über dem von R **und** höchstens 5 von 100 Ziehungen mehr zerfallen.
"""

from decimal import ROUND_CEILING, Decimal

import adw_constants as C
import adw_experimente as X
import adw_regeln as G

EPS_SPIELRAUM = 0.05
ZERFALL_SPIELRAUM = 5            # Prozentpunkte
KAUM_AUSGEDUENNT = 0.9


def zahl(x: float, stellen: int = 2) -> str:
    """Zahl mit deutschem Komma und schmalem Tausenderpunkt-Ersatz (Leerzeichen)."""
    text = f"{x:,.{stellen}f}".replace(",", " ").replace(".", ",")
    return text


def ganz(x: int) -> str:
    return zahl(x, 0)


def prozent(anteil: float, stellen: int = 1) -> str:
    return zahl(100 * anteil, stellen) + " %"


def zahl_auf(x: float, stellen: int) -> str:
    """Wie `zahl`, aber immer **auf**gerundet. Für zugesagte Schranken: kaufmännisch gerundet stünde dort oft ein kleinerer, nicht zugesagter Wert."""
    return zahl(float(Decimal(x).quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_CEILING)), stellen)


def prozent_auf(anteil: float, stellen: int) -> str:
    """Wie `prozent`, aber immer **auf**gerundet (obere Schranken für eine Wahrscheinlichkeit)."""
    return zahl(float((Decimal(anteil) * 100).quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_CEILING)), stellen) + " %"


def c_text(c) -> str:
    return f"{float(c):g}".replace(".", ",")


def wahrsch(p: float | None) -> str:
    """Wahrscheinlichkeit lesbar: sehr kleine Werte als Zehnerpotenz."""
    if p is None:
        return "–"
    if p == 0:
        return "0 (fest)"
    if p >= 0.001:
        return prozent(p, 1 if p >= 0.01 else 2)
    mantisse, exponent = f"{p:.1e}".split("e")
    hoch = str(int(exponent)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{mantisse.replace('.', ',')}·10{hoch}"


def gleichauf(z: dict, z_r: dict) -> bool:
    """Ist eine Zelle gleichauf mit der R-Zelle desselben Netzes und c? Anteile zerfallener Ziehungen werden ganzzahlig verglichen."""
    mehr_zerfallen = 100 * (z["zerfallen"] * z_r["ziehungen"] - z_r["zerfallen"] * z["ziehungen"])
    return z["eps_median"] <= z_r["eps_median"] + EPS_SPIELRAUM + 1e-12 and mehr_zerfallen <= ZERFALL_SPIELRAUM * z["ziehungen"] * z_r["ziehungen"]


def r_unzuverlaessig(z_r: dict) -> bool:
    return 100 * z_r["zerfallen"] > ZERFALL_SPIELRAUM * z_r["ziehungen"]


def bauart_hinweise(info: dict) -> list:
    """Welche Regeln auf diesem Netz nach Bauart dieselbe Verteilung sind."""
    hinweise = []
    if info.get("symmetrisch"):
        hinweise.append("Im vollständigen Netz sehen alle Kanten gleich aus: R, gleichverteilt, Gradterm, Nachbarn, Mischung und Brückensuche sind "
                        "dieselbe Verteilung.")
        return hinweise
    if info["dreiecke_max"] == 0:
        hinweise.append("Das Netz hat keine Dreiecke: Nachbarn und Mischung sind hier nach Bauart gleichverteiltes Ziehen.")
    if max(info["bruecken"]) == 0:
        hinweise.append("Das Netz hat keine Brücke: die Brückensuche ist hier gleichverteiltes Ziehen.")
    return hinweise


def verdict_regeln(zellen: dict, c, info: dict) -> tuple:
    """Welche Regeln sind auf diesem Netz bei diesem c gleichauf mit Ziehen nach R?"""
    z_r = zellen[G.R]
    r_satz = f"Nach R war das Netz in {z_r['zerfallen']} von {z_r['ziehungen']} Ziehungen zerfallen (ε im Median {zahl(z_r['eps_median'])})."
    if r_unzuverlaessig(z_r):
        return "warning", (f"Mit so wenigen Zügen hält auch R das Netz nicht zuverlässig zusammen (c = {c_text(c)}). {r_satz} "
                           "Ein Vergleich „gleichauf mit R“ sagt dann wenig.")
    gleich = [r for r in G.REGELN if r != G.R and gleichauf(zellen[r], z_r)]
    hinweise = " ".join(bauart_hinweise(info))
    if gleich:
        namen = ", ".join(C.REGEL_TEXT[r] for r in gleich)
        art, kern = "info", f"Auf diesem Netz bei c = {c_text(c)} sind gleichauf mit R: {namen}."
    else:
        art, kern = "success", f"Auf diesem Netz bei c = {c_text(c)} ist von den gezeigten Regeln keine gleichauf mit R."
    return art, " ".join(t for t in (kern, r_satz, hinweise) if t)


def verdict_ziehen(q: int, c, zerfallen: int, ziehungen: int, behalten: float, nach_r: bool, zugesagt: float | None) -> tuple:
    """Experiment 1: was bei q Zügen herauskam; nur beim Ziehen nach R, was die bezifferte Ungleichung zusagt."""
    text = (f"Bei q = {ganz(q)} Zügen (c = {c_text(c)}) war das Netz in {zerfallen} von {ziehungen} Ziehungen zerfallen; "
            f"behalten wurden im Mittel {prozent(behalten)} der Kanten.")
    if nach_r:
        if zugesagt is None:
            text += " Die bezifferte Ungleichung sagt für diese Zugzahl kein ε unter 1 zu."
        else:
            text += f" Die bezifferte Ungleichung sagt für diese Zugzahl ε ≤ {zahl_auf(zugesagt, 3)} mit Wahrscheinlichkeit mindestens ½ zu."
    if behalten > KAUM_AUSGEDUENNT:
        text += " Hier wird kaum etwas ausgedünnt."
    if zerfallen == 0:
        art = "success"
    elif 100 * zerfallen > ZERFALL_SPIELRAUM * ziehungen:
        art = "warning"
    else:
        art = "info"
    return art, text


def verdict_welche(netz_text: str, rg: dict) -> tuple:
    """Kernfrage 1: Welche Kanten darf man verlieren? `rg` = adw_experimente.r_gegen_gradterm."""
    if "anzahl_quer" in rg:
        wer = "die eine Querverbindung hat" if rg["anzahl_quer"] == 1 else f"die {rg['anzahl_quer']} Querverbindungen haben"
        text = (f"{netz_text}: {wer} im Median R = {zahl(rg['r_quer'], 3)}, die Kanten innen R = {zahl(rg['r_innen'], 3)}. Der Gradterm ist quer "
                f"{zahl(rg['gt_quer'], 3)}, innen {zahl(rg['gt_innen'], 3)}. Kleines R heißt: es gibt gute Umwege um die Kante; beim Ziehen nach R wird "
                "eine Kante um so seltener getroffen, je kleiner ihr R ist, und fällt dann eher weg.")
        return "info", text
    return "info", (f"{netz_text}: hier gibt es keinen Engpass; R und Gradterm weichen je Kante im Median um {prozent(rg['rel_median'])} voneinander ab "
                    f"(höchstens {prozent(rg['rel_max'])}). Keine Kante fällt aus der Reihe.")


def verdict_gewichte(mediane: dict, zerfallen: int, ziehungen: int, c) -> tuple:
    """Experiment 3: dieselbe gezogene Kantenmenge, vier Gewichtungen."""
    zug, pi = round(mediane[X.ZUG], 2), round(mediane[X.PI], 2)
    vergleich = "besser als" if pi < zug else ("schlechter als" if pi > zug else "gleich gut wie")
    text = (f"Mit der Skala nach Kantenzahl ist ε hier {zahl(mediane[X.KANTENZAHL])} (Median, c = {c_text(c)}), mit den Zuggewichten "
            f"{zahl(mediane[X.ZUG])}; 1/π ist {vergleich} die Zuggewichte ({zahl(mediane[X.PI])}). Die Zusage gilt nur für die Zuggewichte.")
    if zerfallen:
        text = f"In {zerfallen} von {ziehungen} Ziehungen war das Netz zerfallen; dort ist ε mit jeder Gewichtung mindestens 1. " + text
        return "warning", text
    return ("warning" if mediane[X.KANTENZAHL] > mediane[X.ZUG] + EPS_SPIELRAUM else "info"), text


def verdict_streichen(anteil: int, netze_zusammen: int, netze: int, neu_zusammen: int) -> tuple:
    """Experiment 4 (über die vorgerechneten Netze)."""
    if neu_zusammen == netze:
        neu = "neu gerechnet bleibt es zusammen, solange es Kreise gibt"
    else:
        neu = f"neu gerechnet war es in {neu_zusammen} von {netze} Netzen zusammen"
    text = (f"Einmal gerechnet ist das Netz bei {anteil} % gestrichenen Kanten in {netze_zusammen} von {netze} Netzen noch zusammen; {neu}. "
            "Über die Güte der Gewichte sagt das nichts.")
    return ("info" if netze_zusammen == netze else "warning"), text
