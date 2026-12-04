# Blueprint Dokument B – Abgabebericht Modul 4 (Behavior Cloning)

Stand 2026-12-02, Ergebnis des Planungsgesprächs. Dieses Dokument ist die Referenz für den Entwurf.

**Erster Entwurf steht (02.12.):**
- Quelle: `main.tex` und `kapitel/`; PDF unter `build/main.pdf`
- Umfang: 32 Seiten Text, 40 Seiten gesamt
- Kapitel laufen fortlaufend, die Entscheidungskästen sind einzeilig gesetzt
- Diagramme Kap. 8: `Berichte/2026-12-02_Greifgenauigkeit_Nachrechnung/skripte/abbildungen.py`
- Offene `\todo`: Objektiv der Szenenkamera, Abstimmung Override 0,5, Vergleich mit M2
Die übrigen Dokumente:
- **A** (`../Ausfuehrlich/`): ausführliche Doku, Stand 24.11.
- **C** (`../Bedienanleitung/`): intern
- Kapitel 8 der Gruppenarbeit: `thesis/chapters/08_ki_greifen.tex`

## 1. Rahmen

| Punkt | Festlegung |
|---|---|
| Art | bewerteter Einzelbericht zu M4, Teil der Projektabgabe |
| Umfang | 20–30 Seiten mit Abbildungen, Ziel ≈ 27 |
| Stand | Projekt quasi fertig, aber nicht abgeschlossen. Offene Punkte werden offen benannt. |
| Stil | Deutsch, technisch. **Jede Entscheidung wird begründet**: Kasten *Entscheidung · Alternativen · Begründung · Beleg*, dazu eine Sammeltabelle im Anhang. |
| Zahlen | nur Zahlen, die in Berichten, Vergleichsläufen oder Rohdaten belegt sind. Die Präsentationszahlen werden vor der Übernahme nachgerechnet. |
| Weggelassen | MuJoCo-Taktiksimulation (war nicht Ziel des Projekts) |
| Basis | Präambel `../praeambel.tex`, Literatur `../m4.bib`, Abkürzungen `../abkuerzungen_m4.tex` |

## 2. Roter Faden

Erst die **Idee**, dann die **Umsetzung** (Aufnahme, Training, Ausführung), dann die **Probleme in der Reihenfolge, in der sie
auftraten**, dann das **Ergebnis bei der Greifgenauigkeit**, zum Schluss die **Grenzen bzw. Lessons Learned**.

**Durchgehende Lehre – Policy und Planer teilen sich die Aufgabe.** Die Policy behält nur den Teil, den die Daten gut
abdecken. Den Rest übernimmt der Planer:

1. **Transport nach dem Griff weggelassen** (Export „nur bis Griff“, Transport geplant):
   - Am Greifpunkt war der Zustand mehrdeutig: Während der Pause sagten die Daten mal „bleiben“, mal „los“.
   - Ausgerechnet der Transport war der unsicherste Teil der Bahn.
   - Ohne ihn wurde die Policy besser: C gegenüber A, G2 gegenüber G.
2. **Endabstieg geplant** (am Ende, ab 10–20 mm über dem Objekt):
   - In den letzten Millimetern fehlen Korrekturen in den Daten. Der Rauschtrichter endet über dem Objekt, darunter fährt der Planer ideal und „blind“.
   - Die Policy hat dort nie gelernt, einen Versatz zurückzunehmen, und tut sich schwer.
   - DAgger sollte diese Korrekturen nachliefern. Eine Übernahme weiter oben (23.11.) half. Eine sehr späte Übernahme (25.11.) brachte keinen Gewinn und eher Pendeln.
3. **Folgerung (Grenze des Ansatzes):** Die Daten müssen Korrekturen genau dort enthalten, wo die Genauigkeit gebraucht wird. Bei 2,45 mm Spiel je Backe ist das der letzte Zentimeter. Der geplante Endabstieg ist eine Zwischenlösung. Der Ansatz passt besser zu Greifern mit mehr Spiel.

Diese Lehre wird in Kap. 3 angelegt (Trichter), in Kap. 6 und 7 entwickelt, in Kap. 8 gemessen und in Kap. 10 bewertet.

## 3. Begriffe: Datensätze und Modelle (geprüft an den Exporten)

