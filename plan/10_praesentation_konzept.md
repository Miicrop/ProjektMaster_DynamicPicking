# 10 – Abschlusspräsentation: Konzept

**Stand:** 2026-11-28 – Akt 6 (M4) neu gegliedert (6.1–6.15, Entwurf 3 mit Jeremy), Gerüst in [`presentation/abschluss/`](../presentation/abschluss/README.md).
**Vorlage:** Masterarbeits-Präsentation „Das Zerlegeschema wird lebendig“ (`Masterarbeit_Neu/presentation/abschluss`, Konzept dort in `plan/11-praesentation-konzept.md`). Engine, Bausteine und Werkzeuge sind von dort übernommen.

> **Wiedereinstieg** (Aufgaben: [06_offen.md](06_offen.md) Abschnitt 9, Verlauf: [07_erledigt.md](07_erledigt.md))
>
> - **Neues Finale, 2.5 gestrichen (30.11.):** 2.5 „Das alte Bild“ raus. 7.2 Finale neu: Figuren und Würfel verschwinden, an der Kante zum Publikum wächst ein Griff, LARA hebt das Spielfeld ab und hält es senkrecht vor die Zuschauerkamera – Rückseite „Noch Fragen?“ (`BOARD` in `cell.js`, Kollisionsprüfung: ≥ 118 mm zum Arm, ≥ 70 mm über dem Tisch). Das alte Finale mit dem Schild bleibt als 7.3 ausgeblendet (`HIDDEN`), jetzt ohne Schlechtfall; Teil B kommt nach dem Ausblick nicht mehr zurück.
> - **Akt 7 gekürzt (30.11.):** 7.1 Drei Labortage, 7.2 Was der Aufbau uns gelehrt hat, 7.3 Bilanz 26.11. und 7.4 Mögliche Verbesserungen gestrichen (Code mit entfernt). Akt 7 heißt jetzt „Ausblick“: 7.1 Ausblick (vorher 7.5), 7.2 Finale (vorher 7.6). Auf 6.16 folgt direkt der Ausblick, der Hinweis „Weiter in Akt 7 …“ auf 6.16 ist weg.
> - **4.8 gestrichen (29.11., Joshua):** „Am Aufbau (M2)“ wieder raus – der gedrehte Griff war von Anfang an so geplant, kein Befund vom Aufbau. Akt 4 endet mit 4.7, danach 5.1. Verweise in 4.3/4.4 angepasst, in 7.2 zeigen die M2-Zeilen wieder auf „–“.
> - **Korrekturen Akt 4 (29.11., Joshua):** keine Datumsangaben auf den Folien; 4.3 rz-Herleitung auf zwei Zeilen gekürzt; 4.4 „Startwert wählen“ statt „raten“, Notiz unter der Formel ersetzt durch „Warum in Schritten?“; 4.6 Label „Software-Grenzen [mm]“ höher, näher gezoomt, STOPP-Text raus (Folge des Fehlers statt dessen); 4.7 näher gezoomt; Verweis in 4.2 auf A.9 statt 6.6 (Akt 6 neu nummeriert).
> - **Umbau Akt 4 (28.11., Joshua):** 4.2 „Ein Programm statt zwei“ (Python statt Herstellersprache) und 4.4 „Inverse Kinematik“ neu, 4.7 = Simulator + Einrichten, 4.8 „Am Aufbau (M2)“ mit Achse 6 und Ablegen wieder drin. Bitte im Team durchsehen.
> - **Stand:** 44 von 45 Szenen gebaut, offen ist nur 7.2 (Messwerte). Akt 6 (M4) ist ein Entwurf aus
>   Jeremys Doku, den er prüft.
> - Die Szenenliste in `src/storyboard.js` ist die maßgebliche Fassung. Änderungen an der Dramaturgie
>   dort **und** hier eintragen.
> - **Welten:**
>   - `cell.js` + `kit/lara.js`: Zelle, Zyklus, Greifsequenz, Grenzen, M4 (6.5, 6.15), Finale mit Schild „Noch Fragen?“ (7.5) und Ausblick-Spielfeld (7.4).
>   - `arch.js`: Akt 2 und 6.1.
>   - `vision.js`: Akt 3.
>   - `inspect.js`: Akt 5, mit Detailblättern unter dem Foto.
>   - `sheets.js`: 1.5, 1.6, 2.4, 4.7, 6.4, 6.7, 6.9, 6.10, 7.1, 7.3 und der Anhang (Takt & Sicherheit jetzt A.9).
> - **Daten:** `build_data.py` exportiert Config, M1/M3-Ergebnisse auf den Testbildern, Zwischenbilder
>   (`m3.trace`, `m3.notches`), `robot_check` gegen den Simulator (`m2.check`) und die Posen vom
>   Labortag aus Commit 1f5cdc1 (`data.lab`). Der GUI-Screenshot entsteht mit `tools/gui_shot.py`
>   (Qt offscreen).
> - **M4-Daten** (`data.m4`): CLEAR_FOV, PICK, PRE_PLACE samt Gelenkwinkeln aus
>   `m4_behavior_cloning/sequences/points_anlage_2026-10-26.json` (TCP im Basis-KS). Die Bahn folgt
>   `pick_to_station.json`. Die 10 Rauschbahnen kommen aus Jeremys `bc/noise.py` (Streuung 15 mm,
>   Trichter, fester Seed). In `build_data.py` stehen fest, jeweils mit Quellenangabe:
>   - die Zitterwerte für 6.6 (seine Doku 13.–19.10.),
>   - die Kennzahlen des Sim-Durchstichs für 6.5 (`Berichte/2026-09-17_Durchstich_Policy.pdf`),
>   - die Taktwerte für 6.7 (Labortag 16.10.).
>
>   Die Policy-Parameter für 6.4 kommen aus `bc/config.py`. Die Rollout-Abbildung stammt aus
>   `thesis/figures/m4/` und ist unten beschnitten.
>   Die IK in der Zelle startet in jedem Takt von den echten Gelenkwinkeln aus. J6 der URDF ist dabei um +90°
>   gegenüber der Steuerung gedreht. Die FK der echten Winkel trifft die gespeicherte Pose auf 8,5 mm.
>   CLEAR_FOV liegt nahe der J1-Singularität, deshalb fährt die Zelle wie `pick_to_station` per PTP zum Anflug
>   150 mm über PICK. Erst ab dort folgt die 15-Hz-Bahn. Die Ladekontrolle warnt bei Gelenksprüngen über 10°
>   und bei mehr als 15° Abstand zur Stellung der Anlage.
> - **Akt 6 in der Zelle:** Teil B verschwindet beim Betreten von 6.5 und kommt erst in 7.5 zurück. Der
>   Schattenroboter aus 4.6 blendet aus. Die Rückfahrt über Teil B läuft zu Beginn von 7.4 (`m4back`), damit
>   der Arm in 6.15 die Prüfung nicht verdeckt.
> - **LARA** stammt aus der URDF (`public/urdf/lara5.urdf`, Kinematik aus den Gelenken). Die Home-Pose
>   ergibt Flansch-z 434,5 mm wie im Roboter-Backup. Alle Stationsposen sind erreichbar, und der
>   Greifwinkel folgt derselben Formel wie `m2_robot_control.robot.as_target`.
> - **Kontrollen beim Laden:** Jede Zielpose muss erreicht werden, und das Schild hält ≥ 20 mm Abstand
>   zu Arm und Tisch. Sonst kommt eine Warnung in der Konsole (`tools/shoot.mjs` meldet sie).
> - **Achtung:** Das Log vom 05.10. stammt aus der Neura-VM. Vom Labortag liegt kein Log im Repo.

