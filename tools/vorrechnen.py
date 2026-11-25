"""Rechnet daten/vorgerechnet.json neu, blockweise (jeder Block für sich unter 8 Minuten, mit OMP_NUM_THREADS=1 gemessen).

Aufruf: python tools/vorrechnen.py <block> [<block> …]
Blöcke: abstimmen, fest, zufall_a, zufall_b, gewichte, streichen, zusage, zusammenhang

Jeder Block ersetzt nur seinen Teil der Datei. Alle Zufalls-Seeds stehen in adw_scenario.py (MESS_SEED, ABSTIMM_SEED).
"""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

import adw_algorithm as A  # noqa: E402
import adw_experimente as X  # noqa: E402
import adw_netze as N  # noqa: E402
import adw_regeln as G  # noqa: E402
import adw_scenario as S  # noqa: E402
import adw_streichen as ST  # noqa: E402
import adw_zusage as Z  # noqa: E402
from adw_zufall import ZWECK_ABSTIMMEN, ZWECK_ZIEHEN, ZWECK_ZUSAGE, ZWECK_ZUSAMMENHANG, abgeleitet  # noqa: E402

ZIEL = ROOT / "daten" / "vorgerechnet.json"
BLOECKE_FEST = tuple(k for k in S.NETZ_SCHLUESSEL if not S.FAMILIEN[k].zufaellig)
ZUFALL = tuple(k for k in S.NETZ_SCHLUESSEL if S.FAMILIEN[k].zufaellig)
ZUFALL_A, ZUFALL_B = ZUFALL[:3], ZUFALL[3:]
GEWICHT_C = (1, 2, 4)
ABSTIMM_ALPHAS = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0)
ZUSAMMENHANG_FEST, ZUSAMMENHANG_ZUFALL = 10_000, 250   # Ziehungen je festem Netz bzw. je Netz einer zufälligen Familie


def netzstand(schluessel: str) -> tuple:
    netze = [X.vorbereite(S.baue(schluessel, S.MESS_SEED, i), S.wald_seed(S.MESS_SEED, schluessel, i)) for i in range(S.messnetze(schluessel))]
    ms = [len(v.g.kanten) for v in netze]
    ns = [v.g.n for v in netze]
    v0 = netze[0]
    gemeinsam = [G.gemeinsame_nachbarn(v.g) for v in netze]
    paare = [X.r_gegen_gradterm(v) for v in netze]
    info = {"netze": len(netze), "n": [min(ns), max(ns)], "m": [min(ms), max(ms)],
            "bruecken": [int(G.bruecken(v.g).sum()) for v in netze],
            "dreiecke_max": max(N.dreiecke(v.g) for v in netze),
            "kanten_ohne_gemeinsame_nachbarn": float(np.mean([np.mean(x == 0) for x in gemeinsam])),
            "foster_fehler": max(abs(float(v.r.sum()) - (v.g.n - 1)) for v in netze),
            "waelder": [int(G.waldnummern(v.g, v.wald_seed).max()) for v in netze],
            "r_gradterm": {k: float(np.median([p[k] for p in paare])) for k in paare[0]},
            "r_gradterm_netz0": paare[0],
            "keine_quer": {str(c): {r: X.keine_quer(v0.verteilung(r), v0.quer, A.zuege(v0.g.n, c)) for r in G.REGELN} for c in S.C_WERTE}}
    return netze, info


def wuerfel(daten: dict, schluessel_liste) -> None:
    teil = daten.setdefault("wuerfel", {})
    for schluessel in schluessel_liste:
        t0 = time.time()
        netze, info = netzstand(schluessel)
        zellen = {}
        for c in S.C_WERTE:
            seeds = [S.zieh_seed(S.MESS_SEED, schluessel, i, c) for i in range(len(netze))]
            je_netz = [X.zufallszahlen(s, S.messziehungen(schluessel), A.zuege(v.g.n, c)) for s, v in zip(seeds, netze)]
            for regel in G.REGELN:
                alle, netze_mit = [], 0
                for v, u in zip(netze, je_netz):
                    erg = X.zieh_ziehungen(v, regel, u)[0]
                    netze_mit += any(z.zerfallen for z in erg)
                    alle += erg
                k = A.sammle(alle).kennzahlen()
                k["netze_mit_zerfall"] = int(netze_mit)
                zellen[f"{c}|{regel}"] = k
        teil[schluessel] = {"info": info, "zellen": zellen, "q": {str(c): [A.zuege(v.g.n, c) for v in netze[:1]][0] for c in S.C_WERTE}}
        print(f"  {schluessel}: {time.time() - t0:.0f} s", flush=True)
        speichern(daten)


