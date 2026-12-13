# Netz ausdünnen – wann braucht man den Widerstand?

**[→ Demo live ausprobieren](https://sebastianhanisch-netz-ausduennen-demo.streamlit.app/)**

Konzept-Demo der Reihe „Irrfahrten auf Netzen“ (Streamlit, Teil des Portfolios von Sebastian Hanisch).

Die Demo „Widerstand als Netzmaß“ ordnet Knotenpaare und findet, dass R auf dichten Netzen ohne Engpass Nichtnachbarn fast wie die zwei Endgrade ordnet. Diese Demo stellt eine andere Aufgabe (Kanten zufällig ziehen und umgewichten): An den wenigen Engpasskanten folgt R nicht den Graden, und beim Ziehen nach R blieb in den gemessenen Netzen ab c = 2 (q = c·n·ln n Züge) jede Ziehung zusammenhängend; wo die Bauart es zulässt, leisten das auch einfachere Regeln (bei genau einer Tür die Brückensuche, auf dichten Netzen mit vielen Dreiecken das Zählen gemeinsamer Nachbarn), während bei c = 2 auf den gemessenen dreiecksfreien Hälften ein Teil der gleichverteilten Ziehungen zerfiel und keine nach R (bei je K30,30 mit drei Querverbindungen deutlich; mit sechs und auf den zufällig verdrahteten Hälften nur wenige). Verglichen sind nur die gezeigten Regeln; dass es auf dreiecksfreien Netzen ohne R nicht geht, ist damit nicht gezeigt.

**R** ist der **effektive Widerstand** zwischen den zwei Enden einer Kante, wenn jede Kante ein Widerstand von 1 Ohm ist.

## Warum dieses Problem

Ein Netz mit weniger Kanten, dessen quadratische Form nah an der des ursprünglichen Netzes bleibt, kann dieses in Rechnungen mit der Laplace-Matrix vertreten. Wie nah, misst ε. Bei den hier gemessenen Zugzahlen ist ε noch groß: beim Ziehen nach R im Median je nach Netz 0,78 bis 0,84 bei c = 2 und 0,53 bis 0,58 bei c = 4, also weicht die Form für manche Werteverteilung um mehr als die Hälfte ab. Das Verfahren von Spielman und Srivastava zieht Kanten zufällig, proportional zu R, und gewichtet um. R braucht ein Gleichungssystem über das ganze Netz. Die Frage der Demo: **Wann braucht man dafür R, und wann reichen Regeln, die weniger wissen?** (Eine Rechenzeitersparnis wird nicht behauptet: R wird hier exakt gerechnet.)

## Modell und Methodik

* **Ziehen:** q = c·n·ln n Züge mit Zurücklegen (c ∈ {0,5; 1; 2; 4}), Kante e je Zug mit Wahrscheinlichkeit p_e. **Zuggewichte:** jeder Zug einer Kante bringt 1/(q·p_e); nie gezogene Kanten fallen weg. Im Mittel hat jede Kante wieder das Gewicht 1.
* **Maß:** ε = max(1 − λ_min, λ_max − 1), die größte relative Abweichung der quadratischen Form xᵀL_H x / xᵀLx über x senkrecht zur Eins. Das gilt auch für zerfallene Netze (λ_min = 0, also ε ≥ 1; kein Deckel bei 1). „Zerfallen k/N“ = k von N Ziehungen unzusammenhängend. Querschnitt-Fehler: |neues Gewicht aller Querverbindungen − ihre Zahl| / ihre Zahl.
* **Acht Regeln** und was jede weiß:

| Regel | p je Kante | weiß | Aufwand |
|---|---|---|---|
| gleichverteilt | alle gleich | nichts | keiner |
| Gradterm | ∝ 1/d_u + 1/d_v | zwei Grade je Kante | zählen |
| Brückensuche + gleich | Brücken fest mit Gewicht 1 (zusätzlich zu q), Rest gleich | welche Kanten Brücken sind | eine Tiefensuche |
| Nachbarn | ∝ 1/(1 + gemeinsame Nachbarn) | die zwei Nachbarlisten | Listen schneiden |
| Mischung | halb gleichverteilt, halb Nachbarn | die zwei Nachbarlisten | Listen schneiden |
| Wälder (α = 1,5 und 0,5) | gierige Zerlegung in Spannwälder, ∝ (1/Waldnummer)^α | ganzes Netz | kein Gleichungssystem |
| nach R | ∝ R_e | ganzes Netz, alle Umwege | ein Gleichungssystem (hier exakt: Wissens- und Rechenvorteil) |

* **Gleichauf mit R:** ε-Median höchstens 0,05 über R **und** höchstens 5 von 100 Ziehungen mehr zerfallen.
* **Gepaarte Ziehungen:** In jeder vorgerechneten Zelle bekommen alle Regeln dieselben Zufallszahlen. Gleiches q heißt nicht gleich viele Kanten (die App zeigt den behaltenen Anteil je Regel).
* **Messumfang:** feste Netze 200 Ziehungen je Zelle; Netze mit Zufall 40 Netze zu je 10 Ziehungen (400). Alle Zufalls-Seeds (SplitMix64) stehen in `adw_scenario.py`; die Zahlen liegen in `daten/vorgerechnet.json` (erzeugt von `tools/vorrechnen.py`, blockweise). Die Experimente 1 und 3 der App rechnen live mit dem gewählten Zufalls-Seed; ihre Zahlen können von den vorgerechneten abweichen.
* **Netze:** zwei vollständige Hälften K60 mit 1, 3, 10 Querverbindungen (Querverbindung i verbindet Knoten i·(60 // k) links mit demselben rechts; jede Zahl k ist ein eigenes Netz, keine Ergänzung); zwei Hälften je K30,30 mit 3 oder 6 Querverbindungen (verschiedene Endknoten, keine Dreiecke); zufällige dreiecksfreie Hälften (je bipartit 50+50, Kantenwahrscheinlichkeit 0,4, 3 Querverbindungen mit verschiedenen Endknoten); dichte Zufallshälften (je 100 Knoten, 0,4, 3 oder 10 Querverbindungen); zwei Gitterhallen 10×10 mit einer Tür; vollständiges Netz (150 Knoten); dichtes Zufallsnetz (200, 0,2); dichtes Punktnetz in der Ebene (200, mittlerer Grad 40); Netz mit Knotenpunkten (Barabási-Albert, 200, 20 Anschlüsse). Netze mit Zufall: größte zusammenhängende Komponente, nie neu gezogen.

## Befunde (gemessen)

Alle Zahlen sind aus `daten/vorgerechnet.json`; `tests/test_claims.py` prüft die Tabellen und Aussagen und rechnet einen Teil neu.

### Wie zuverlässig ist Ziehen nach R?

* Bei **c = 2 und 4** zerfiel nach R auf allen 13 gemessenen Netzen und Familien keine der vorgerechneten Ziehungen. Eine zusätzliche Messung nur des Zusammenhangs mit **je 10 000 Ziehungen** bei c = 2 auf den neun Netzen mit Engpass (Tabelle unten): nach R 0. Das ist eine Messung, keine Garantie.
* Bei **c = 1** zerfiel nach R höchstens 12 von 400 (Netz mit Knotenpunkten). Bei **c = 0,5** ist R meist zerfallen: 56,5 bis 83,0 % der Ziehungen je Netz oder Familie.

### Engpass, c = 2 (zerfallen/Ziehungen; ε-Median)

| Netz | nach R | gleichverteilt | Gradterm | Brückensuche | Nachbarn | Mischung | Wälder 1,5 | Wälder 0,5 |
|---|---|---|---|---|---|---|---|---|
| zwei K60, 1 Tür | 0/200; 0,79 | 146/200; 1,00 | 143/200; 1,00 | 0/200; 0,78 | 0/200; 0,79 | 0/200; 0,79 | 4/200; 2,31 | 65/200; 1,00 |
| zwei K60, 3 Querverbindungen | 0/200; 0,80 | 81/200; 1,00 | 77/200; 1,00 | 81/200; 1,00 | 0/200; 0,80 | 0/200; 0,78 | 0/200; 2,34 | 23/200; 0,90 |
| zwei K60, 10 Querverbindungen | 0/200; 0,79 | 10/200; 0,84 | 11/200; 0,83 | 10/200; 0,84 | 0/200; 0,87 | 0/200; 0,82 | 0/200; 2,34 | 1/200; 0,88 |
| dreiecksfrei je K30,30, 3 | 0/200; 0,79 | 23/200; 0,83 | 23/200; 0,84 | 23/200; 0,83 | 23/200; 0,83 | 23/200; 0,83 | 0/200; 1,88 | 6/200; 0,89 |
| dreiecksfrei je K30,30, 6 | 0/200; 0,80 | 3/200; 0,81 | 5/200; 0,81 | 3/200; 0,81 | 3/200; 0,81 | 3/200; 0,81 | 0/200; 1,86 | 2/200; 0,87 |
| dreiecksfrei zufällig, 3 | 0/400; 0,80 | 12/400; 0,83 | 15/400; 0,81 | 12/400; 0,83 | 12/400; 0,83 | 12/400; 0,83 | 0/400; 1,68 | 4/400; 0,88 |
| dichte Hälften, 3 | 0/400; 0,79 | 89/400; 0,88 | 76/400; 0,88 | 89/400; 0,88 | 0/400; 0,81 | 0/400; 0,79 | 0/400; 2,09 | 19/400; 0,91 |
| dichte Hälften, 10 | 0/400; 0,78 | 1/400; 0,81 | 4/400; 0,80 | 1/400; 0,81 | 0/400; 0,81 | 0/400; 0,79 | 0/400; 2,08 | 1/400; 0,89 |
| zwei Gitterhallen 10×10, 1 Tür | 0/200; 0,84 | 0/200; 0,87 | 0/200; 0,87 | 0/200; 0,87 | 0/200; 0,87 | 0/200; 0,87 | 0/200; 1,12 | 0/200; 0,88 |

### Engpass, c = 4

| Netz | nach R | gleichverteilt | Gradterm | Brückensuche | Nachbarn | Mischung | Wälder 1,5 | Wälder 0,5 |
|---|---|---|---|---|---|---|---|---|
| zwei K60, 1 Tür | 0/200; 0,53 | 102/200; 1,00 | 103/200; 1,00 | 0/200; 0,54 | 0/200; 0,55 | 0/200; 0,53 | 0/200; 1,53 | 25/200; 0,64 |
| zwei K60, 3 Querverbindungen | 0/200; 0,54 | 25/200; 0,61 | 28/200; 0,61 | 25/200; 0,61 | 0/200; 0,56 | 0/200; 0,55 | 0/200; 1,49 | 0/200; 0,63 |
| zwei K60, 10 Querverbindungen | 0/200; 0,55 | 0/200; 0,58 | 0/200; 0,57 | 0/200; 0,58 | 0/200; 0,59 | 0/200; 0,55 | 0/200; 1,49 | 0/200; 0,61 |
| dreiecksfrei je K30,30, 3 | 0/200; 0,55 | 4/200; 0,58 | 7/200; 0,58 | 4/200; 0,58 | 4/200; 0,58 | 4/200; 0,58 | 0/200; 1,22 | 0/200; 0,60 |
| dreiecksfrei je K30,30, 6 | 0/200; 0,55 | 0/200; 0,56 | 0/200; 0,57 | 0/200; 0,56 | 0/200; 0,56 | 0/200; 0,56 | 0/200; 1,24 | 0/200; 0,61 |
| dreiecksfrei zufällig, 3 | 0/400; 0,54 | 0/400; 0,56 | 2/400; 0,56 | 0/400; 0,56 | 0/400; 0,56 | 0/400; 0,56 | 0/400; 1,09 | 0/400; 0,60 |
| dichte Hälften, 3 | 0/400; 0,53 | 12/400; 0,59 | 18/400; 0,57 | 12/400; 0,59 | 0/400; 0,56 | 0/400; 0,54 | 0/400; 1,34 | 2/400; 0,61 |
| dichte Hälften, 10 | 0/400; 0,54 | 0/400; 0,56 | 0/400; 0,55 | 0/400; 0,56 | 0/400; 0,56 | 0/400; 0,54 | 0/400; 1,35 | 0/400; 0,60 |
| zwei Gitterhallen 10×10, 1 Tür | 0/200; 0,58 | 0/200; 0,59 | 0/200; 0,59 | 0/200; 0,59 | 0/200; 0,59 | 0/200; 0,59 | 0/200; 0,76 | 0/200; 0,61 |

### Nur der Zusammenhang, c = 2, je 10 000 Ziehungen (zerfallen/Ziehungen)

| Netz | nach R | gleichverteilt | Brückensuche | Nachbarn |
|---|---|---|---|---|
| zwei K60, 1 Tür | 0/10 000 | 7 149/10 000 | 0/10 000 | 0/10 000 |
| zwei K60, 3 Querverbindungen | 0/10 000 | 3 700/10 000 | – | 0/10 000 |
| zwei K60, 10 Querverbindungen | 0/10 000 | 376/10 000 | – | 0/10 000 |
| dreiecksfrei je K30,30, 3 | 0/10 000 | 1 452/10 000 | – | – |
| dreiecksfrei je K30,30, 6 | 0/10 000 | 206/10 000 | – | – |
| dreiecksfrei zufällig, 3 | 0/10 000 | 427/10 000 | – | – |
| dichte Hälften, 3 | 0/10 000 | 2 121/10 000 | – | 0/10 000 |
| dichte Hälften, 10 | 0/10 000 | 43/10 000 | – | 0/10 000 |
| zwei Gitterhallen 10×10, 1 Tür | 0/10 000 | 27/10 000 | 0/10 000 | – |

(Bei Familien mit Zufall sind es 40 Netze zu je 250 Ziehungen.)

### Wann braucht man R?

* **Gleichverteilt und Gradterm** verlieren bei c = 2 die Verbindung auf manchen Netzen oft (zwei K60 mit 3 Querverbindungen: 81 und 77 von 200 gegen 0 nach R), auf anderen selten (zwei K60 mit 10: 10 und 11 von 200; Gitterhallen: je 0 von 200, gleichverteilt in 10 000 Ziehungen 27). An den Querverbindungen ist R 2,0- bis 30,0-mal so groß wie der Gradterm (Median, erstes Netz je Familie), innen 0,98- bis 1,01-mal; jede Querverbindung hat ein größeres R als jede Kante innen. |R − Gradterm|/R liegt innen im Median unter 2 % (Ausnahme Gitterhallen: Median 3,2 %, höchstens 19,4 %). Zwei K60 mit 3: über alle Kanten im Median 0,017, höchstens 0,91.
* Die exakte Wahrscheinlichkeit, bei c = 4 keine Querverbindung zu ziehen: eine Tür nach R 3,8·10⁻⁹, gleichverteilt 52,3 %, Gradterm 52,8 %; 10 Querverbindungen nach R 1,3·10⁻¹¹, gleichverteilt 0,15 %.
* **Genau eine Tür:** die Brückensuche mit gleichverteiltem Rest zerfiel bei c = 2 und 4 in 0 von 200 Ziehungen (zwei K60 und Gitterhallen, auch in den 10 000 Ziehungen), wie R. Ohne Brücke (ab 2 Querverbindungen in diesen Netzen) ist sie gleichverteiltes Ziehen.
* **Dichte Netze mit vielen Dreiecken** (zwei K60 mit 1, 3, 10; dichte Hälften mit 3, 10; c = 2 und 4, zehn Zellen): Die **Mischung** lag in keiner Zelle mehr als 0,03 über R im ε-Median und zerfiel in keiner der Ziehungen; bei c = 1 lag sie höchstens 0,04 darüber und zerfiel in 1 bis 3 von 200 bzw. 3 bis 4 von 400. **Nachbarn** allein war in 9 von 10 Zellen gleichauf, nicht bei zwei K60 mit 10 und c = 2 (ε 0,87 gegen 0,79; behalten 24,5 % gegen 27,6 %); zusammen hielt sie dort trotzdem (0 von 200 und 0 von 10 000).
* **Zwei dreiecksfreie Hälften je K30,30 mit 3:** Nachbarn und Mischung sind nach Bauart gleichverteiltes Ziehen (bitgleich). c = 2: gleichverteilt 23 von 200 zerfallen, R 0; keine der Regeln auf der Seite ist gleichauf (Wälder α = 1,5: 0 von 200, aber ε 1,88; α = 0,5: 6 von 200, ε 0,89). **Mit c = 4 ist gleichverteilt dort gleichauf**, ebenso bei c = 2 mit 6 Querverbindungen (3 von 200) und auf den zufälligen dreiecksfreien Hälften (12 von 400, ε 0,83 gegen 0,80; diese letzte Zelle liegt nahe an der Grenze von „gleichauf“ und kann mit anderen Netzen und Ziehungen die Seite wechseln). Bei c = 1 ist der Abstand auf den zufälligen groß (R 5, gleichverteilt 84 von 400). „R wird gebraucht“ ist also eine Aussage mit Netz **und** c. **Dass ohne Gleichungssystem auf dreiecksfreien Netzen nichts mit R gleichzieht, wird nicht behauptet.**
* **Gitterhallen:** bei c = 2 bleiben 99,7 % der Kanten: nichts auszudünnen.

### Ohne Engpass (zerfallen/Ziehungen; ε-Median)

| Netz | nach R | gleichverteilt | Gradterm | Brückensuche | Nachbarn | Mischung | Wälder 1,5 | Wälder 0,5 |
|---|---|---|---|---|---|---|---|---|
| vollständig, 150 Knoten, c = 1 | 0/200; 1,15 | 0/200; 1,15 | 0/200; 1,15 | 0/200; 1,15 | 0/200; 1,15 | 0/200; 1,15 | 9/200; 5,30 | 1/200; 1,34 |
| vollständig, 150 Knoten, c = 2 | 0/200; 0,79 | 0/200; 0,79 | 0/200; 0,79 | 0/200; 0,79 | 0/200; 0,79 | 0/200; 0,79 | 0/200; 3,30 | 0/200; 0,89 |
| dichtes Zufallsnetz, c = 1 | 1/400; 1,17 | 4/400; 1,16 | 6/400; 1,16 | 4/400; 1,16 | 2/400; 1,25 | 1/400; 1,19 | 11/400; 3,25 | 5/400; 1,32 |
| dichtes Zufallsnetz, c = 2 | 0/400; 0,78 | 0/400; 0,80 | 0/400; 0,79 | 0/400; 0,80 | 0/400; 0,84 | 0/400; 0,80 | 0/400; 2,07 | 0/400; 0,89 |
| dichtes Punktnetz, Grad 40, c = 1 | 5/400; 1,17 | 65/400; 1,30 | 6/400; 1,17 | 65/400; 1,30 | 4/400; 1,21 | 12/400; 1,21 | 28/400; 3,27 | 38/400; 1,40 |
| dichtes Punktnetz, Grad 40, c = 2 | 0/400; 0,79 | 2/400; 0,88 | 0/400; 0,79 | 2/400; 0,88 | 0/400; 0,82 | 0/400; 0,82 | 0/400; 2,10 | 0/400; 0,94 |
| Netz mit Knotenpunkten, c = 1 | 12/400; 1,17 | 58/400; 1,29 | 7/400; 1,18 | 58/400; 1,29 | 14/400; 1,37 | 10/400; 1,23 | 52/400; 3,32 | 42/400; 1,46 |
| Netz mit Knotenpunkten, c = 2 | 0/400; 0,79 | 0/400; 0,86 | 0/400; 0,80 | 0/400; 0,86 | 0/400; 0,92 | 0/400; 0,83 | 0/400; 2,14 | 1/400; 0,95 |

Im vollständigen Netz sind R, gleichverteilt, Gradterm, Brückensuche, Nachbarn und Mischung nach Symmetrie **dieselbe Verteilung** (kein Messbefund). Auf dem dichten Zufallsnetz ist gleichverteilt bei c = 1, 2, 4 gleichauf mit R. Auf Punktnetz und Netz mit Knotenpunkten fällt gleichverteiltes Ziehen zurück (c = 1: 65 bzw. 58 von 400 gegen 5 bzw. 12 nach R); der **Gradterm** ist in allen gemessenen Zellen ohne Engpass bei c = 1, 2, 4 gleichauf mit R.

### Die Wälderregel

α wurde auf eigenen Netzen mit eigenen Zufalls-Seeds abgestimmt (zwei K50 mit 2 und 5 Querverbindungen, dichte Hälften mit je 80 Knoten und 2; c = 2, je 100 Ziehungen), nach zwei Zielen getrennt: nach dem Zusammenhang α = 1,5, nach ε α = 0,5. Beim Zusammenhang lagen α = 1,5 und 2, der obere Rand des Rasters 0,25 bis 2, gleichauf (0,0 % zerfallen); gewählt ist 1,5 wegen des kleineren ε-Medians. α = 0,5 liegt innerhalb des Rasters.

| α | zerfallen (Mittel) | ε-Median (Mittel) |
|---|---|---|
| 0,25 | 16,7 % | 0,92 |
| 0,50 | 8,0 % | 0,90 |
| 0,75 | 2,0 % | 1,02 |
| 1,00 | 0,3 % | 1,21 |
| 1,50 | 0,0 % | 2,11 |
| 2,00 | 0,0 % | 4,50 |

Auf den bewerteten Netzen: zwei K60 mit 3, c = 2: α = 1,5 zerfiel 0 von 200, aber ε 2,34; α = 0,5: 23 von 200 zerfallen, ε 0,90 (R: 0, 0,80). In den zehn Zellen der Netze mit vielen Dreiecken (c = 2 und 4) ist keine der zwei Einstellungen gleichauf mit R; auf den Gitterhallen ist α = 0,5 bei c = 2 und 4 gleichauf. α = 1,5 behält weniger Kanten (zwei K60 mit 1 Tür, c = 4: 26 % gegen 48 % nach R, α = 0,5: 45 %). Das ist **diese** einfache Wälderregel, keine Aussage über Verfahren dieser Art. Die Nachbarnregel und die Mischung haben keine Stellgröße; sie sind in Kenntnis der Netzbauart entworfen und hier mit neuen Zufalls-Seeds gemessen.

### Wozu die Gewichte? (gezogen nach R, dieselbe Kantenmenge, ε-Median, 100 Ziehungen)

| Netz | Zuggewichte | 1/π | alle 1, beste Skala | alle 1, Skala m/behalten |
|---|---|---|---|---|
| vollständig, 150 Knoten, c = 2 | 0,78 | 0,74 | 0,61 | 0,74 |
| vollständig, 150 Knoten, c = 4 | 0,52 | 0,49 | 0,44 | 0,49 |
| zwei K60, 1 Tür, c = 2 | 0,77 | 0,67 | 0,79 | 2,64 |
| zwei K60, 1 Tür, c = 4 | 0,54 | 0,42 | 0,56 | 1,11 |
| zwei K60, 3 Querverbindungen, c = 2 | 0,77 | 0,67 | 0,78 | 2,62 |
| zwei K60, 3 Querverbindungen, c = 4 | 0,54 | 0,44 | 0,55 | 1,11 |
| dichtes Punktnetz, Grad 40, c = 2 | 0,78 | 0,62 | 0,66 | 1,05 |
| dichtes Punktnetz, Grad 40, c = 4 | 0,54 | 0,38 | 0,44 | 0,55 |
| Netz mit Knotenpunkten, c = 2 | 0,84 | 0,61 | 0,61 | 0,82 |
| Netz mit Knotenpunkten, c = 4 | 0,55 | 0,38 | 0,40 | 0,43 |

* π = 1 − (1 − p)^q ist die Wahrscheinlichkeit, dass die Kante behalten wird. In allen 15 vorgerechneten Zellen (fünf Netze, c = 1, 2, 4) lag **1/π unter den Zuggewichten**; die Zuggewichte waren nie die beste der vier. 1/π ist aber nicht die Form, für die die Zusage gilt.
* Die **beste gemeinsame Skala** wird aus den Eigenwerten gegen das Ausgangsnetz bestimmt – ein Wissensvorteil, den niemand hat, der ausdünnt, um zu sparen. Bei c = 2 und 4 war sie auf den zwei K60-Netzen um 0,01 bis 0,02 schlechter als die Zuggewichte, auf den drei anderen besser.
* Mit der ehrlichen Skala (nur die Kantenzahlen bekannt) wird die Tür falsch gewichtet (zwei K60, 1 Tür, c = 2: ε 2,64 gegen 0,77): sie bekommt das Gewicht m/behalten (etwa 3,6) statt 1, und schon der Türschnitt weicht um den Faktor 3,6 ab. „Ohne Umgewichten ist es schlecht“ gilt also **nicht pauschal**. Ob H zusammenhängt, hängt nur an der Kantenmenge. Bei c = 2 und 4 war in diesen Zellen keine Ziehung zerfallen.

### Streichen ohne Gewichte (10 straßenähnliche Netze, 150 Knoten, 210 Kanten)

Anteil der Knoten in der größten Komponente, in Klammern Zahl zusammenhängender Netze (zufällig: Anteil zusammenhängender Fälle über 50 Folgen je Netz). **Das ist nicht das Verfahren von Spielman und Srivastava.**

| gestrichen | kleinstes R, einmal gerechnet | kleinstes R, jedes Mal neu | größtes R, einmal gerechnet | zufällig |
|---|---|---|---|---|
| 5 % | 100,0 % (10/10) | 100,0 % (10/10) | 90,9 % (0/10) | 97,3 % (11,6 %) |
| 10 % | 99,6 % (4/10) | 100,0 % (10/10) | 83,5 % (0/10) | 93,4 % (1,2 %) |
| 15 % | 98,9 % (2/10) | 100,0 % (10/10) | 75,2 % (0/10) | 87,5 % (0,0 %) |
| 20 % | 96,5 % (0/10) | 100,0 % (10/10) | 66,7 % (0/10) | 80,5 % (0,0 %) |
| 25 % | 90,9 % (0/10) | 100,0 % (10/10) | 56,3 % (0/10) | 70,3 % (0,0 %) |

* **Neu gerechnet** trennt das Streichen nie, solange es Kreise gibt: R_e ist der Anteil der Spannbäume, die e enthalten, also genau für Brücken 1 und sonst kleiner. Das ist ein Satz über den Zusammenhang, **keiner über ε** (ε beim Streichen ist nicht gemessen).
* **Einmal gerechnet** waren bei 5 % noch alle 10, bei 7 % 9, bei 10 % 4 und ab 17 % keines der Netze zusammen. Nach dem Anteil in der größten Komponente lag die Folge bei jedem Anteil von 5 bis 25 % **über** zufälligem Streichen.
* Ein Preprint (J. Shen, *When Edge Importance Disagrees*, arXiv 2609.29540; **nur die Zusammenfassung gelesen**) vergleicht auf 27 Stadtstraßennetzen zufälliges Streichen mit Streichen nach kleiner Kanten-Zwischenzentralität und nach kleinem Widerstand. Laut Zusammenfassung erhält das Widerstands-Streichen die Konnektivität nur unter 10 % gut und fällt darüber in immer mehr Städten hinter zufälliges Streichen zurück; die Zwischenzentralität ist dort auf allen drei Maßen bei jedem Anteil die beste der drei. „Konnektivität“ ist dort anders gemessen als hier: Das reine Topologiemaß der Zusammenfassung ist der Erhalt des zweitkleinsten Eigenwerts des normierten Laplace in der größten Komponente, nicht der Anteil der Knoten in dieser Komponente. Mit der Tabelle oben lässt sich die Aussage deshalb nicht vergleichen. Die Zwischenzentralität ist hier nicht gemessen; ob dort neu gerechnet wurde, sagt die Zusammenfassung nicht.

### Die Zusage

* **Satz 1** (Spielman/Srivastava): q = 9·C²·n·log n / ε² Züge, p_e ∝ w_e·R_e, Gewicht w_e/(q·p_e), 1/√n < ε ≤ 1, n „groß genug“, Erfolg mindestens ½, **C nicht beziffert**. So lässt sich der Satz nicht auswerten. Setzt man **C = 1** und den natürlichen Logarithmus (eine Annahme), bleiben im vollständigen Netz bei ε = 0,5 erwartet 96,5 % (n = 100), 91,1 % (150) und 85,3 % (200) der Kanten.
* **Matrix-Chernoff** (Tropp, Theorem 1.1) auf dasselbe Ziehen: eine **eigene Anwendung** einer Standardungleichung, kein Satz aus dem Aufsatz von Spielman und Srivastava. Tropps Satz ist mit der Quelle abgeglichen; die Anwendung hat ein unabhängiger KI-Prüfer neu hergeleitet und in einer Gegenbeispielsuche auf kleinen Netzen keine Verletzung gefunden. **Eine Begutachtung durch Fachleute ist das nicht.** Erfolg ≥ ½, ε = 0,5, vollständiges Netz: q = 4 931 / 7 964 / 11 151 für n = 100 / 150 / 200, erwartet bleiben **63,1 / 51,0 / 42,9 %**. Ob die Garantie Kanten spart, hängt am Netz: Auf den übrigen 12 Netzen und Familien (vorgerechnete Netze) bleibt beim Ziehen nach R mit der für ε = 0,5 verlangten Zugzahl erwartet ein größerer Anteil der Kanten: rund 82 % auf den drei Netzen aus zwei K60, 91,4 bis 99,6 % auf den dreiecksfreien und den übrigen Netzen mit Zufall und gerundet 100 % auf den Gitterhallen.
* Für die gemessenen Zugzahlen sagt sie bei c ≤ 2 **kein ε unter 1** zu; bei c = 4 ε ≤ 0,843 (n = 120), 0,842 (150), 0,839 (200; zugesagte Werte sind aufgerundet). Für das **gemessene** ε (Median; zwei K60 mit 3 und vollständiges Netz mit 150 Knoten, c = 2 und 4) verlangt sie das 2,2- bis 2,3-Fache der Züge.
* **Nur Zusammenhang** (unterer Rand gegen ε = 1): P(zerfallen) ≤ (n−1)·e^(−q/(n−1)); bei c = 2 höchstens 0,77 % (n = 120) bzw. 0,48 % (200; Schranken sind aufgerundet). Bei c = 1 liegt die Schranke über 95 %: sie sagt praktisch nichts.
* Gegenprobe am Netz: vollständig mit 100 Knoten und q = 4 931 (zugesagt ε ≤ 0,5): 100 von 100 Ziehungen darunter, größtes ε 0,48; zwei K60 mit 3, c = 4 (zugesagt ε ≤ 0,843): 100 von 100, größtes ε 0,73. Die Gegenprobe zeigt nur, dass die Zusage dort nicht verletzt wird, nicht dass sie scharf ist.

### Das Handnetz „zwei Hallen“ (zwei Dreiecke, eine Tür)

R = 2/3 auf den Dreieckskanten, 1 auf der Tür; der Gradterm gibt der Tür den kleinsten Wert (2/3 gegen 5/6 und 1). p(Tür) je Zug: R 1/5, gleichverteilt 1/7, Gradterm 1/9, Nachbarn 1/4; Tür in 10 Zügen nie: 0,1074 / 0,2141 / 0,3079 / 0,0563. P(gezogenes Netz zusammenhängend), R / gleich / Gradterm / Nachbarn: q = 10: 0,6619 / 0,6166 / 0,5544 / 0,6559; q = 21: 0,9820 / 0,9557 / 0,9118 / 0,9836. Von q = 5 bis 40 R vor gleich vor Gradterm; ab q = 15 (bis 40) liegt „Nachbarn“ vor R: R ist nicht für jede Zugzahl die beste Ziehverteilung für den Zusammenhang. Jede Kante genau einmal gezogen: ε = 2/7. Eine zerfallene Ziehung (0–1 sechsmal, 1–2, 3–4, 3–5, 4–5 je einmal): ε = 2,142.

## Ehrliche Grenzen

* Alle Messungen: ungewichtete Ausgangsnetze mit höchstens 200 Knoten (der Zusage-Rechner wertet nur Formeln aus, auch für 500 und 1 000 Knoten); das Wachstum von „zerfallen“ mit n bei festem c ist nicht gemessen.
* Gemessen ist die quadratische Form. Sie begrenzt Schnitte, **nicht** Weglängen; Wege oder Flüsse auf H wurden nicht gerechnet.
* R wird exakt gerechnet; Näherungsverfahren für R, gezogene Spannbäume oder Rechenzeiten sind nicht gemessen.
* Nur die gezeigten Regeln: andere Zählregeln (etwa Umwege), Zertifikats-Wälder oder Kantenstärken sind nicht gemessen, und dazu ist keine Literatur gelesen.
* Beim Streichen nur der Zusammenhang; ε, algebraische Konnektivität, Zwischenzentralität und echte Straßennetze sind nicht gemessen.
* Die Grenze „gleichauf“ ist gesetzt; Zellen nahe der Grenze können mit anderen Ziehungen die Seite wechseln.
* Modellnetze, kein belegter Einsatz, keine Neuheitsaussage. Ein Literaturwert-Test fehlt (offen).

## Verifikation

* **Handrechnungen** am Handnetz (R, Rangumkehr, Ziehwahrscheinlichkeiten, Zusammenhang, ε = 2/7 und 2,142, Streichen, beste Skala 3/2), Zugzahlen der Zusage.
* **Orakel** (anderer Rechenweg): R gegen geerdeten Laplace in Brüchen und Spannbaum-Anteil; ε gegen das verallgemeinerte Eigenwertproblem (`scipy.linalg.eigh`) auf geerdeten Matrizen; Brücken gegen Entfernen-und-Prüfen und networkx; gemeinsame Nachbarn gegen A²; Verlauf beim Streichen und „neu gerechnet“ gegen direktes Zählen und Brüche; E[L_H] = L, Varianz und π gegen Aufzählung aller Zugfolgen; Zusammenhang gegen eine eigene Vereinigungssuche; Handnetz gegen die Dynamik über die Menge gezogener Kanten. Bei der Matrix-Chernoff-Schranke prüfen die Tests nur dieselbe Ungleichung in zweiter Schreibweise und Ziehproben, keinen unabhängigen mathematischen Weg.
* **Eigenschaften** (je 10 bis 30 Netze): Umnummerieren, gemeinsame Skala, Bäume, Foster, zerfallen ⇒ ε ≥ 1, neu gerechnetes Streichen trennt nie, ohne Dreiecke Nachbarn = Mischung = gleichverteilt.
* **Zahlen:** `tests/test_claims.py` prüft die Tabellen gegen `daten/vorgerechnet.json` und rechnet einen Teil neu (alle festen Netze bei c = 2, die Netze mit Zufall bei c = 2 für R und gleichverteilt, Gewichte, Streichen, Zusage, Abstimmung, ein Zusammenhangslauf), als Band (±3 je 100 Ziehungen, ε ±0,03).
* **Oberfläche:** AppTest (Standard, jeder Button, jedes Preset mit Verdikt-Zeilen, jede Option, Regler an den Rändern, Permalink, alle vier Experimente und der Zusage-Rechner), Layout-, Footer- und Laufzeit-Import-Test.
* **Rundung:** `tests/test_garantie_anzeige.py` prüft am angezeigten Text, dass zugesagte ε und die Schranke für P(zerfallen) nicht zu klein gezeigt werden, und an den Rechenfunktionen, dass die Mindestzahl der Züge nach Satz 1 (C = 1) aufgerundet und die nach Chernoff die kleinste ausreichende ist.
* Gesamt: **720 Tests** (`python -m pytest tests -q`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `adw_netze.py` | Netzerzeuger |
| `adw_zufall.py`, `adw_rng.py` | SplitMix64 (blockweise) und abgeleitete Zufalls-Seeds |
| `adw_widerstand.py` | R je Kante, Gradterm, Umrechnung für ε |
| `adw_regeln.py` | die acht Ziehregeln |
| `adw_algorithm.py` | Ziehen, Gewichte, ε, Zusammenhang |
| `adw_zusage.py` | Satz 1 (mit Annahme C = 1) und Matrix-Chernoff |
| `adw_streichen.py` | Streichen ohne Gewichte |
| `adw_hand.py` | Handnetz exakt |
| `adw_scenario.py` | Netzfamilien und Zufalls-Seeds |
| `adw_experimente.py` | die Rechnungen der vier Experimente |
| `adw_daten.py` | die vorgerechneten Zahlen laden |
| `adw_evaluation.py` | Verdikte (reine Funktionen) und Zahlformate |
| `adw_karte.py`, `adw_visualization.py` | Plotly-Figuren, Achsen gesperrt |
| `adw_constants.py`, `adw_presets.py`, `adw_layout.py` | Texte, Presets, Permalink, fester Kopf |
| `tools/vorrechnen.py` | rechnet `daten/vorgerechnet.json` neu |
| `tests/` | Handrechnungen, Orakel, Eigenschaften, Randfälle, Verdikte, Claims, Oberfläche |

## Bewusst nicht umgesetzt

* R als Wahrscheinlichkeit im Zufallsspannbaum, Foster, Matrix-Baum, Wilson: Demo [Zufällige Spannbäume](https://sebastianhanisch-random-spanning-tree-demo.streamlit.app/). Die quadratische Form: [Spektrale Schnitte](https://sebastianhanisch-spektrale-schnitte-demo.streamlit.app/). Brückensuche und kleine Schnitte: [Brücken](https://sebastianhanisch-bridges-demo.streamlit.app/), [Gomory-Hu-Baum](https://sebastianhanisch-gomory-hu-demo.streamlit.app/), [Satz von Menger](https://sebastianhanisch-menger-demo.streamlit.app/). Billigstes brückenfreies Teilnetz: [Zusammenhang verstärken](https://sebastianhanisch-zusammenhang-verstaerken-demo.streamlit.app/).
* R zwischen beliebigen Paaren, Kantenausfall und Netzausbau gehören zur Demo „Widerstand als Netzmaß“.
* **Namensfalle:** In anderen Demos des Portfolios heißt „Ausdünnen“ das Verwerfen von Ankünften oder Messwerten; hier ist spektrales Ausdünnen (spectral sparsification) gemeint.
* Das schnelle Näherungsverfahren für R, Gewichte am Ausgangsnetz, eine OR-Kulisse.

## Quellen

* D. Spielman, N. Srivastava: *Graph Sparsification by Effective Resistances*, arXiv 0803.0929 (gelesen: Abschnitt 1, Satz 1 und der Beginn des Beweises).
* J. Tropp: Matrix-Chernoff-Ungleichung, arXiv 1004.4389, Theorem 1.1 (nur ein Teil des Textes gelesen).
* J. Shen: *When Edge Importance Disagrees*, Preprint, arXiv 2609.29540 (nur die Zusammenfassung gelesen).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und SciPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Irrfahrten auf Netzen: Trefferzeit bis Schnitt](https://sebastianhanisch.net/konzepte-irrfahrten.html).