## Rahmen

Projektabschluss an der HS Kempten. **Alle vier tragen vor**, je Akt ein Sprecher. Dauer noch offen. Es gibt **nur eine Fassung**; die Kürzungskandidaten (k) werden bei Bedarf im Storyboard gestrichen. Akt 6 (M4) ist aus Jeremys Doku gebaut, er prüft ihn.

## Gestaltung (Übertragung der Vorlage)

| Merkmal | Referenz | Übertragung |
|---|---|---|
| Leitidee | „Das Zerlegeschema wird lebendig“: eine technische Zeichnung, die sich selbst zeichnet | „Die Zelle zeichnet sich selbst“: Aufstellungsplan der Roboterzelle wird lebendig |
| Look | Papier `#F4F1EA`, Millimeterraster, Papierkorn, Tusche-Kanten aus Normalen/Tiefe, weiche Schatten | identisch (`engine/stage.js`) |
| Grundverb | Linie zeichnet sich, dann füllt sich die Fläche | identisch (`kit/ink.js` `InkLine`) |
| Übergang | Schnittlinie ✂ teilt das Blatt | identisch, inhaltlich passend zu „Prüfen/Schneiden“ weniger stark → zusätzlich **Blitz** (Kameraaufnahme) als zweiter Übergang, existiert schon in `stage.js` |
| Annotation | Positionsnummern im Kreis, Maßlinien, Schriftfeld unten rechts | Positionsnummern = Komponenten (Roboter, Kameras, Ablagen), Maßlinien = echte mm aus `system.yaml` |
| Farbe = Information | Graphit + Papier, Farbe nur für Teilstücke, Signalrot für Fehler | Farbe nur für das **Bauteil** (Lila, wie der echte Druck), je Modul ein gedämpfter Akzent (M1/M2/M3/M4), Signalrot `#D64933` = Schlechtteil/Fehler/STOPP, Prüfgrün nur für „GUT“-Stempel |
| Schrift | Space Grotesk / IBM Plex Sans / IBM Plex Mono, offline | identisch |
| Navigation | `Akt.Szene`, Schritte mit deterministischem Endzustand, Sprung, Übersicht `O`, `B`, Vollbild | identisch (`engine/nav.js`, `hud.js`) |
| Profil-Schalter | Professor ↔ Unternehmen | entfällt – eine Fassung (21.10.) |
| HUD-Schriftfeld | Titel, Szene, Akt, FF-Badge | FF-Badge → **Sprecher** (Name der vortragenden Person je Akt) |
| Prinzipien | 3–4 Hero-Momente, ruhige 2D-Blätter für Dichtes, immer am gleichen Beispielbild, Ehrlichkeit als Stilmittel | **immer dasselbe Bauteil „69420“** als Protagonist; offene Punkte (Greifer, Kamera live, Evaluation) offen zeigen |

## Roter Faden

Die Reise **eines** Bauteils (Seriennummer 69420) durch die Zelle: liegt irgendwo im Rahmen → Blitz der
Top-down-Kamera → echtes Foto → Pose (x, y, θ) → Koordinaten wandern Bild → Arbeitsraum → Roboter-Basis →
LARA greift → Prüfposition → Blitz der Seitenkamera → drei Prüfungen → GUT/SCHLECHT-Ablage.
Erfolgskriterium aus der Thesis als „Leitfrage“: *Läuft Erkennen, Greifen, Prüfen und Sortieren vollständig automatisch durch?*
Jeder Akt = ein Sprecher, die Zelle ist die gemeinsame Bühne (Rückfahrt in die Gesamtansicht bei jedem Sprecherwechsel).

## Storyboard (Entwurf, ~28 Szenen + Anhang; ★ = Hero, (k) = Kürzungskandidat)

**Akt 1 – Aufgabe (Sprecher: Niklas)**
- 1.1 Titel: Blatt leer, Tusche zeichnet den Aufstellungsplan (Rahmen, Marker, Prüfvorrichtung, Ablagen, Roboterfuß) aus echten mm-Werten, Schriftfeld setzt sich (Titel, 4 Namen, Datum).
- 1.2 Die Zelle: Plan extrudiert zu 3D, Positionsnummern ①–⑧ (LARA, Greifer, Kamera oben M1 (Daheng, zugleich Szene für M4), Seitenkamera M3 (USB), Handgelenkkamera M4 (Daheng, Fisheye), Rahmen + ArUco, Prüfposition, Ablagen GUT/SCHLECHT).
- 1.3 Das Bauteil: lila Quader mit Fase dreht sich, Hinweislinien auf Fase, Etikett 69420, Loch, Kerbe.
- 1.4 ★ **Ein Zyklus**: der komplette Ablauf einmal im Zeitraffer (Zustandsnamen erscheinen als Stempel IDLE → DETECT → … → SORT).
- 1.5 Erfolgskriterium + Abgrenzung (ein Teil, kein Greiferdesign, flach liegend mit 2D-Pose).
- 1.6 (k) Vorprojekt GROB in einem Blatt mit Bildern aus `thesis/figures/grob/` (freigegeben 21.10.).