def abstimmen(daten: dict) -> None:
    """α der Wälderregel auf eigenen Netzen (zwei K50 mit 2 und 5 Querverbindungen, dichte Hälften mit je 80 Knoten und 2), c = 2, 100 Ziehungen je Netz."""
    netze = [N.zwei_vollhaelften(50, 2), N.zwei_vollhaelften(50, 5), N.dichte_haelften(80, 0.4, 2, abgeleitet(S.ABSTIMM_SEED, ZWECK_ABSTIMMEN, 3))]
    vorb = [X.vorbereite(g, abgeleitet(S.ABSTIMM_SEED, ZWECK_ABSTIMMEN, 10 + i)) for i, g in enumerate(netze)]
    zahlen = [X.zufallszahlen(abgeleitet(S.ABSTIMM_SEED, ZWECK_ZIEHEN, i), 100, A.zuege(v.g.n, 2)) for i, v in enumerate(vorb)]
    werte = {}
    for alpha in ABSTIMM_ALPHAS:
        je = []
        for v, u in zip(vorb, zahlen):
            vt = G.nach_wald(G.waldnummern(v.g, v.wald_seed), alpha)
            erg = [A.eine_ziehung(v.g.n, v.kanten, v.B, v.quer, vt.p, vt.fest, zeile)[0] for zeile in u]
            je.append(A.sammle(erg).kennzahlen())
        werte[str(alpha)] = {"zerfall_anteil": float(np.mean([k["zerfallen"] / k["ziehungen"] for k in je])),
                             "eps_median_mittel": float(np.mean([k["eps_median"] for k in je])), "je_netz": je}
        print(f"  alpha {alpha}: {werte[str(alpha)]['zerfall_anteil']:.3f} / {werte[str(alpha)]['eps_median_mittel']:.3f}", flush=True)
    nach_zus = min(ABSTIMM_ALPHAS, key=lambda a: (werte[str(a)]["zerfall_anteil"], werte[str(a)]["eps_median_mittel"]))
    nach_eps = min(ABSTIMM_ALPHAS, key=lambda a: werte[str(a)]["eps_median_mittel"])
    daten["abstimmen"] = {"werte": werte, "gewaehlt_zusammenhang": nach_zus, "gewaehlt_eps": nach_eps, "alphas": list(ABSTIMM_ALPHAS)}
    print(f"  gewählt nach Zusammenhang {nach_zus}, nach eps {nach_eps}")


def gewichte(daten: dict) -> None:
    erg = {}
    for schluessel in S.GEWICHT_NETZE:
        v = X.vorbereite(S.baue(schluessel, S.MESS_SEED, 0), 0)
        erg[schluessel] = {}
        for c in GEWICHT_C:
            e = X.experiment3(v, c, abgeleitet(S.MESS_SEED, ZWECK_ZIEHEN, 900_000 + S.FAMILIEN[schluessel].nummer * 10 + c), 100)
            erg[schluessel][str(c)] = {"q": e.q, "zerfallen": e.zerfallen, "ziehungen": e.ziehungen, "behalten": e.behalten, "eps_median": e.mediane()}
        print(f"  {schluessel}: " + str({c: {k: round(x, 2) for k, x in erg[schluessel][str(c)]['eps_median'].items()} for c in GEWICHT_C}), flush=True)
    daten["gewichte"] = erg


def streichen(daten: dict) -> None:
    je_netz = []
    for i in range(S.STRASSE_NETZE):
        seed = S.strasse_seed(i)
        g = S.strasse(seed)
        folgen = ST.alle_folgen(g, S.ANTEIL_HOECHSTENS, S.STRASSE_ZUFALLSFOLGEN, S.strasse_seed(1000 + i * 100))
        werte = {str(f): ST.werte_bei(folgen, f) for f in range(5, S.ANTEIL_HOECHSTENS + 1)}
        je_netz.append({"n": g.n, "m": len(g.kanten), "werte": werte})
    tabelle = {}
    for f in range(5, S.ANTEIL_HOECHSTENS + 1):
        tabelle[str(f)] = {}
        for name in ST.FOLGEN:
            anteil = [w["werte"][str(f)][name][0] for w in je_netz]
            zus = [w["werte"][str(f)][name][1] for w in je_netz]
            tabelle[str(f)][name] = {"anteil": float(np.mean(anteil)), "zusammen": float(np.mean(zus)),
                                     "netze_zusammen": int(sum(z >= 1.0 - 1e-12 for z in zus))}
    daten["streichen"] = {"netze": S.STRASSE_NETZE, "zufallsfolgen": S.STRASSE_ZUFALLSFOLGEN, "n": [w["n"] for w in je_netz],
                          "m": [w["m"] for w in je_netz], "tabelle": tabelle}