| Name | Daten | Export | Bemerkung |
|---|---|---|---|
| Datensatz 1 | 02., 03. und 09.11.: 602 Ep., Endanflug 0,05 m/s; 11.11.: 151 Ep. (50 Lagen, 20 als Testlagen zurückgehalten) | – | davor 26.10.: 167 Ep., erstes Modell mit echten Bildern |
| A / C | Datensatz 1 ohne Testlagen (694) | A ganz, C nur bis Griff | Variantenreihe, **im Bericht nur als kurzer Absatz** |
| **C2** | 02., 03. und 09.11. (602, Split 543/59) | nur bis Griff | Anlagentest 16.11. |
| C3 / C3a | wie C2 | nach Drehung gewichtet / ausgedünnt | gegen den Drehbias |
| Datensatz 2 | 19.11.: 399 Ep.; 23.11.: +180 Ep.; Endanflug **0,02 m/s**; neues Licht | – | Vormittagstest 23.11. mit 0,03 m/s nicht im Training (`data/2026-11-23_vormittag_test35mm_G5090`) |
| G / **G2** | 19.11. | ganz / nur bis Griff | |
| G3 / G4 | 19.11. | Drehlabel gekappt / Takte ausgeblendet | nur VM, ohne klaren Effekt |
| **G2c** | 19.11. + 23.11. (579) | nur bis Griff | ohne DAgger |
| **G2b** | G2c + 40 DAgger-Ep. vom 23.11. (619) | nur bis Griff | Ordnername „580“ ist veraltet |
| G2-D / G2b-D | + DAgger 25.11., `--val-wie` fest/gemischt | nur bis Griff | späte Übernahme, kein Gewinn |

**Tempo, transparent:** 0,05 → 0,02 m/s ist eine **Annahme** („langsamer ist besser“: weniger Nachlauf, schärfere Bilder,
mehr Takte nah am Objekt). Für einen Vergleich mehrerer Datensätze mit unterschiedlichen Geschwindigkeiten fehlte die Zeit.

## 4. Kapitelplan

| Nr. | Kapitel | Seiten | Kernaussage |
|---|---|---|---|
| 1 | Aufgabe und Abgrenzung | 1,5 | M4 greift (PICK bis PRE_PLACE), M2 legt ab; Erfolg = geometrische Griffprüfung, 2,45 mm Spiel je Backe |
| 2 | Idee: Imitation Learning | 3 | Warum lernen statt planen; BC, Verteilungsverschiebung, Noise Injection, DAgger, Diffusion Policy |
| 3 | Umsetzung | 6 | Beobachtung/Aktion, Planer statt Teleoperation, Rauschtrichter, Kameras, Training, Ausführung, Sicherheit |
| 4 | Simulation → VM → Anlage | 2 | Was welche Stufe prüfen kann; VM nur für Vergleiche |
| 5 | Problem 1: Zittern und Nachlauf | 4 | Ursache gemessen; 15 Hz Policy / 60 Hz `servo_j`, Override 0,5 |
| 6 | Problem 2: Datensatz 1 bis C2/C3 | 3,5 | nur bis Griff; Versatz im letzten Abstieg; Drehbias; dunkle Bilder |
| 7 | Problem 3: Datensatz 2, Pendeln, DAgger | 4 | neue Standards, Glättung, DAgger früh/spät, G2c gegen G2b |
| 8 | Ergebnis: Greifgenauigkeit | 3 | Stufe für Stufe bis zum geplanten Endabstieg; Messmethode, Streuung |
| 9 | Bedienoberfläche und Werkzeuge | 1,5 | Reiter, automatisierte Aufnahme, Vergleich, Einbindung |
| 10 | Diskussion, Lessons Learned, Ausblick | 2 | Policy + Planer als Muster, Grenzen, offene Punkte |
| A | Anhang: Entscheidungstabelle, Parameter | 1–2 | |

### Kap. 1 – Aufgabe und Abgrenzung
- Rolle im Gesamtsystem: Variante `grasper: bc`, Übergabe am PRE_PLACE an M2.
- Erfolgskriterium: geometrische Griffprüfung (Spiel ≥ 0,5 mm). Abweichung quer zu den Backen = entscheidend, längs = unkritischer.
  Maße: 44,8 mm Öffnung, 39,9 mm Objekt.
