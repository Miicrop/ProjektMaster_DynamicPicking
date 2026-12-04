# Greifgenauigkeit – Nachrechnung aus den Vergleichsläufen (2026-12-02)

Zweck: belegte Zahlen für Dokument B, Kap. 8.
Grundlage: alle Läufe in `vergleiche/` vom 24.11. bis 30.11. Das sind 405 Fahrten an der Anlage, alle mit bekannter Lage.
Die Skripte liegen in `skripte/`, die Ergebnisse je Fahrt in `fahrten_nachgerechnet.csv`.

## Methode

- **Bewertungspunkt Policy:** Die Policy fährt bis 1 mm über die Objektoberkante (Probegriff). Bewertet wird die Stelle,
  an der sie laut dem Rest ihres Aktionsblocks geschlossen hätte. So macht es auch die Griffprüfung in `bc/known_pose.py`.
- **Endabstieg senkrecht ab h:** Lage und Drehung des TCP beim ersten Takt unter Oberkante + h. Danach wird senkrecht auf
  die Greifhöhe abgesenkt (wie `bc/endabstieg.py`, Modus `senkrecht`). Die Werte sind **aus den gefahrenen Bahnen
  nachgerechnet**. Die Fahrten mit echtem Endabstieg am 27.11. hatten keine bekannte Lage und sind nicht bewertbar.
- **Kriterien:** Die Höhe zählt nicht, weil sie der Abstieg plant.
  - **frei:** Die Backen setzen nicht auf (Spiel ≥ 0) und liegen am Objekt an.
  - **streng:** Spiel ≥ 0,5 mm und |längs| ≤ 5 mm. Das entspricht der Griffprüfung ohne Höhenwarnung.
- **Kontrolle:** Die eigene Prüfung ergibt in allen 320 Fahrten mit gespeicherter Griffprüfung dieselben Werte für quer
  und längs (±0,05 mm).
- **Achtung, die amtliche Zählung hat sich geändert:**
  - Bis zum 26.11. galt nur Spiel ≥ 0,5 mm als Erfolg.
  - Ab dem 30.11. zählt „Erfolg mit Warnung“ (Spiel 0–0,5 mm, längs > 5 mm, Höhe) mit.
  - Deshalb werden hier überall **frei/streng** verwendet und nicht die amtlichen Zahlen.

## Hauptergebnis: Stufen am 30.11.

50 Lagen im Raster, jedes Modell einmal je Lage, Glättung 0,5, Licht und Lagen für beide Modelle gleich.
Der 95-%-Bereich ist nach Wilson berechnet.

| Stufe | frei | 95-%-Bereich | streng |
|---|---|---|---|
| G2c (579 Demos, ohne DAgger), Policy bis zum Griff | 30/50 = **60 %** | 46–72 % | 23/50 = 46 % |
| G2b (+ 40 DAgger-Episoden), Policy bis zum Griff | 33/50 = **66 %** | 52–78 % | 25/50 = 50 % |
| G2b + Endabstieg senkrecht ab 10 mm | 43/50 = 86 % | 74–93 % | 37/50 = 74 % |
| G2b + Endabstieg senkrecht ab 12 mm | 44/50 = **88 %** | 76–94 % | 36/50 = 72 % |
| G2b + Endabstieg senkrecht ab 20 mm | 43/50 = **86 %** | 74–93 % | 39/50 = 78 % |
| G2b + Endabstieg senkrecht ab 5 mm | 40/50 = 80 % | 67–89 % | 34/50 = 68 % |
| G2c + Endabstieg senkrecht ab 12 / 20 mm | 38 / 40 von 50 = 76 / 80 % | | |

**Paarweise je Lage, G2b gegen G2c:**

| Kriterium | beide | nur G2b | nur G2c | keins |
|---|---|---|---|---|
| Policy bis zum Griff, frei | 24 | 9 | 6 | 11 |
| Policy bis zum Griff, streng | 15 | 10 | 8 | 17 |
| Endabstieg ab 12 mm, frei | 38 | 6 | 0 | 6 |

Lesart:
1. **DAgger (G2c → G2b)** bringt +3 von 50. Paarweise gewinnt G2b 9 Lagen und verliert 6. Das liegt **innerhalb der
   Streuung** und ist kein belegter Gewinn. Das passt zum 26.11.: Ein Training je Variante unterscheidet sich zufällig um bis
   zu ±3 von 15.