def zusage(daten: dict) -> None:
    erg = {"vollstaendig": [], "gegenprobe": []}
    for n in (20, 100, 120, 150, 200):
        m = n * (n - 1) // 2
        qc, qs = Z.q_min(n, 0.5), Z.q_satz_c1(n, 0.5)
        erg["vollstaendig"].append({"n": n, "m": m, "q_chernoff": qc, "behalten_chernoff": Z.behalten_gleich(m, qc), "q_c1": qs,
                                    "behalten_c1": Z.behalten_gleich(m, qs)})
    for name, g, c, q in (("K100, eps = 0,5", N.vollstaendig(100), None, Z.q_min(100, 0.5)),
                          ("zwei K60, 3 Querverbindungen, c = 4", N.zwei_vollhaelften(60, 3), 4, None)):
        v = X.vorbereite(g)
        q = A.zuege(g.n, c) if q is None else q
        zugesagt = 0.5 if c is None else Z.eps_min(g.n, q)
        u = X.zufallszahlen(abgeleitet(S.MESS_SEED, ZWECK_ZUSAGE, g.n), 100, q)
        werte = np.array([z.eps for z in X.zieh_ziehungen(v, G.R, u)[0]])
        erg["gegenprobe"].append({"netz": name, "n": g.n, "q": q, "zugesagt": zugesagt, "darunter": int((werte <= zugesagt).sum()),
                                  "ziehungen": 100, "eps_max": float(werte.max())})
        print(f"  {name}: q = {q}, zugesagt {zugesagt:.3f}, darunter {int((werte <= zugesagt).sum())}/100, max {werte.max():.3f}", flush=True)
    daten["zusage"] = erg


def zusammenhang(daten: dict) -> None:
    """Viele Ziehungen bei c = 2, nur der Zusammenhang: R und gleichverteilt auf allen Engpassnetzen, dazu Brückensuche (eine Tür) und Nachbarn (dicht)."""
    erg = {}
    for schluessel in S.ENGPASS:
        netze = [X.vorbereite(S.baue(schluessel, S.MESS_SEED, i), 0) for i in range(S.messnetze(schluessel))]
        je_netz = ZUSAMMENHANG_ZUFALL if S.FAMILIEN[schluessel].zufaellig else ZUSAMMENHANG_FEST
        regeln = [G.R, G.GLEICH]
        if schluessel in ("voll1", "hallen"):
            regeln.append(G.BRUECKEN)
        if schluessel in ("voll1", "voll3", "voll10", "dicht3", "dicht10"):
            regeln.append(G.NACHBARN)
        t0 = time.time()
        erg[schluessel] = {}
        for regel in regeln:
            zahl = sum(X.zerfall_zaehlen(v, regel, 2, je_netz,
                                         abgeleitet(S.MESS_SEED, ZWECK_ZUSAMMENHANG, (S.FAMILIEN[schluessel].nummer * 1000 + i)))
                       for i, v in enumerate(netze))
            erg[schluessel][regel] = {"zerfallen": int(zahl), "ziehungen": je_netz * len(netze)}
        print(f"  {schluessel}: {erg[schluessel]} ({time.time() - t0:.0f} s)", flush=True)
        daten["zusammenhang"] = {**daten.get("zusammenhang", {}), **erg}
        speichern(daten)


def speichern(daten: dict) -> None:
    ZIEL.parent.mkdir(exist_ok=True)
    ZIEL.write_text(json.dumps(daten, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


BLOECKE = {"abstimmen": abstimmen, "fest": lambda d: wuerfel(d, BLOECKE_FEST), "zufall_a": lambda d: wuerfel(d, ZUFALL_A),
           "zufall_b": lambda d: wuerfel(d, ZUFALL_B), "gewichte": gewichte, "streichen": streichen, "zusage": zusage, "zusammenhang": zusammenhang}


def main(argumente) -> None:
    if not argumente or any(a not in BLOECKE for a in argumente):
        raise SystemExit("Blöcke: " + ", ".join(BLOECKE))
    for name in argumente:
        daten = json.loads(ZIEL.read_text(encoding="utf-8")) if ZIEL.is_file() else {}
        t0 = time.time()
        print(f"Block {name}", flush=True)
        BLOECKE[name](daten)
        daten["mess_seed"] = S.MESS_SEED
        speichern(daten)
        print(f"Block {name} fertig nach {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