**Akt 2 – Architektur & Integration (Niklas)**
- 2.1 Zustandsautomat als Tuschezeichnung, aktueller Zustand leuchtet (Rückgriff auf 1.4).
- 2.2 Schnittstellen: `ObjectPose` und `InspectionResult` fliegen als Datenkarten zwischen den Modulblöcken; die Module kennen sich nicht.
- 2.3 Interface + Mock: jeder Block hat drei Stecker (mock / replay / real), Schalter klappt um → „von Tag 1 an lauffähig“; 105 Tests als Zähler.
- 2.4 (k) GUI & Logbuch: Screenshot-Karte der GUI, Zykluslog als Papierstreifen.

**Akt 3 – M1 Objekterkennung (Felix Krawczyk)**
- 3.1 Kamera schräg seitlich an einer Stange, Sichtkegel zeichnet sich, **Blitz** → echtes Foto (`PXL_20261005_*.jpg`) liegt verzerrt auf dem Blatt. Die schräge Montage macht 3.2 zur eigentlichen Pointe.
- 3.2 ★ **Das Bild klappt gerade**: ArUco-Marker werden umkreist, die vier Ecken wandern ins Rechteck, das Foto entzerrt sich live (Mesh-Warp mit echter Homographie).
- 3.3 Segmentierung: Maske frisst den Hintergrund, Kontur zeichnet sich, `minAreaRect` als Maßzeichnung.
- 3.4 θ eindeutig: Quader dreht sich 180°, ohne Fase gleich → mit Fase eindeutig 0–360° (Rotstift-Kreis um die Fase).
- 3.5 ★ **Drei Koordinatensysteme**: Achsenkreuze Bild (px) → Arbeitsraum (mm) → Roboter-Basis (mm); der Punkt wandert durch beide Transformationen; Kalibrierung: TCP fährt die Marker an, Restfehler als Maßpfeile (Least Squares).

**Akt 4 – M2 Robotersteuerung (Joshua Junt)**
- 4.1 LARA zeichnet sich (Tusche-Look aus der URDF), Werkzeug ZimmerLWR50 mit TCP-Maß 197,5 mm.
- 4.2 Ein Programm statt zwei (Blatt): klassisch Bildverarbeitungs-PC + KRL-Programm auf der Steuerung mit eigener Schnittstelle (EKI/Feldbus) gegen unser eines Python-Programm (OpenCV, EasyOCR, PyTorch, PySide6, Orchestrator, NeuraPy); Klick: echter Ausschnitt aus `state_machine.py`, Roboter austauschbar hinter `RobotController`, Grenze Echtzeit (Verweis A.9).
- 4.3 Vom Bauteil zur Greifpose: Winkelskizze am Teil (Basis-x → Bauteilwinkel → − 67° = rz), Codekarte mit der rz-Herleitung (Bildwinkel → gespiegelt → + Kalibrierdrehung = Bauteilwinkel; rz = Home 180° + Bauteilwinkel − 67°, zurück in ±180°) `as_target()` → `to_neura()` → `compute_inverse_kinematics` → `move_joint`, PTP zur Vorpose (Zelle).
- 4.4 Inverse Kinematik (Blatt, 4 Klicks): vorwärts gegen rückwärts, wozu (M1 liefert Posen, die Motoren brauchen Winkel); LARA aus der URDF in der Seitenansicht über der Prüfung, Klick: zweite Gelenkstellung (Ellbogen unten) mit demselben TCP, 16 Lösungen; Klick: so rechnet der Löser – ein dritter Arm tastet sich von Home in 4 Iterationen an die Zielpose (Abstand/Drehung live), vier Schritte und Formel der gedämpften kleinsten Quadrate; Klick: Startwert = aktuelle Gelenke, PTP/LIN, keine Lösung → Ablehnung. Beide Stellungen rechnet `kit/lara.js` beim Laden, die Zahl 16 ist offline mit derselben Kette gezählt.
- 4.5 ★ **Die Greifsequenz**: ab der Vorpose schnell bis 20 mm → langsam → Greifer zu → LIN hoch; Geschwindigkeitsprofil als Maßband (0,10 → 0,03 m/s).
- 4.6 Sicherheit: Arbeitsraum-Quader „Software-Grenzen [mm]“ wie ein Endschalter (Pose außerhalb → Rotstift, Befehl wird nicht gesendet). Der STOPP-Knopf steht auf 4.7.
- 4.7 Roboter ohne Roboter (Blatt, 3 Klicks): GUI-Screenshot „M2 Roboter“; SIM (fake_neura_server) › VM › ECHT mit demselben Client; Klick: Verbinden, Joggen, Checkliste, Posen teachen; Klick: Vorsicht eingebaut. Der Schattenroboter in der Zelle hat seit 28.11. keine Szene mehr (Code in `cell.js` bleibt).

**Akt 5 – M3 Sichtprüfung (Niklas Tollmann)**
- 5.1 Bauteil auf der Prüfposition, Seitenkamera, **Blitz** → echtes Seitenbild (`test_img_*.jpg`).
- 5.2 Bauteil finden: echte Masken des Hero-Bilds als Papier über dem Foto (Lila per HSV → geöffnet → senkrecht geschlossen), dann Box und ROIs (Etikett, Loch, Kerbe) – jede Maske, Box und ROIs je ein eigener Klick (5 Schritte).
- 5.3 Seriennummer (Detailblatt): Etikett-ROI → EasyOCR nur Ziffern → Regex; Konfidenz auf allen vier Testbildern.
- 5.4 Loch (Detailblatt): ROI → Maske „keine helle Stirnfläche“ → Kandidaten mit Rundheit → Ellipse; Maßstab über die Bauteilhöhe, D/H auf allen Testbildern.
- 5.5 Kerbe (Detailblatt, 4 Klicks): ROI + Region → Kanten → Kandidat mit Rechteckigkeit; dann alle vier Testbilder als Raster (ROI, Region, Kanten, Kandidaten), der gewinnende Weg umrahmt.
- 5.6 ★ **Drei Prüfungen, ein Urteil**: OCR „69420“ ✓ (Regex), Loch als Maßlinie ✓, Kerbe ✓ → Stempel GUT. Dann übermalte Kerbe → Rotstift, Stempel SCHLECHT mit `reasons`.

**Akt 6 – M4 Behavior Cloning (Jeremy Zid)** – Entwurf 3 vom 28.11., mit Jeremy abgestimmt (ersetzt den Entwurf vom 01.11.)