- Quellen: `Requierments/requierments.md`, `orchestrator/m4_grasper.py`, `Berichte/2026-11-26_Vergleich_DAgger/Auswertung.md`.

### Kap. 2 – Idee
- Tabelle mit Vor- und Nachteilen gegenüber dem klassischen Weg M1 + M2.
  - Vorteile: keine Kalibrierkette, Korrektur aus dem Bild.
  - Nachteile: Licht, Weißabgleich und Kameralage müssen bleiben, wie sie gelernt wurden; Datenaufwand.
- BC und Verteilungsverschiebung → Noise Injection (DART) und DAgger; Diffusion Policy, Action Chunking, LeRobot.
  Kurz halten und auf die Grundlagen der Gruppenarbeit verweisen.
- Ziel neben dem Greifen: eine wiederverwendbare Pipeline für das IKR (Aufnahme → Training → Fahren → Vergleich).
- Quellen: `../Ausfuehrlich/kapitel/02_grundlagen.tex`, `../m4.bib`, `plan/10_praesentation_konzept.md` (6.2).

### Kap. 3 – Umsetzung
- Beobachtung/Aktion: 2 Bilder 240 × 320 + 14 Zustandswerte → 16 Takte Gelenk-Sollwinkel + Greifer, 8 werden gefahren.
- **Entscheidung Planer statt Teleoperation** mit Begründung: reproduzierbar, ruhige, ideale Bahnen, automatisierbar.
- Rauschen kartesisch statt im Gelenkraum, Faktor je Episode, Rauschtrichter bis vor den Greifpunkt.
  **Hier die Lehre anlegen:** Unten gibt es kein Rauschen, also auch keine Korrektur-Labels. Vorstudie zum Nutzen des Rauschens.
- Kollisionsprüfung und Neuziehen, Objektlagen, Gültigkeit einer Episode, Export LeRobot.
- Kameras: Daheng VEN-161.
  - Handgelenk: 3,6 mm F8.0 (**nicht** Fisheye).
  - Szene: Objektiv **liefert der Anwender**.
  - Keine Rektifizierung, Beleg: Kameraempfindlichkeit.
- Training: Rezept (Batch 128, lr 1e-4, 10 000 Schritte), Hardware und Dauer, fester Val-Split.
- Ausführung: asynchrone Vorhersage, neuer Block alle 2 Takte, Mittel der überlappenden Blöcke, Tiefpass.
- Sicherheit: Prüfung vor dem Senden, Geofence/Tischmodell, ServoGuard, Schleppfehler, Freigabe, Stopp.
- Quellen: `../Ausfuehrlich/kapitel/05–08`, `Dokumentation/Training-und-Inferenz.md`, `Berichte/2026-09-16_Rauschstudie.pdf`,
  `Berichte/2026-11-16_Kameraempfindlichkeit_var_C2/`.

### Kap. 4 – Simulation → VM → Anlage
- Eigene kinematische Simulation → Neura-VM → Anlage, mit dem jeweiligen Prüfzweck.
- Grenzen der VM:
  - Bilder reagieren nicht auf den Arm (Replay).
  - Zustand kommt mit 50 Hz.
  - `move_trajectory` fehlt.
  - Tool-Versatz.
  - Paralleles Training verfälscht die Laufzeit.
- Folgerung: Die VM taugt für Vergleiche und Sicherheitsprüfung, nicht für absolute Genauigkeit.
- Quellen: `../Ausfuehrlich/kapitel/04_architektur.tex`, `Berichte/2026-11-13_VM-Replay_Daten-2026-11-11.pdf`, Drehbias §7.

### Kap. 5 – Problem 1: Zittern und Nachlauf
- Befund: Zittern an der Anlage bei 7–8 Hz, in der VM nicht sichtbar.
- Messkette: RPC-Latenz, Trajektorienpuffer, Servo-Timing und -Strom, Handy-Beschleunigung an Gelenk 5.
- Ursache und Varianten (`move_trajectory`, `servo_j`, Override).
- Entscheidung **`servo_j` linear, 60 Hz, Override 0,5**:
  - Override 1 zittert.
  - 0,5 hat einen konstanten Verzug von ~0,09 s.
  - 0,2 hat in der VM einen wachsenden Verzug.