2. **Der geplante Endabstieg** ist der deutlichste Schritt. Bei G2b steigt der Anteil von 66 auf 84–88 % (frei), streng von 50
   auf 68–78 %. Bei G2b verliert der Abstieg ab 10–12 mm keinen Griff, den die Policy allein geschafft
   hätte: Er gewinnt 10–11 Lagen dazu und verliert keine. Ab 20 mm verliert er 1. G2c steigt ebenfalls (60 → 76–80 %):
   9–12 Lagen gewonnen, je 2 verloren.
   Die günstigste Starthöhe liegt bei 10–20 mm über der Oberkante. Unter 10 mm wird es wieder schlechter.
   Das ist genau der Bereich, in dem die Daten keine Korrekturen enthalten (Rauschtrichter endet darüber).
3. Die übrigen Fehlgriffe sind meist knapp. Der Median von |quer| liegt bei etwa 1,8 mm, das Spiel je Backe bei 2,45 mm.

## Glättung (gleiche Lagen 30.11.)

Der Lauf ohne Glättung (Glättung aus) endete wegen Probe 17 mm schon 17 mm über der Oberkante. Sein
amtliches Ergebnis (7/19) wird also in einer anderen Höhe bewertet als die Läufe mit Probe 1 mm und ist **nicht vergleichbar**.
Fair verglichen wird an derselben Stelle der Bahn, 20 mm über der Oberkante, auf denselben 19 Paaren aus Lage und Modell:

| | frei bei Endabstieg ab 20 mm |
|---|---|
| ohne Glättung | 4/19 = 21 % |
| Glättung 0,5 | 11/19 = 58 % |

Die Stichprobe ist klein (Lagen 1–10, darunter die schwere Reihe y = −263). Die Richtung ist eindeutig, die Höhe des
Gewinns ist unsicher.

## 26.11. (15 Lagen, sechs Modelle je einmal)

| Modell | frei | streng | + Endabstieg ab 12 mm (frei) |
|---|---|---|---|
| G2 (399 Demos) | 8/15 = 53 % | 3/15 = 20 % | 8/15 |
| G2b | 11/15 = 73 % | 10/15 = 67 % | 13/15 = 87 % |
| G2-D fest (DAgger spät) | 9/15 = 60 % | 4/15 = 27 % | 12/15 |
| G2b-D fest (DAgger spät) | 8/15 = 53 % | 7/15 = 47 % | 10/15 |

G2 → G2b vereint zwei Änderungen: 180 Demos mehr und 40 DAgger-Episoden. Der 30.11. trennt beide (G2c gegen G2b).
Danach kommt der Gewinn eher von den zusätzlichen Demos als von DAgger.

## Abgleich mit den Zahlen der Präsentation

| Präsentation | Nachgerechnet | Für Dokument B |
|---|---|---|
| ohne Glättung 37 % (7/19) | stimmt als Zählung, aber in 17 mm Höhe bewertet | **nicht verwenden**; stattdessen 21 % → 58 % an gleicher Stelle |
| Glättung 60 % (G2c 30/50) | bestätigt | 60 % (frei), 46 % streng |
| DAgger 66 % (G2b 33/50) | bestätigt | 66 % (frei), 50 % streng; Unterschied im Rauschen |
| Endabstieg „kurz vor dem Objekt“ 76 % | nicht reproduziert (ab 5 mm: 80 % frei / 68 % streng) | nicht verwenden |
| Endabstieg ab 20 mm 86 % | bestätigt (43/50) | 86 % frei, 78 % streng |
| 26.11. G2b 10/15, Endabstieg ab 12 mm 87 % | bestätigt (streng 10/15, frei mit Endabstieg 13/15) | verwendbar |
| G2 4/15 → G2b 10/15 | amtlich korrekt (Kriterium damals Spiel ≥ 0,5 mm) | als streng: 3/15 → 10/15 |
| 62 % | in keiner Teilmenge als Anteil; vermutlich die Zahl 62 (G2b frei in 103 Fahrten = 60 %) | nicht verwenden |

## Grenzen

- Jedes Modell fuhr je Lage nur einmal. Die Vertrauensbereiche sind breit (±13 Prozentpunkte bei n = 50).
- Den Endabstieg gibt es nur nachgerechnet. Angenommen ist, dass der geplante Abstieg Lage und Drehung genau hält.
  Der Nachlauf (~1–2 mm bei 0,02 m/s) ist nicht berücksichtigt.
- Bewertet wird die Geometrie und kein echtes Schließen. Ob das Objekt im Greifer sitzt, wurde nicht gemessen.