Ablauf nach Jeremys Brainstorming: erst die Idee (anderer Ansatz, Vor- und Nachteile, Pipeline fürs IKR), dann was die Policy
macht und wie die Daten entstehen, dann alle Probleme (Jeremy entscheidet, welche kurz und welche lang werden), dann
Greifgenauigkeit vorher/nachher transparent, Stand und Ausblick. Zahlen aus `code/m4_behavior_cloning/Berichte`
(v. a. `2026-11-26_Vergleich_DAgger/Auswertung.md`, `Testprotokoll.md`) und `Dokumentation/Zittern-an-der-Anlage.md`.

- **Aufgabe**
  - 6.1 M4 übernimmt das Greifen (bleibt, Zustandsring).
  - 6.2 Warum Imitation Learning? Aufwände aus Akt 3 werden durchgestrichen; Vor- und Nachteile zur Auswahl durch Jeremy.
    Wichtiger Nachteil: Licht, Weißabgleich (Abgleich mit M1 beachten) und Kameralage müssen bleiben, wie sie gelernt wurden.
    Imitation Learning als Oberbegriff, VLA nur als Beispiel; Ziel ist eine Pipeline für weitere IKR-Projekte.
- **Idee**
  - 6.3 Was rein, was raus: zwei Kamerabilder 240 × 320 + 14 Zustandswerte → Aktionsblock über 16 Takte, 8 gefahren.
    Visualisierung: Kacheln aus den Kameras, Ghost-Spur der Vorhersage vor dem Arm. (k: mit 6.4 zusammenlegen)
  - 6.4 ★ Diffusion Policy: die vorhandene Entrausch-Animation bleibt.
  - 6.5 Demonstrationen per Planer: Fächer in der Zelle (bisher 6.2), Datensatz **G2b** (nur der aktuelle; Episodenzahl bestätigen).
  - 6.6 ★ Warum Rauschen? Ohne Rauschen 1 mm/Takt → 10 mm nach 10 Takten; mit Rauschen Ghost-Arm auf der Idealbahn,
    echter Arm versetzt, Pfeil = Korrektur-Label, Schieberegler fährt die Bahn ab.
  - 6.7 Rauschtrichter – **nicht kürzen**, aber neu als Seitenansicht (wo Rauschen ist und wo nicht, Vor-/Nachteil).
  - 6.8 DAgger als Erweiterung: trainieren → fahren → Experte übernimmt → Labels auf Idealbahn → nachtrainieren. (k: Klick in 6.13)
- **Am Aufbau**
  - 6.9 Simulation → VM → Anlage, nur kurz, MuJoCo weglassen.
  - 6.10 ★ Zittern oder Nachlauf: Ghost-Arm (Sollwert) gegen echten Arm, Regler Override 1 / 0,5 / 0,2
    (Verzug ~0,02 s / ~0,09 s konstant / VM wachsend bis 2,3 s). Labels passen bei Nachlauf nicht mehr zu den Bildern.
  - 6.11 Pendeln: schon **innerhalb** eines Chunks ruckig (2,9 mm), dazu 4,3 mm zwischen Chunks; Tiefpass aus / 0,5 / 0,25 →
    Ruckeln 3,22 / ~1,45 / ~1,0–1,2 mm, Preis ist Nachlauf. Wert 0,75: Daten noch suchen. (k: mit 6.10 zusammenlegen)
  - 6.12 Die letzten Millimeter: Trichter-Seitenansicht mit echten Griffen, Policy unter der Oberkante unsicher,
    2,45 mm Spiel je Backe (44,8 mm Öffnung, 39,9 mm Objekt).
- **Lösung / Ergebnis**
  - 6.13 Greifgenauigkeit vorher → nachher: DAgger hoch (23.11.) G2 4/15 → G2b 10/15; DAgger spät (25.11.) ohne Gewinn;
    geplanter Endabstieg ab 10–15 mm: 49–54 % → 86–88 % (auf PICK ~95 %, Erfolg + Warnung). Bericht zum Anfang ohne DAgger fehlt noch.
  - 6.14 Heatmap (Jeremys Idee): Erfolg/quer über x/y aus `fahrten.csv` (237 Fahrten), Trainingslagen als Punkte,
    Schieberegler für die Drehung (Testfahrten nur 58–145°, grobe Klassen). Effekt der Drehung erst prüfen.
  - 6.15 Stand, offen, weiter: Übergabe M4 → M2 (bisher 6.8) nur noch als geplant, im Gesamtablauf offen; Weiter: Greifer, RTC,
    Licht-Augmentierung, Arm, Objekte → 7.4.
- Takt und Sicherheit (bisher 6.7) liegt jetzt im Anhang als **A.9**.
- Umgehängt: cell 6.2 → 6.5, 6.8 → 6.15; Blätter Trichter 6.3 → 6.7, Simulation 6.5 → 6.9, Zittern 6.6 → 6.10, Takt 6.7 → A.9.
  6.7, 6.9, 6.10 und 6.15 zeigen bis zum Neubau den alten Inhalt, 6.2, 6.3, 6.6, 6.8, 6.11–6.14 sind Platzhalter.
- **Korrekturen 28.11. (Jeremy):** 6.2 als Tabelle Vor-/Nachteile gegenüber dem klassischen Ansatz plus IKR-Text; Platzhalter ohne „Spricht“.
  6.3 Überschrift neu („Von Bild und Zustand zur Bahn“, noch offen). 6.5 gebaut: Sollbahn ohne Rauschen nur bis zum Griff,
  ANFLUG/PRE_PICK/PICK gelb (`T.waypoint`), Karte mit G2b (619 Episoden statt „über 900“, das war die Summe aller Aufnahmen).
  6.6 heißt „Noise Injection“, Ghost-Arm und Schieberegler gehören dorthin, das 1-mm-Beispiel als Bild. 6.7 gebaut: Seitenansicht
  von oben nach unten aus 46 echten Episoden vom 19.11. (`data.m4.side`, `build_data.py` liest `data_vm/2026-11-19`), Punkt 5 prüft
  Jeremy. 6.8 DAgger mit Experte-übernimmt-Szene. 6.10/6.11 mit Erklärung, was Nachlauf ist und warum er schadet. 6.12 in der
  Ansicht von 6.7. 6.13: G2b 62 % (Policy bis 1 mm über dem Objekt) → 86 % (Endabstieg ab 20 mm), Quelle von Jeremy nachtragen.
  6.15 nicht mehr in der Zelle, sondern Blatt Stand/Offen/Weiter (Platzhalter); die alte Übergabefahrt ist entfernt,
  `m4back` (7.5) startet jetzt am Ende von 6.5.