- **Warum 15 Hz Policy / 60 Hz Sollwerte:** Die Rechenzeit der Policy begrenzt die Taktrate. Die Steuerung braucht dichte Sollwerte, deshalb wird dazwischen interpoliert.
- **Warum Nachlauf schadet:** Die Labels passen dann nicht mehr zu dem, was die Bilder zeigen.
- Quellen: `Dokumentation/Zittern-an-der-Anlage.md`, `Labortag-Messplan-Zittern.md`, `Taktzeit-und-RPC-Latenz.md`,
  `Berichte/2026-10-16_Labortag-Uebersicht.md`, `2026-10-19_Labortag-Uebersicht.md`, Servo-Strom- und Puffer-JSONs,
  Zittern-Excel in `_Abgleich_2026-12-02/F_Laptop_OneDrive/20_Dokumentation/Zittern/`.

### Kap. 6 – Problem 2: Datensatz 1 bis C2/C3
- Checkpoint 09.11.:
  - In der Mitte gut, am Rand x > 0,5 m Fehlgriffe.
  - Der Offline-Verlust sagt wenig voraus, weil nah am Ziel der Zustand das Ziel verrät.
- VM-Replay 11.11.: Abtauchen unter den Tisch nach der Greifpause, mehrdeutiger Zustand.
- **Kurzer Absatz Exportvarianten** (keine eigene Versuchsreihe). Ergebnis: Episode endet kurz nach dem Griff, Transport geplant → C2. Das ist **Lehre Teil 1**.
- Anlagentest C2: bis 30 mm über PICK 2–6 mm, der Versatz entsteht im **letzten Abstieg**. Das ist der erste Hinweis auf die fehlenden Korrekturen unten.
- Drehbias: Ein Teil der Demos mit 0–90° ist um 180° gedreht, der Greifer ist symmetrisch, das Bild also mehrdeutig.
  Gegenmaßnahmen C3 (gewichtet) und C3a (ausgedünnt). Ergebnis offline, in der VM und an der Anlage.
- Handgelenkbilder zu dunkel und verrauscht → Licht für Datensatz 2.
- Quellen: `Berichte/2026-11-10_*`, `2026-11-13_*`, `Versuchsreihe_Policy-Varianten/` (nur Ergebnis),
  `2026-11-16_Anlagentest_var_C2/`, `2026-11-17_Drehbias_C3/`.

### Kap. 7 – Problem 3: Datensatz 2, Pendeln und DAgger
- Neue Standards mit jeweils einer Begründung:
  - Licht (Kameralicht)
  - Tempo 0,02 m/s (**Annahme**, siehe §3)
  - nur bis zum Griff
  - Drehversatz geglättet, Plus/Minus-Ausgleich über die Lagenwahl
- G gegen G2, G3/G4 (ohne Effekt), Lernkurve 50/75/100 %: Mehr Daten helfen, sind aber nicht die Lösung.
- Pendeln:
  - Ruckeln innerhalb eines Blocks und zwischen den Blöcken.
  - Tiefpass `gesendet = a · Ziel + (1 − a) · gesendet_vorher`.
  - Ruckeln 3,22 → ~1,45 (a = 0,5) → ~1,0–1,2 mm (a = 0,25), der Preis ist Nachlauf.
- DAgger:
  - Ablauf: Policy fährt, der Experte übernimmt, die Labels liegen auf der Idealbahn.
  - 23.11. mit Übernahme ~19 mm über PICK, eingeflossen in G2b: G2 → G2b streng 3/15 → 10/15. Achtung, das sind zwei
    Änderungen zugleich (+180 Demos, +40 DAgger). G2c gegen G2b am 30.11. zeigt: Der Gewinn kommt eher von den Demos.
  - 25.11. mit später Übernahme ~10 mm über PICK: kein Gewinn, G2-D pendelt.
  - Fest gegen gemischt (Val-Leck) und Trainingsstreuung ±3/15.
- G2c gegen G2b (30.11.): DAgger-Anteil getrennt vom Datenumfang, mit und ohne Glättung.
- **Lehre Teil 2:** Die Korrekturen fehlen unten weiterhin.
- Quellen: `Berichte/2026-11-20_Vorlaeufig_2026-11-19/` (Testprotokoll, Entscheidung, Tabelle),
  `Berichte/2026-11-26_Vergleich_DAgger/Auswertung.md`, `abbildungen_2026-11-23/`, `vergleiche/2026-11-30_*`,
  `Dokumentation/DAgger-Ablauf.md`.