- **6.6 gebaut (28.11.):** Zelle, Kamera `C.m6` nah über Teil C, Ghost-Arm (`ghost6`, ohne Tiefentest über LARA) auf der
  Sollbahn. Schritt 1: ab PRE_PICK 1 mm je Takt seitlich, nach 10 Takten 10 mm (rote Spur, Bild). Schritt 2: echte Abweichung
  von `data_vm/2026-11-19/ep_00014` (bis 25 mm im Anflug, `data.m4.side.demo`) auf die Sollbahn gelegt, roter Pfeil LARA → Ghost =
  Label. Karte unten links mit Erklärung, Schieberegler (Takt i von 48) und Abstand in mm. `m4back` (7.5) startet am Ende von 6.6.
  6.13: Zahlen aus dem Bericht (49–54 % → 86–91 %), Stempel OFFEN, Bewertung mit Jeremy prüfen.
- **Runde 3 (28.11.):** Schattenroboter aus 4.5 ist ab 6.5 weg (neuer Szenen-Hook `pre` in `engine/nav.js`, Zustand `act6`).
  6.6 zeigt die ganze Bahn ab 300 mm über PICK aus weiterer Entfernung; Drift schräg in xy ab Beginn, echte Abweichung
  x/y/z aus ep_00014. Neuer ziehbarer Regler der Navigation (`scrub: { k: Zustandsschlüssel }`, CSS `.scrub`), in 6.6 nach
  Schritt 1 und 2. 6.7: Achse = TCP-Höhe über dem Tisch (PICK 8 mm laut `pick_bis_griff.json`), Punkte 3–5 nacheinander,
  Rejection-Beispiel (grün echte Episode, rot konstruierter Rest 6 mm, durchgestrichen).
- **Runde 4 (28.11.):** 6.6 nur noch eine Fahrt (ohne Drift): Blick von vorn über den Tisch auf LARA (Stange links),
  Abweichung von ep_00014 im Bild 4-fach überzeichnet, grüner Label-Pfeil, Regler nach dem Schritt. Akt 6 spielt die
  Bahn doppelt so schnell ab (`M4_SPEED`), IK je Takt wieder vom PICK-Gelenkwinkel aus (Ghost und LARA im selben Zweig).
  6.2 als Tabelle (sheetIL), 6.3 mit echtem Beobachtungspaar aus ep_00014, Takt 40 (sheetObs, `data.m4.side.obs`,
  Bilder `public/img/m4/obs_*.jpg`).
- **Runde 5 (28.11.):** 6.3 und 6.4 getauscht: erst Diffusion Policy (Schema), dann „Von Bild und Zustand zur Bahn“
  (4 Schritte, beginnt mit den Kästchen aus 6.3 an derselben Stelle, dann echte Daten, Aktionsblock mit beschrifteten
  Achsen: Höhe der TCP-Sollpose relativ zu jetzt über die Zeit). 6.5 nur noch ein Schritt ohne Fahrt (Punkte und Karte links,
  Kamera wie 6.6). 6.6 wieder in Echtzeit (`M4_SPEED = 1`), Fahrt startet nach der Kamerafahrt.
- **Runde 6 (28.11.):** 6.3 endet mit „Was steckt in den Kästchen?“; 6.4 morpht die Kästchen aus 6.3 (gleiche Lage) um die
  echten Daten, Pfeile berühren die Kästen, Aktionsblock in eigenem Kasten. Ausführung korrigiert (6.3 und 6.4): 8 von 16
  Takten nutzbar, alle 2 Takte ein neuer Block (`POLICY_REPLAN_STEPS`), je Takt Mittel der 4 überlappenden Blöcke
  (`ChunkEnsembler`, decay 0), danach Tiefpass 0,5. 6.5: Beschriftungen rechts der Punkte.
- **Runde 7 (28.11.):** 6.4 Aktionsblock zeigt jetzt die echten Labels: 6 absolute Gelenk-Sollwinkel über 16 Takte
  (relativ zur Stellung jetzt; Takt 1 schon versetzt = Korrektur zur Sollbahn), `data.m4.side.obs.chunk_joints_deg`.
  Ausführung in eigenem Kasten unter Netz und Aktionsblock. Morph-Rahmen geschlossen, Farben wie 6.3, Bilder blenden
  während der Bewegung ein. 6.5: Linien zu den Wegpunkten gelb, Kartentext einheitlich.
- **Runde 8 (28.11.):** 6.4 wieder eine Kurve: gesendet werden je Takt 6 Gelenk-Sollwinkel + Greifer, gezeigt wird die
  daraus folgende TCP-Höhe (`chunk_tcp_z_mm`, ideale Pose t+1 … t+16 relativ zum gefahrenen TCP jetzt). Bilder ohne eigene
  Karte, nur ein farbiger Rahmen. 6.5: Beschriftungen höher, Linien zu den Punkten gut sichtbar.
- **Runde 9 (28.11.) – neue Reihenfolge am Aufbau** (Jeremys Ablauf): 6.8 Zittern oder Nachlauf (erstes Problem, betraf die
  Aufnahme) → 6.9 Simulation → VM → Anlage (Policy folgt an der Anlage schlechter, vor allem kurz vor dem Griff) →
  6.10 DAgger (gebaut, Zelle: Policy versetzt bis 20 mm über PICK, Experte übernimmt; Versatz 45 mm überzeichnet) →
  6.11 Pendeln/Glättung. 6.9: Sim-Abbildung nur „Höhe über der Zeit“; Anlage C2 16.11. (602 Episoden, nicht 920; ohne
  Glättung) gegen G2b 26.11. (nach DAgger, Glättung 0,5, gleiche Grafik aus den Rohdaten, `plot_g2b_versatz`).
- **Runde 10 (28.11.):** DAgger-Fahrt zwischen 6.9 Schritt 2 und dem Ergebnis: 6.9 (Sim, C2) → 6.10 DAgger → neu 6.11
  „Nach DAgger an der Anlage“ (C2 gegen G2b, Stempel OFFEN: rechts C2 mit DAgger oder G2-Fahrten). Dadurch rutschen die
  folgenden Szenen um eins: 6.12 Pendeln (gebaut: G2 am 23.11. mit Glättung aus/0,5/0,25 aus den Rollouts, `data.m4.smooth`),
  6.13 Die letzten Millimeter (gebaut: 3 echte Griffe G2b 26.11., Bezug Greifstelle, `data.m4.grasps`), 6.14 Greifgenauigkeit,
  6.15 Heatmap, 6.16 Stand. G2b lief immer mit 0,5; G2 auch ohne Glättung (23.11.).
- **Runde 11 (28.11.):** 6.13 nur noch echte Griffe von G2b **mit bekannter Lage** (Probegriff „tisch“, 25./26.11.; eine
  dritte Fahrt passte nicht zur Lage und ist ausgelassen), Maßskizze gleich mit. Gebaut: 6.14 Greifgenauigkeit (Balken DAgger
  und Endabstieg, OFFEN), 6.15 Heatmap (65 G2b-Fahrten, Trainingslagen 19.11., Regler für die Drehklasse, `data.m4.heat`),
  6.16 Stand/offen/weiter. Herkunft geprüft: 6.12 echte Anlagenfahrten G2 (`in_simulation: False`); C2 lief 16.–19.11.
  ohne Glättung, am 23.11. nur 2 Fahrten mit 0,5. Navigation: `scrubLabel` je Szene.
- **Runde 12 (28.11.):** 6.13 Teil und Backen maßstäblich statt grünem Band. 6.14 überall Prozent; Balken „auf PICK“ entfernt
  (korrigiert mit PICK); Endabstieg streng 73 % / mit Warnung 86 %, bis zum Griff 49 % (Bericht §12, hoehen_g2b.csv);
  Jeremys 62 % nicht in den Daten gefunden (nächste Werte: 66 % streng bei 5 mm, 60 % offiziell mit Warnung über alle
  G2b-Fahrten). 6.15 mit allen 237 Vergleichsfahrten aller Modelle, je Lage zusammengefasst.
- **Runde 13 (29.11.):** 6.3 nur noch 2 Schritte (endet mit „Was steckt in den Kästchen?“), 6.7 Punkt 5 „Unten fehlt die
  Korrektur – später DAgger“. 6.13 im echten Maßstab (beide Achsen gleich, Ausschnitt der letzten 60 mm). 6.11 jetzt G2 gegen
  G2b am 26.11. (gleiche 15 Lagen, beide Glättung 0,5; G2 5,5 mm / 27 %, G2b 2,2 mm / 67 %), OFFEN-Stempel entfällt.
  G2b mit Glättung 1,0 gibt es nicht.
- Versatz-Grafiken (6.9, 6.11) mit Schwelle 2,45 mm (Spiel je Seite) statt 10 mm; C2-Grafik aus den Rohdaten vom 16.11.
  neu gezeichnet (`plot_g2b_versatz(files=…)`). C2-Text: 1 von 8 Probegriffen innerhalb 2,45 mm.
- **Runde 14 (29.11.):** 6.12 nutzt Jeremys Abbildung `Berichte/abbildungen_2026-11-23/seitenansicht_vergleich_glaettung.png`
  (in drei Zeilen geschnitten: ohne Glättung groß, dann 0,5 und 0,25). 6.9 Schritt 2: C2 (16.11.) und G2 ohne Glättung
  (23.11., 17 Probegriffe, Stopp-Median 13,7 mm, 1 von 17 innerhalb 2,45 mm). 6.13 geprüft: echte Griffe an der Anlage mit
  bekannter Lage nur G2b 25.11. (2) + 1 G2-Fahrt (23.11., Glättung 0,25); 4 G2b-Griffe am 26.11. ohne bekannte Lage.
- 6.13 zeigt jetzt die 4 Griffe von G2b am 26.11. ohne bekannte Lage (`data.m4.grasps.unknown`): PICK angenommen dort, wo
  die Policy 20 mm über der Oberkante stand (27 mm über der Greifhöhe); unten Drift 2,4 / 4,0 / 4,2 / 4,9 mm.
- 6.13 nur noch der Abstand **quer** (Schließrichtung der Backen aus der Werkzeuglage beim Schließen, `bc/known_pose.jaw_axis_deg`):
  4 Griffe, quer beim Schließen 1,2 / 1,8 / 4,2 / 0,5 mm; Backen kürzer und unten geschlossen, ±2,45 mm gestrichelt neben PICK.
- 6.13 jetzt alle Fahrten bis unter die Oberkante ohne geplanten Endabstieg (`args.endabstieg` leer; 27.11. alle mit Endabstieg):
  G2b 10 (25./26.11.), G2 1 (23.11., Glättung 0,25); G2 sonst nur Probegriffe ~20 mm über PICK. Zwei Farben je Modell.
- **Runde 15 (29.11.):** 6.8 und 6.9 ausgeblendet (`HIDDEN` in storyboard.js; Navigation überspringt, Übersicht zeigt sie
  ausgegraut, nichts gelöscht). 6.13 nur G2b (10 Fahrten). 6.12 Formel ausgeschrieben (gesendet = a · Ziel + (1 − a) · gesendet
  davor). 6.15 mit interpolierter Fläche (inverse Distanz, Gewicht = Fahrten, bis 70 mm um eine Lage).
- 6.14 rechts auf dieselben 15 Fahrten vom 26.11. wie links: bis zum Griff 67 %, senkrecht ab 12 mm 87 % (10–15 mm: 73–87 %);
  vorher stand dort der Schnitt über 24.–26.11. (49 %), am 25.11. lief G2b schlechter. 6.7 Punkt 5: DAgger unten nur geplant.
- **Runde 16 (29.11.):** 6.15 ausgeblendet (Lagenabhängigkeit als Satz in 6.14). 6.14 ohne OFFEN, Text unten: Endabstieg nur
  Zwischenlösung, Ansatz passt besser zu Greifern mit mehr Spiel. 6.16: Stand = Ansatz funktioniert/generalisiert, Offen nur
  Gesamtablauf und Genauigkeit unten. 6.7 Punkt 5: Korrekturen unten müssen nachträglich ergänzt werden, z. B. mit DAgger.