### Kap. 8 – Ergebnis: Greifgenauigkeit
- Messmethode:
  - Reiter Vergleich, Rasterlagen, jede Lage je Modell einmal.
  - Lage bekannt, Probe 1 mm über dem Objekt.
  - Abweichung quer/längs, Erfolg nach Griffprüfung.
- Stufen, **nachgerechnet** (`Berichte/2026-12-02_Greifgenauigkeit_Nachrechnung/Auswertung.md`).
  Kriterien: frei = Spiel ≥ 0; streng = Spiel ≥ 0,5 mm und |längs| ≤ 5 mm. Basis: 30.11., 50 Lagen.
  - Glättung, gleiche Stelle 20 mm über der Oberkante: ohne 21 % → mit 58 % (19 Paare, klein)
  - G2c ohne DAgger: 60 % frei / 46 % streng
  - G2b mit DAgger: 66 % / 50 %. Paarweise +9/−6, also im Rauschen, kein belegter Gewinn.
  - G2b + Endabstieg senkrecht ab 10–20 mm: 84–88 % / 68–78 % (verliert ab 10–12 mm keinen Griff)
  - Nicht verwenden: 37 % (in 17 mm Höhe bewertet), 76 %, 62 %.
- Lagenabhängigkeit: Die Reihe y = −263 ist für alle Modelle schwer.
- Fehlgriffe sind meist knapp (Streuung quer 1,2 mm bei G2b): 0,5–1 mm weniger Streuung würden mehrere Fehlgriffe zu Erfolgen machen.
- **Lehre Teil 3:** Der Endabstieg ist eine Zwischenlösung.
- Optional: Vergleich mit M2, falls es Griffdaten im Ablauf gibt (`thesis/tools/out/eval_20261126*` prüfen).
- Quellen: `vergleiche/*/vergleich.csv`, `Berichte/2026-11-26_Vergleich_DAgger/`, `bc/known_pose.py`.

### Kap. 9 – Bedienoberfläche und Werkzeuge
- Reiter Aufnahme, Training, Betrieb und Vergleich; automatisierte Datenaufnahme; Touch-up der Punkte; Gruppen-GUI.
- Einbindung über `BcGrasper`: zwei Python-Umgebungen, Inferenz als Unterprozess.
- Screenshots: `thesis/figures/gui/`, sonst neu erzeugen.
- Quellen: `bc/gui/`, `../Bedienanleitung/kapitel/04_oberflaeche.tex`, `INTEGRATION.md`.

### Kap. 10 – Diskussion, Lessons Learned, Ausblick
- Bewertung der wichtigsten Entscheidungen anhand der Tabelle aus dem Anhang.
- Lessons Learned:
  - Policy + Planer.
  - Korrekturen dort, wo Genauigkeit zählt.
  - Offline-Val und VM sagen die Anlage schlecht vorher.
  - Ein Training je Variante reicht nicht für kleine Unterschiede.
- Offen:
  - Übergabe M4 → M2 im Gesamtablauf (nur in der VM getestet).
  - Genauigkeit in den letzten Millimetern.
  - Roboter bleibt im Fehler stehen, ein Reset ist nötig.
  - Override 0,5 mit dem Betreuer abstimmen.
- Ausblick:
  - DAgger gezielt unten bzw. Rauschen bis in den Endanflug.
  - Greifer mit mehr Spiel.
  - Echtzeitsteuerung (RTC).
  - Licht-Augmentierung.
  - IKR-Pipeline.
- Quellen: `Dokumentation/Offene-Punkte.md`, `../Ausfuehrlich/kapitel/11_diskussion.tex`, `12_fazit.tex`.

## 5. Offene Zuarbeit

- [ ] Objektiv der Szenenkamera (Anwender)
- [x] Prozentstufen der Greifgenauigkeit nachgerechnet (02.12., `Berichte/2026-12-02_Greifgenauigkeit_Nachrechnung/`)
- [ ] Prüfen, ob es Griffdaten von M2 für einen Vergleich gibt
- [ ] Abbildungsliste festlegen (Trichter, Zittern, Versatz C2, Glättung, Genauigkeit Stufe für Stufe, GUI)