- **Runde 17 (30.11.):** Neue Vergleiche G2c (579 Demos) gegen G2b (540 + 40 DAgger) vom 30.11. Szene 6.11 = DAgger ohne
  Glättung (vergleiche/2026-11-30_12-36-44, 10 Lagen, Stopp 17 mm: G2c 3/9, G2b 4/10, KAUM UNTERSCHIED); neue 6.13 =
  DAgger mit Glättung 0,5 (vergleiche/2026-11-30_11-12-30, 50 Lagen: G2c 30/50, G2b 33/50). Alte 6.13–6.16 jetzt 6.14–6.17
  (6.16 Heatmap weiter ausgeblendet). 6.15 Genauigkeit Stufe für Stufe: ohne Glättung G2b+G2c 37 % (7/19; mehr ungeglättete Fahrten gibt es nicht) → Glättung 60 % → DAgger 66 % → Endabstieg
  kurz vor dem Objekt 76 % / ab 20 mm 86 % (nachgerechnet aus TCP-Bahnen, `export_v30`). Ehrlich vermerkt: auf denselben
  10 Lagen bringt die Glättung keine Griffe mehr (3 von 10), nur keine Ausreißer. Kameradaten in 6.3/6.4 einheitlich nur VEN-161, 1440 × 1080 (Objektiv der Kamera oben nicht dokumentiert,
  Kalibrierung schätzt f ≈ 1337 px ≈ 4,6 mm). 6.17 Offen: Ablauf robuster (Roboter bleibt im Fehler stehen, Reset nötig).
- Mit 15 Szenen zu lang: Kürzungskandidaten 6.3+6.4, 6.8 in 6.13, 6.10+6.11 → etwa 12.
- Die Szene „Zwei Python-Welten“ ist verworfen (01.11.), weil sie für die Zuschauer keine Rolle spielt.

**Akt 7 – Ergebnis & Ausblick (alle)**
> **Umbau 26.11. – Muster je Modulakt** (maßgeblich ist `src/storyboard.js`, Stand vorher: Commit 055e18b).
> Vortrag in einer Vorlesung vor Masterstudierenden (Automatisierung/Robotik), danach Live-Vorführung am
> Roboter. Jeder Modulakt folgt demselben Muster **Aufgabe → Idee → Am Aufbau → Lösung**. 1.7 führt es ein,
> das Schriftfeld zeigt die aktuelle Phase (Feld `phase` je Szene, als Liste je Schritt). Rotstift = was am
> Aufbau schiefging, Grün = was daraus wurde.
>
> | Akt | Aufgabe | Idee | Am Aufbau | Lösung |
> |---|---|---|---|---|
> | 2 | 2.1 | 2.2–2.4 | 2.5 Das alte Bild (Kamerapuffer) | 2.5 Schritt 2 |
> | 3 M1 | 3.1 | 3.2–3.5 | 3.6 Parallaxe, 3.7 Probleme im Arbeitsraum, 3.8 Belichtung | Schritt 2 in 3.6–3.8 (Bilanz M1) |
> | 4 M2 | 4.1 | 4.2–4.7 (28.11.: 4.2 Python, 4.4 IK neu; Simulator und Einrichten in 4.7 zusammengelegt) | – (4.8 am 27.11. und erneut am 29.11. gestrichen) | – |
> | 5 M3 | 5.1 | 5.2–5.6 | 5.7 Die echte Kamera, 5.8 Loch zu klein | 5.9 Kreis-Fit |
> | 6 M4 | 6.1, 6.2 | 6.3–6.8 | 6.9–6.12 | 6.10/6.11 Schritt 2, 6.13–6.15 |
>
> Akt 7: 7.1 Drei Labortage (Zeitleiste, nicht maßstäblich), 7.2 Was der Aufbau uns gelehrt hat (alle zehn
> Fälle als Tabelle), 7.3 Bilanz 26.11., 7.4 Mögliche Verbesserungen (Sauggreifer u. a.), 7.5 Ausblick, 7.6 Finale („Noch Fragen?“ bleibt).
> Die alten Labortagsblätter liegen im Anhang (A.5 06.10. ohne den Vergleich Skizze ↔ geteacht, A.6 12.11.,
> A.7 Messwerte 12.11., A.8 26.11.). Die neuen Blätter stehen in `src/worlds/aufbau.js`.
> Kleine Fehler sind je Modul auf einem Blatt zusammengefasst (3.8, 5.7); 4.8 ist gestrichen (27.11., erneut 29.11.).

> **Stand 26.11. (vor dem Umbau, überholt):** Akt 7 hatte acht Szenen, maßgeblich ist `src/storyboard.js`: 7.1 Labortag 06.10., 7.2 Labortag 12.11., 7.3 Messwerte 12.11., **7.4 Labortag 26.11.** (Dauerbetrieb, GUI-Screenshot, Fehlerfälle → neue Prüfungen), **7.5 Lochmessung gelöst** (Fit-Vergleich, alle Prüfbilder mit Ellipse/Kreis nachgerechnet), 7.6 Was noch fehlt, 7.7 Ausblick, 7.8 Finale. Die Liste darunter ist der ältere Entwurf.

- 7.1 Labortag 06.10.: erster vollständiger Ablauf am echten Roboter (ehrlich: noch ohne Greiferansteuerung, M1/M3 mit Testbildern).
- 7.2 Messwerte (Platzhalter, datengetrieben): Kalibrier-RMS, Zeigetest-Versatz, Zyklusdauer, Erkennungs-/Prüfquote.
- 7.3 Erledigt/offen (Stand 01.11.): erledigt sind u. a. „M4 eingebunden, Übergabe in der VM getestet“ und „Greifer öffnet/schließt“. Offen: Kameras live, Greifen im Ablauf, M4 mit Modell, Messreihen samt Vergleich M2/M4.
- 7.4 Ausblick Pflegerobotik: heute spielt ein kleiner Portalroboter mit Senioren „Mensch ärgere Dich nicht“ (gleich großer Arbeitsbereich). In der Zelle wird der Arbeitsraum zum Spielfeld, LARA spielt zwei Züge (6 → raus, 3 → Blau schlagen); Übergang zu 7.5: Spielfeld weg, Teil B zurück in den Greifer.
- 7.5 Finale: zweites Teil → SCHLECHT. „Danke.“ im Schriftfeld; Ein Klick: Die Kamera fährt in die Zuschauersicht, LARA holt das Schild rechts aus dem Halter (Schrift zur Seite), dreht es auf dem Weg nach vorn zur Kamera und hält es leicht geneigt hin: „Noch Fragen?“. Schildlage und Kamera in `SIGN` (`cell.js`), erreichbar und kollisionsfrei laut Kontrolle beim Laden.

**Anhang:** A.1 Konfiguration/Posen-Tabelle, A.2 alle Zwischenbilder M1 (13), A.3 alle Zwischenbilder M3 (14), A.4 Testübersicht.

## Umsetzung (Reihenfolge)

Ort: `presentation/abschluss/` in diesem Repo (Ordner `presentation/` ist leer).

1. **Konzeptdokument** `plan/10_praesentation_konzept.md` (Analogon zu Masterarbeit `plan/11`): Leitidee, Gestaltung, Storyboard-Tabelle, Datenquellen, offene Punkte. Link in `plan/README.md`.
2. **Gerüst kopieren** aus `Masterarbeit_Neu/presentation/abschluss`: `package.json`, `vite.config.js`, `index.html`, `serve.py`, `start.bat`, `.gitignore`, `src/engine/*`, `src/kit/{ink,sheet,tiles}.js`, `src/worlds/placeholder.js`, `tools/shoot.mjs`, `tools/shoot_all.mjs`.
   Nicht übernehmen: alle fleischspezifischen Welten, `build_data.py`, `tools/build_*`, `rind_*`.
3. **Anpassen:**
   - `src/theme.js`: Teilstückpalette → `PART` (Lila), `MODULE_COLOR` (M1–M4 gedämpft), `GOOD`; `palette(data)` entfernen.
   - `src/storyboard.js`: Akte/Szenen oben; Feld `ff` → `speaker` (Profile lang/kurz am 21.10. wieder entfernt).
   - `src/engine/hud.js`: FF-Zelle zeigt Sprecher; Profilanzeige lang/kurz. `nav.js`: Profilnamen.
   - `src/main.js`: neue `WORLDS`/`BUILT`, Datenladen auf `data.json` reduzieren, `?profil=kurz`.
4. **Datenexport** `build_data.py` (Python, nutzt das Projekt-venv `code/.venv`):
   - liest `code/config/system.yaml` (Posen, `workspace_to_robot`, Marker, Rahmenmaß, Werkzeug, Geschwindigkeiten) → `public/data/data.json`;
   - ruft `TopDownPipeline` und `InspectionPipeline` auf den Testbildern auf und exportiert Ecken, Homographie, Kontur, `minAreaRect`, θ, ROIs, OCR-Text, D/H (Wiederverwendung von `common/trace.py` für die Zwischenbilder);
   - kopiert die Zwischenbilder aus `overview/img/m1|m3` bzw. erzeugt sie neu → `public/img/`;
   - liest `code/logs/cycles_*.csv` (und später Messreihen) für Akt 7.
5. **Welten** (`src/worlds/`), in dieser Reihenfolge, weil 1 die Bühne für alle liefert:
   - `cell.js` – Aufstellungsplan + 3D-Zelle + Bauteil + Zyklus (1.1–1.5, 7.5, Rückfahrten); Layout aus `data.json`.
   - `robot.js` – stilisierter LARA mit einfacher analytischer IK (TCP nach unten: Basisdrehung + 2-Glied-Ebene + Handgelenk), Greifer, Greifsequenz (1.4, 4.1–4.6). Wird von `cell.js` eingebunden.
   - `vision.js` – Foto-Ebene mit Mesh-Warp (Homographie), Maske/Kontur, θ, Koordinatensysteme (3.1–3.5).
   - `inspect.js` – Seitenbild, ROIs, Masken, Detailblätter, drei Prüfungen, Stempel (5.1–5.6); `Stamp` aus `kit/sheet.js`.
   - `arch.js` – Zustandsautomat und Modulblöcke mit Steckern (2.1–2.3, 6.1).
   - `sheets.js` – ruhige Blätter (1.5, 1.6, 2.4, 7.1–7.4, Anhang).
   Bis eine Szene gebaut ist, erscheint sie automatisch als Entwurfsblatt → die Dramaturgie ist ab Schritt 3 komplett durchklickbar.
6. **README** in `presentation/abschluss/` (Bedienung, Entwickeln, Aufbau, Regeln – wie Referenz), Eintrag in Haupt-`README.md`.

Hinweis Koordinatensysteme: Posen in `system.yaml` sind **TCP im Roboter-Basis-KS**; M1 rechnet im Arbeitsraum-KS. Die Zelle wird im Basis-KS aufgebaut (Arbeitsraum über `workspace_to_robot` platziert), Szene 3.5 macht genau diesen Unterschied sichtbar.

## Annahmen im Bild

Aufgaben zur Präsentation stehen in [06_offen.md](06_offen.md), Abschnitt 9.

- **Kameras:** Die Übersicht hängt an einer Stange schräg seitlich (M1, Daheng VEN-161, zugleich
  Szenenkamera von M4). Dazu kommen die Seitenkamera (M3, USB) und die Handgelenkkamera
  (M4, Daheng VEN-161 Fisheye). Die Lage der Stangenkamera und der Seitenkamera ist angenommen und
  in `cell.js` leicht verschiebbar, ebenso die Maße der Ablagen und die Fase (12 mm).
- **Bauteil:** 60 × 40 × 15 mm, Loch 10 mm.
- **Arbeitstitel:** „Dynamisches Greifen und automatisierte Sichtprüfung mit einem kollaborativen Roboter“.
- **Optional:** Greifer-CAD (`docs/greifer/**/*.stp`) per FreeCAD/cadquery als glb statt Grundkörper.

## Kontrolle vor dem Vortrag

- `npm install`, `python build_data.py`, `npm run dev` → alle Szenen durchklicken (vor/zurück, Sprung `3.2` Enter, Übersicht `O`).
- `node tools/shoot_all.mjs shots` → Kontaktbogen aller Endzustände, **keine Konsolenfehler, keine externen Requests**.
- `node tools/shoot.mjs shots http://localhost:5180/ play:1.4.0:3` für die Hero-Animationen.
- Plausibilität: Zellenlayout gegen `system.yaml` und die Draufsicht der GUI (M2-Tab) vergleichen; θ/Ecken in 3.2–3.4 gegen `python -m m1_vision_topdown "m1_vision_topdown/tests/data/*.jpg"`.
- `npm run build`, `start.bat` aus `dist/` offline testen.
