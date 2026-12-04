# CLAUDE.md — Arbeitsanweisung fuer dieses Arbeitspaket

*Nicht eingecheckt (siehe `.gitignore`). Persoenliche Arbeitsgrundlage, kein
Projektdokument. Verbindlich ist `Requierments/requierments.md` — dieses
Dokument fasst nur zusammen, was beim Arbeiten staendig gebraucht wird.*

---

## 1. Rechte und Arbeitsbereich

**Aenderungen ausschliesslich in `Behavior Cloning/`.**

| Ordner | Recht |
|---|---|
| `Behavior Cloning/` (`bc/`, `apps/`, `tests/`, `tools/`, Doku) | lesen + schreiben |
| `Robot Controller/` | **nur lesen** — enthaelt `neurapy/`, unveraenderter Fremdcode von Neura |
| `Workspace Perception/`, `Automated Object Inspection/` | **nur lesen** — gehoeren dem CV-Team |
| Repo-Wurzel (`main.py`, `documentation.ipynb`, `test_imports.py`) | **nur lesen** |

Regeln, die daraus folgen:

* Wird ausserhalb etwas gebraucht (z. B. `neurapy`), wird der **Pfad von
  innen eingehaengt**, statt drueben etwas zu aendern — so geloest in
  `tools/_bootstrap.py` und `tests/_paths.py`.
* Keine Seiteneffekte in fremden Ordnern. `_bootstrap.py` setzt deshalb
  `sys.dont_write_bytecode`, sonst legt der `neurapy`-Import ein
  `__pycache__` in `Robot Controller/` an.
* Muss doch etwas ausserhalb angepasst werden: **vorher fragen**.
* Es ist ein Gruppenprojekt (`joshi99999/Dynamic_Robot_Project`, Branch
  `BehaviorCloning`). Nicht committen oder pushen, ohne dass es verlangt
  wurde.

---

## 2. Umgebung und Ausfuehrung

* **Python:** `E:\Enviroments\bc_env\python.exe` (3.12, torch cu128,
  lerobot 0.6.1, OpenCV, FFmpeg in `Library\bin`, PySide6 6.11) — Einrichtung in
  `Dokumentation/Environment-Einrichtung.md`. `ML_env` nicht mehr benutzen.
  `python` liegt nicht im PATH.
* **`neurapy` braucht auf Windows `pywin32` und `prettytable`**, sonst
  scheitert schon der Import.
* **Virtuelle Steuerung:** VirtualBox-VM `Lara5_V5`, hoert auf
  `192.168.2.13:65432` (dieselbe Adresse wie die echte Control-Box).
  Server meldet `v5.0.0-alpha.102`, der Client in `Robot Controller/neurapy`
  ist `v5.0.8` — NeuraPy warnt beim Verbinden, einzelne Funktionen der Doku
  fehlen.

```bash
python tests/run_all.py                                   # hardwarefrei, ohne pytest
python tests/run_all.py --robot=neura contract.test_robot_contract   # gegen die VM
python apps/record.py --robot neura --cameras sim --override 1.0 --sequence sequences/pick_to_station.json --episodes 2 --out data_vm
python tools/plot_episode.py "data_vm/2026-09-16/*"      # PDF nach Berichte/ (Edge headless)
python tools/check_sim_robot.py                           # VM pruefen, ohne Bewegung
python tools/check_sim_robot.py --move                    # inkl. Bewegungstests
python apps/record.py --sim --episodes 3 --out data_sim   # End-to-End-Demo
python apps/export.py --data "data_vm/2026-09-17/*" --out datasets/vm   # -> LeRobotDataset
python apps/train.py --dataset datasets/vm --out checkpoints/vm         # Diffusion Policy
python apps/infer.py --sim --checkpoint checkpoints/sim_durchstich --episodes 3
python apps/infer.py --sim --hold --steps 45              # Inferenzschleife ohne Modell
python tools/check_daheng_api.py [--open]                 # Adapter gegen gxipy (ohne/mit Kamera)
python apps/record.py --sim --cameras wrist-uvc --uvc-device 1 --episodes 2 --out data_sim/x  # Webcam-Test
python -m bc.gui [--mode systemcheck|recording|training|operation]  # Bedienoberflaeche
python tools/check_cameras.py --list                      # welche Kameras sind da? (Schluessel fuer --camera)
python apps/record.py --sim --camera wrist=sim --camera scene=uvc:1   # Plaetze frei besetzen
```

Kette und Hardware-Hinweise (anderer Trainingsrechner, 5090, Linux, offline):
`Dokumentation/Training-und-Inferenz.md`. Unter Windows kodiert lerobot Videos in
Unterprozessen -- Skripte mit Export brauchen `if __name__ == "__main__"`.

---

## 3. Sicherheitsregeln

1. **Vor jedem Bewegungsbefehl `is_robot_in_simulation()` pruefen.** Ist es
   nicht `True`, wird nicht bewegt. Die VM und die reale Anlage haengen an
   derselben IP — verwechselbar.
2. **VM-Ergebnisse sind keine Anlagenmessung.** `is_robot_in_simulation()`
   gehoert in jede Auswertung (so wie in `tools/log.txt`). Raten, Jitter,
   Latenzen, Greifer-Totzeit und das Kollisionsmodell bleiben Punkte der
   Abnahmeliste AP 0.6.
3. Werkzeuge, die nur lesen, sagen das im Docstring und bewegen nichts
   (`tools/check_ik.py` als Vorbild). Bewegung nur hinter einem Flag.
4. `stop`/`pause`/`power_off` sind ein **Software**-Stopp und ersetzen
   keinen zertifizierten Hardware-Not-Aus (AP 4.2).

---

## 4. Architektur — die verbindliche Regel

```
apps/          teach | record | train | infer | eval
bc/            Pipeline, hardwarefrei
bc/ports.py    RobotPort | CameraPort | TeleopPort | ClockPort (ABCs)
bc/adapters/   neura, sim_robot, cam_daheng, cam_uvc, cam_sim, teleop_*
```

* **`bc/*.py` importiert niemals `neurapy` oder `gxipy`** — auch nicht
  verzoegert in einer Funktion. Nur `bc/adapters/` darf das.
  `tests/test_layering.py` prueft das automatisch.
* Adapter muessen **ohne installierte SDKs importierbar** sein (Import erst
  beim Verbinden/Oeffnen).
* Zeit und Zufall sind **injizierbar**: `ClockPort` statt `time.time()`,
  feste Seeds. Sonst sind Tests weder reproduzierbar noch schneller als
  Echtzeit.
* Contract-Tests sind die Abnahmeliste der Adapter: **dieselbe Suite** gegen
  `--robot=sim` und `--robot=neura`.

---

## 5. Festlegungen, die nicht stillschweigend geaendert werden

| Was | Wert | Wo |
|---|---|---|
| Regelrate Aufzeichnung **=** Inferenz | 15 Hz | `config.CONTROL_RATE_HZ` |
| Latenzbudget zwischen Quellen | < 30 ms | `config.SYNC_MAX_SKEW_S` |
| `observation.state` | 14 = 6 Gelenke + TCP-Pos + TCP-Quat + Greifer | `dataset.py` |
| `action` | 7 = 6 **ideale** Gelenkwinkel bei t+1 (absolut) + Greifer | `dataset.py` |
| Bildgroesse | 240 x 320 RGB | `config.IMAGE_*` |
| Greifer | binaer, Totzeit 500 ms (**unverifiziert**) | `config.GRIPPER_DWELL_S` |
| Achsgrenzen | aus URDF, **unverifiziert** | `config.JOINT_LIMITS_RAD` |
| Planer-Geschwindigkeit | 0.15 / 0.05 m/s (**provisorisch**) | `config.*_SPEED_MS` |
| lerobot | **0.6.1** gepinnt, Format v3.0 | `config.LEROBOT_VERSION` |
| Policy | Diffusion, 2 Obs, Horizont 16, 8 nutzbar, DDIM 10, U-Net 256/512/1024 | `config.POLICY_*` |
| Ausfuehrung | `auto`: an der Anlage `online` (movelinear_online, Vorlauf 2, Tempo x1.3, Beschl. x1.5), VM/Sim `servo_j` -- gegen das Zittern, `Dokumentation/Zittern-an-der-Anlage.md` (**provisorisch**, Anwender-Freigabe 13.10.) | `config.EXECUTION_MODE`, `config.ONLINE_*`, `bc/execution.py` |
| servo_j-Filter | 1.0 rad/s, Ziel-Ist 0.35 rad (**provisorisch**, VM-abgeleitet) | `config.SERVO_MAX_*` |

* **Action nur im Gelenkraum** (`servo_j`). Die TCP-Pose ist reiner
  State-Kanal — zwei Action-Raeume waeren widerspruechliche Labels.
* Jede Schema-Aenderung ⇒ `config.SCHEMA_VERSION` hochzaehlen. Datensaetze
  verschiedener Versionen nie mischen.
* Rotationen **in Quaternionen** rechnen, nie in RPY: die Arbeitsposen
  liegen exakt am ±π-Umschlagpunkt (Roll ≈ Yaw ≈ −3.1416).
* Die Ausfuehrungsgeschwindigkeit wird **mitgelernt** und ist bei der
  Inferenz kein freier Parameter (AP 2.6).

**Methodik in einem Satz:** Gamepad nur zum Teachen der Wegpunkte; die
Aufzeichnung faehrt ein Skript automatisiert ab und praegt kartesisches
Rauschen auf (OU-Prozess, ±1–2 cm, Trichter-Daempfung zum Greifpunkt, per
IK in Gelenkwinkel). Label ist der **ideale** Schritt t+1, Observation der
**verrauschte** Ist-Zustand — daraus lernt die Policy Korrekturverhalten.

---

## 6. Stand VM-Abnahme und offene Punkte (2026-09-14)

Behoben (Contract-Suite gegen die VM: **11/11**, vorher 7/10):
servo_j mit drei Listen, Zeitstempel aus `clock.host_time`, Greifer in der
Simulation nur protokolliert, Sicherheitssperre im Adapter (Bewegung nur bei
`is_robot_in_simulation() == True`, sonst `allow_real`/`--real-robot`).

Neu: Ablaufdatei (`bc/sequence.py`, `sequences/`), Punkte live aus der
Controller-Datenbank, PTP-Segmente, Anker-Daempfung des Rauschens (Start,
Greiferwechsel, Ende), Rueckfahrt zwischen Episoden, Schema 2 (`next.done`,
`aux.joints_command`, kanonische Quaternionen), `tools/plot_episode.py`.

**Behoben 2026-09-15 (vom Anwender freigegeben):**

* **Rauschen geglaettet:** `noise.SmoothedOUProcess` = OU + zwei Tiefpaesse
  (`config.NOISE_SMOOTH_TAU_S = 0.25`), Amplitude und Trichter unveraendert,
  Grenzen innerhalb des Prozesses (kein Knick).
* **Rampen:** jedes Segment startet/endet im Stillstand, Sinus-Profil
  (`config.SEGMENT_RAMP_S = 0.5`, `trajectory.segment_progress`).
* VM-Wiederholung mit `PRE_PLACE` (jetzt geteacht): Folgefehler max
  0.57 -> 0.027 rad, TCP 190 -> 14 mm, Befehls-Beschleunigung
  26 -> 1.8 rad/s^2; Referenz ohne Rauschen 0.10 -> 0.022 rad.

**Ebenfalls 2026-09-15 (Anwender: Bahn noch ruckelig, Ueberschleifen gewuenscht):**

* **servo_j mit 60 Hz** (`config.SERVO_RATE_HZ`, `bc/servo.py`): Ursache des
  Rest-Ruckelns war Stop-and-go innerhalb jedes 15-Hz-Takts (VM gemessen).
  Lineare Zwischenschritte, in Recorder UND `apps/infer.py` identisch.
  Ist-Geschwindigkeits-Ripple 0.05 -> 0.023 m/s, Ist-Beschleunigung p95
  4.5 -> 2.5 rad/s^2. Neuras Beispiel sendet mit 1 kHz.
* **Ueberschleifen** (`"blend"` in der Ablaufdatei, Radius m;
  `trajectory.py` Ueberlagerung der Segmente). `sequences/pick_to_station.json`:
  5 cm an APPROACH_01/02, 4 cm an PRE_GRASP nach dem Hub (Anwender 2026-09-16:
  passt fuers Erste).
* 2026-09-16: Takt-Ueberlaeufe (3 je Episode) kamen vom Pacer-Start vor
  `activate_servo` -- behoben. Berichte als PDF in `Berichte/`, VM-Daten in
  `data_vm/<Datum>/` (gitignored), nie mehr im Scratchpad.
* State der VM aktualisiert nur mit ~50 Hz (`get_current_joint_angles`).

* **Rauschstudie 2026-09-16** (`Berichte/2026-09-16_Rauschstudie.pdf`,
  `tools/study_noise_proxy.py`): Rauschen ist noetig (ohne: 12-40 % Erfolg,
  unruhigste Policy), festes 15 mm war zu stark (Befehle 5x unruhiger als
  Idealbahn, Ist im Transit fast nie auf der Bahn). **Festgelegt: Rauschfaktor
  je Episode U(0,1)** (`config.NOISE_EPISODE_SCALE_RANGE`, `--noise-fixed` fuer
  Vergleiche), Amplituden unveraendert. Erfolgsquoten zwischen moderaten
  Einstellungen sind Seed-Rauschen -- nicht ueberinterpretieren.
* `record.py` hatte festen Seed 0 (jeder Aufruf gleiche Rauschbahnen) --
  jetzt je Aufruf gezogen und in den Metadaten.

**Offen:**

1. **Override:** Er skaliert auch den Servo-Strom zeitlich
   (`get_servo_trajectory_scaling_factor` = Override). VM 60 Hz, J1:
   Verzug 1.0 -> 20-35 ms; 0.5 -> 50-120 ms (je nach 0.1-0.5 rad/s), bleibt
   konstant; 0.2 -> 290 ms bei 0.1 rad/s, ab 0.3 rad/s WACHSEND (bis 2.3 s).
   `config.DEFAULT_OVERRIDE` ist noch 0.2 -- bewusst offen bis zur
   Sicherheitsdiskussion an der Anlage (Anwender, 2026-09-15).
2. **Kommunikations-Stocken:** In einer Referenz-Episode stand der Arm
   4 Takte still (4 Pacer-Overruns), Folgefehler 0.11 rad. Der Recorder
   verwirft so etwas bisher nicht (nur Sync-Budget).
3. `test_rectify::test_homography_recovers_marker_positions` (ArUco bei
   240x320 grenzwertig, AP 1.4).

Ausserdem: `pyproject.toml` deklariert `scipy` (unbenutzt) und nennt einen
veralteten neurapy-Pfad.

**2026-09-17: Kette bis zur Policy geschlossen (AP 3/4)**

* Anwender-Festlegungen: Objektlage = Objekt von Hand hinlegen, `PRE_GRASP`/`PICK`
  per Touch-up, Block aufzeichnen, wiederholen (`record.py --block`, Metadaten
  AP 5.2 inkl. `object_pose`). Szenenkamera wird im naechsten Labortermin
  entschieden. Override und Planer-Tempo aendern die Pipeline nicht, muessen nur
  einheitlich sein -- der Export erzwingt das, `infer.py` erzwingt denselben
  Override. Training ggf. NICHT auf der 5070 Ti (5090/andere Hardware) -- nichts
  hardwarespezifisch verdrahten.
* `bc/lerobot_io.py` + `apps/export.py` (Streaming-Kodierung, Konsistenzpruefung),
  `bc/diffusion.py` + `apps/train.py` (eigene Schleife ohne accelerate, bf16, EMA,
  Validierung in rad), `bc/policy.py` `ChunkEnsembler`, `apps/infer.py` (echte
  Policy, Start-/Endstellung, Bewertung `metrics.evaluate_rollout`),
  `servo.ServoGuard` in beiden Robot-Adaptern (auch `teach.py` jetzt interpoliert).
* Contract-Suite gegen die VM 12/12 (neu: `test_servo_guard_refuses_jump`).
* Durchstich (`Berichte/2026-09-17_Durchstich_Policy.pdf`): Sim 10/10 in Echtzeit
  (asynchron + Limiter), VM: Policy folgt bis PRE_GRASP, dann Stillstands-Deadlock
  in 5/5 Fahrten -- OFFENE Datendesign-Entscheidung (Stillstand an Zwischenpunkten).
  Checkpoints: `checkpoints/sim_durchstich_sample`, `checkpoints/vm_durchstich`
  (Vergleichslauf epsilon und alle `training_state.pt` am 2026-09-22 geloescht --
  Testlaeufe, Training spaeter vermutlich auf anderem PC). Sim-Daten in `data_sim/2026-09-17_durchstich`,
  VM-Daten in `data_vm/2026-09-17/1_...` (Ep. 2 mit 17 Pacer-Ueberlaeufen).
* Befunde, die Code geworden sind: statische Sim-Bilder (Zaehler = Uhr im Bild),
  `prediction_type="sample"` (epsilon + 10 DDIM gezackt), asynchrone Vorhersage
  (~77 ms > Takt) mit `cudnn.benchmark=False` (sonst 29 s), Ende = Stellung +
  Greifer + Mindestdauer, Greifer-Reset je Fahrt, `TargetLimiter` 0.8 rad/s vor
  dem `ServoGuard`, `clear_stop()` -> `init_program()` (Neura nimmt sonst keine
  Bewegung an), an der Anlage Rueckfrage nach Stopp.
* Werkzeuge fuer den Anlagentag (`Dokumentation/Anlagentag-Checkliste.md`):
  `run_all.py --real-robot`, `check_sim_robot.py --real-robot --overrides`,
  `check_kinematics.py` (bewegungsfrei, VM gegen Referenz 0.00 mm), `check_gripper.py`,
  `check_rectify.py`, `record/infer --cameras wrist-real`, `report_rollouts.py`.
* Nie zwei Trainings parallel neben der VM: Windows-Fehler 1455 (Commit-Limit).

**2026-09-23: Stillstand PRE_GRASP, Webcam-Test, Daheng-Check**

* Planung Anwender: zwei Labortermine. Termin 1 = Kameraanbindung + Punkte
  teachen/abfahren (Override egal), Termin 2 = finale Aufnahme (Override,
  Rektifizierung). Rektifizierung bleibt offen, bis die Kamera feststeht
  (evtl. CV-Team, evtl. wir). Aufnahme-Laptop hat KEIN CUDA: Aufnahme/Export
  gehen, Policy-Fahrt nicht (CPU 384 ms je Vorhersage, gemessen).
* **PRE_GRASP im Anflug 10 mm ueberschliffen** (`pick_to_station.json`,
  Begruendung im Docstring `bc/sequence.py`, Test
  `test_small_blend_before_lin_approach_keeps_descent_straight`). Mit den
  VM-Punkten nachgerechnet (FK-Stellvertreter aus `aux__pose_ideal`, SimRobot
  ist NICHT die LARA-5-Kinematik): Ecke 0,4 mm verfehlt, Abstieg ab 1,6 mm
  exakt auf der Achse, v_min 0,028 statt 0,001 m/s. Groessere Radien sind
  schlechter. Einziger verbleibender Halt: Greifer-Dwell an PICK.
* PICK offen: State enthaelt nur den KOMMANDIERTEN Greiferzustand. Kandidaten:
  gemessene Rueckmeldung (am Termin 1 klaeren, Schema-Aenderung), kurzer
  konstanter Dwell, Policy am Greifpunkt aufteilen (Anwender: aus denselben
  Aufnahmen per Export-Schnitt -- noch nicht gebaut).
* Kameramodus `wrist-uvc` (+ `--uvc-device`) in record/infer,
  `check_cameras.py --backend uvc`: Webcam als Wrist-Ersatz, nur Test;
  `record.py --real-robot` verweigert ihn. Webcam am Entwicklungsrechner
  9-11 fps -> Recorder verwirft korrekt (latenzbudget).
* `tools/check_daheng_api.py`: liest die gxipy-Namen aus dem Adapter-Quelltext
  und prueft sie gegen die installierte gxipy (ohne Kamera) bzw. am Geraet
  (`--open`, nur lesen). Galaxy SDK ist hier NICHT installiert.
* Git: kein git im PATH; GitHub Desktop bringt eins mit
  (`%LOCALAPPDATA%\GitHubDesktop\app-*\resources\app\git\cmd\git.exe`), war
  am 23.09. mitten im Update nicht vorhanden. Anwender committet selbst.

**2026-09-29: Bedienoberflaeche, Modus "Training" (AP 1.2 / 3)**

* **PySide6 war nie installiert** -- das GUI-Grundgeruest war bis dahin nie
  ausgefuehrt worden. Jetzt `PySide6 6.11.2` in `bc_env`, als Extra `gui`
  in `pyproject.toml` deklariert (optional: Pipeline und hardwarefreie
  Tests laufen ohne Qt).
* Zwei Fehler, die nur beim Ausfuehren auffallen, behoben:
  1. `QProcess.processEnvironment()` liefert eine **leere** Umgebung. Der
     bisherige Code schrieb hinein -- die Unterprozesse liefen also ohne
     `USERPROFILE`, und lerobot scheiterte schon beim Import ("Could not
     determine home directory"). Jetzt von
     `QProcessEnvironment.systemEnvironment()` ausgehend.
  2. `ffmpeg` liegt in `bc_env\Library\bin` und steht nur bei aktivierter
     Umgebung im `PATH`. `shutil.which` meldete "fehlt", obwohl es da ist.
     `requirements.interpreter_tool_dirs()` sieht jetzt neben dem
     Interpreter nach, `ProcessRunner` ergaenzt den Ordner im `PATH` der
     Unterprozesse.
* **Modus "Training" gebaut** (`bc/gui/training.py` Qt-frei,
  `bc/gui/tab_training.py`): Aufnahmen waehlen -> Konsistenzpruefung
  (`--check`) -> Export -> Training mit Fortschritt, Validierungsfehler in
  rad je Validierung, abbrechbar. Geraeteliste zur Laufzeit aus torch
  (nichts auf die 5070 Ti verdrahtet, AP 3.1). Fremde Datensaetze werden
  eingebunden statt kopiert; Laeufe lassen sich auf einen Stick kopieren.
* Entscheidungen: Ausfuehrung als **Unterprozess** (wie im Systemcheck) --
  ein Training laeuft Stunden, Abbrechen ist damit "Prozess beenden", und
  der Windows-Sonderfall der lerobot-Videokodierung bleibt aussen vor. In
  die Kommandozeile kommen **nur Abweichungen** von der Vorgabe; sie steht
  im Reiter zum Mitlesen und ist genau die aus der Dokumentation. Werte aus
  `bc/config.py` stehen in einer eigenen Spalte und brauchen vor dem Start
  eine Rueckfrage. Aktionsknoepfe liegen ausserhalb des Bildlaufs.
* Verifiziert: aus der GUI heraus `data_sim/2026-09-17_durchstich` geprueft,
  exportiert (50 Episoden, 5805 Frames) und 300 Schritte auf der 5070 Ti
  trainiert -- Validierung 0.0798 -> 0.0511 rad. Testartefakte geloescht.
* Tests: `tests/test_gui.py` 39 Tests (Qt-frei, ohne PySide6 lauffaehig),
  Gesamtsuite 175/176 (nur der bekannte ArUco-Fall).

**2026-09-29 (2): Kamerazuordnung, Modus "Betrieb" und "Aufnahme"**

* **Freie Kamerazuordnung statt fester Modi** (Wunsch Anwender): Jeder Platz
  (`wrist`, `scene`) laesst sich mit jedem Backend besetzen --
  `--camera NAME=BACKEND[:GERAET]` in `record.py`, `infer.py` und
  `check_cameras.py`, mehrfach angebbar, ergaenzt das bisherige
  `--cameras <modus>` (nur noch Ausgangspunkt). Neu in `bc/adapters`:
  `list_devices()` (UVC-Indizes probeweise oeffnen, Daheng ueber gxipy;
  liefert Geraete UND die Begruendung, wenn nichts da ist),
  `camera_config_for()`, `parse_camera_spec()`, `apply_camera_specs()`.
  `check_cameras.py --list` benutzt jetzt dieselbe Suche -- eine Quelle
  statt zwei, und die Schluessel ("uvc:1") sind genau die von `--camera`.
  Beim Backend-Wechsel bleiben Belichtung/ROI/Rate der Platzkonfiguration
  erhalten, nur das Geraet wird getauscht.
* **Platzhalter ("sim") steht ueberall zur Auswahl**, auch mit Hardware --
  die ganze Kette ohne Kamera durchspielen, Schema identisch (AP 0.5).
* **Voraussetzungen haengen an der Zuordnung, nicht am Modus.** Bisher
  waren `opencv` und `neurapy` im Modus Aufnahme REQUIRED -- eine Aufnahme
  gegen den SimRobot mit Platzhalterbildern braucht beides nicht, bekam
  aber ein rotes Kreuz und eine Sperre. Jetzt fragt der Reiter beim Start
  genau die Schluessel ab, die die Zuordnung wirklich braucht
  (`gui.cameras.required_backend_keys`). `cuda` im Modus Betrieb ist
  OPTIONAL statt REQUIRED geworden: eine Fahrt in der Simulation zum
  Nachsehen geht auch auf der CPU, an der Anlage nicht -- es wird
  nachgefragt statt verboten.
* **Modus "Betrieb"** (`bc/gui/operation.py` Qt-frei, `tab_operation.py`):
  Modell waehlen (auch `step_*`-Zwischenstaende), Metadaten anzeigen,
  Kameras zuordnen, Fahrt mit Fortschritt je Takt, Fahrten-Tabelle
  (Erfolg, Greifpunkt, Ende, Bahn p95, Vorhersage, Ueberlaeufe), STOPP.
  **Vorabpruefung** spiegelt, was `apps/infer.py` erzwingt (Schema, Rate,
  Kameras, Override) -- aber VORHER und ohne etwas zu oeffnen. Steht
  ausserhalb des Bildlaufs, direkt ueber den Knoepfen.
* **Modus "Aufnahme"** (`bc/gui/recording.py` Qt-frei, `tab_recording.py`):
  Zuordnung + **Vorschau** (Bild, tatsaechlich erreichte Bildrate je Quelle,
  Zeitversatz gegen das 30-ms-Budget), Ablaufdatei mit Punkten/Radien/
  Greifer, `teach.py` aus dem Reiter, Episoden/Rauschen/Override, Metadaten
  AP 5.2. An der Anlage wird auf fehlende Block-ID und Ablaufdatei
  hingewiesen, bevor gestartet wird.
* **Livebild**: Eine Kamera laesst sich nicht zweimal oeffnen -- waehrend
  der Aufnahme gehoeren sie dem Unterprozess. Deshalb Vorschau beim
  Einrichten, Zahlen waehrend der Aufnahme. Auf Wunsch schreibt
  `record.py --preview DATEI` in grossen Abstaenden ein JPEG
  (`bc/preview.py`, Voreinstellung 5 Hz), das die GUI anzeigt --
  standardmaessig AUS, weil es Zeit in der 15-Hz-Schleife kostet. Haken
  dafuer im Reiter. `EpisodeRecorder` hat dafuer einen optionalen
  `monitor`-Rueckruf je Takt; ein Fehler darin schaltet ihn ab und bricht
  die Aufnahme nie.
* **`ask()` in `record.py`/`infer.py`**: Aus der GUI laufen die Skripte mit
  geschlossenem stdin. `input()` warf dort EOFError -- unter Umstaenden
  mitten in einem Lauf, der den Roboter bewegt. Jetzt sichere Antwort
  (nicht weiterfahren) statt Traceback.
* **`widgets.find_data()`** statt `QComboBox.findData`: Fast alle Werte sind
  Pfade, und `datasets/vm` und `datasets\vm` sind derselbe Ordner, aber
  nicht derselbe String. Der frisch exportierte Datensatz wurde deshalb nie
  markiert.
* **Layout**: Reicht die Hoehe nicht, verteilt Qt den Platz nicht, sondern
  legt Widgets uebereinander (Bildflaeche und Zeile darunter lagen
  ineinander). Beide Spalten der Aufnahme liegen jetzt in einem Bildlauf,
  das Log-Andockfenster startet mit 90 statt 180 px.
* Verifiziert aus der GUI heraus: Vorschau (9,2 fps je Quelle, Versatz 0 ms),
  Aufnahme 2 Episoden mit Livebild (beide verwendbar), Policy-Fahrt
  2 Fahrten auf der 5070 Ti (2/2 Erfolg, Vorhersage ~77 ms).
* Tests: `tests/test_camera_assignment.py` (12, neu), `tests/test_gui.py`
  jetzt 87 -- alle Qt-frei. Gesamtsuite 236/237 (nur der bekannte ArUco-Fall).

**Nachtrag 2026-09-29: Ablaufdatei braucht die Control-Box**

Beim ersten Bedienen aufgefallen: Ziel stand auf "Simulation (ohne
Controller)", die Ablaufdatei war gewaehlt -- `record.py` brach ab mit
"Pflichtpunkte fehlen in der Punkte-Datenbank: ... (vorhanden: )".

Ursache: Die Wegpunkte stehen in der Datenbank der Control-Box und werden
je Episode frisch von dort geholt (`bc/sequence.py`, damit Touch-ups sofort
wirken). `SimRobot.point_names()` liefert eine eigene, LOKALE Liste, die
nur `teach.py --sim` fuellt -- gegen den SimRobot ist sie leer. Aus der
leeren Klammer war das nicht zu erraten. VM gegengeprueft (nur lesend):
`Parking, Home, Home_1, Parking_1, CLEAR_FOV, APPROACH_01, PRE_GRASP, PICK,
TEST_STATION, PRE_PLACE` -- alle Pflichtpunkte da, `APPROACH_02` ist
optional.

Behoben an beiden Stellen:

* `gui.recording.setup_problems()`: Ablauf + SimRobot ist ein blockender
  Befund im Reiter, benannt BEVOR gestartet wird, mit dem Hinweis auf
  "Ziel" bzw. Ablauf auf "keine".
* `apps/record.py`: Ist die Punkteliste leer UND der SimRobot im Spiel,
  haengt an der Fehlermeldung jetzt der Grund -- auch im Terminal.
* Ausserdem: Der Zielordner folgt jetzt dem Roboter (`data_vm/<Datum>/`
  gegen die Steuerung, `data_sim/` gegen den SimRobot, Festlegung
  2026-09-16). Vorher blieb beim Backendwechsel `data_sim` stehen, und
  VM-Laeufe waeren unter der falschen Ablage gelandet. Ein selbst
  eingetippter Pfad bleibt unangetastet.

**Nachtrag 2026-09-29 (2): Bedienbefunde des Anwenders**

* **Eine Episode je Aufruf an der Anlage.** Befund beim Bedienen, und er
  stimmt: Die Bahn endet an PRE_PLACE, der Arm haelt dort das Objekt -- und
  zu Beginn JEDER Episode sendet der Recorder den Greifer-Startzustand
  ("auf", `prev_gripper is None` in `bc/recorder.py`). Episode 2 liesse das
  Objekt an PRE_PLACE fallen und zeichnete danach einen Griff ins Leere auf.
  Mehrere Episoden je Aufruf ergeben also nur ohne physisches Objekt Sinn
  (SimRobot, VM) -- die 30-Episoden-Datensaetze der VM sind davon nicht
  betroffen. `gui.recording.episode_advice()` sagt das an der Anlage.
  **Das relativiert die Formulierung "Block aufzeichnen" vom 2026-09-17:**
  Ein Block ist an der Anlage eine Objektlage MIT EINER Episode, dann neu
  hinlegen, neu teachen, neu aufnehmen.
* **Bewertung je Episode gebaut** (AP 1.2/5.2, fehlte bisher ganz):
  `record.py --ask-label` haelt nach jeder Episode an und liest eine Zeile;
  die Oberflaeche fragt erfolgreich/fehlgeschlagen/verwerfen und antwortet
  auf stdin (`ProcessRunner.send`, `keep_stdin=True`). Verworfene Episoden
  werden markiert, nicht geloescht, und bekommen KEIN Erfolgs-Label.
  Bisher wurde jede Episode geschrieben und blieb gegen VM/Anlage
  unbewertet -- `export.py --require-success` haette dann nichts gefunden.
  Zwei Fallstricke dabei: Ein `input()`-Prompt ohne Zeilenumbruch kommt im
  zeilenweisen Mitlesen nie an (Frage jetzt als eigene Zeile), und er klebt
  an der naechsten Ausgabezeile (Prompt-Text ganz entfernt).
* **Ablauf bearbeiten ueber eine ARBEITSKOPIE** (Festlegung Anwender): Das
  Original in `sequences/` bleibt unveraendert und ist damit die
  Sicherungskopie; bearbeitet und aufgezeichnet wird
  `sequences/arbeitskopien/<name>.json` (gitignored, bleibt liegen).
  Tabelle mit Punkt/Bewegung/Radius/optional/approach/Greifer, Punktauswahl
  aus der Datenbank der Steuerung, wenn verbunden. Geprueft wird mit
  `bc.sequence.parse_sequence` -- gespeichert wird nur, was durchgeht.
* **Ein Override statt drei.** Backend-Leiste und beide Reiter haengen jetzt
  an `session.override`, alle Felder ziehen mit. Zwei verschiedene Werte
  waren immer ein Fehler (mitgelernt AP 2.6, Export und infer.py erzwingen
  Gleichheit). Der Betrieb-Reiter setzt ihn beim Modellwechsel auf den der
  Aufzeichnung.
* **Mausrad verstellt keine Felder mehr** (`widgets.block_wheel`): Dreh- und
  Auswahlfelder reagieren nur noch mit Tastaturfokus. Beim Scrollen durch
  das Bedienfeld verstellte sich sonst unbemerkt die Episodenzahl.
* Kleinigkeiten: `--object` (Objektlage in Worten) war in der GUI nicht
  erreichbar, jetzt im Metadaten-Kasten; Zielordner folgt dem Roboter;
  `plugin.detach()` entfernte bei `single_tab=True` nichts (es lief ueber
  die Modus-Reiter statt ueber das tatsaechlich Eingehaengte).
* Tests: `tests/test_gui.py` 101. Gesamtsuite 250/251 (nur ArUco).

**Nachtrag 2026-10-23: Planung vorab, Plausibilitaet, Probefahrt**

Anlage 23.10. (10 Episoden, Greifer + Kameras mit Kappe): Zeiten, Takt,
Greifer-Dwell, Frames in Ordnung. ep_00003 = PICK/PRE_GRASP vertauscht
(PRE_GRASP 49 mm UNTER PICK), leichter Crash. Zwischen Episoden 35-46 s.
Daraus (Anwender-Festlegung):

* `record.plan_all`: ideale Bahn, Rueckfahrt und ALLE verrauschten Bahnen
  EINMAL vor der ersten Bewegung (`noise.solve_ideal`, `generate_plan(...,
  joints_ideal=)`); nicht parallel zur Fahrt (gleiche Verbindung wie servo_j).
  Punkte werden zwischen Episoden nur verglichen (`sequence.same_points`) --
  Touch-up waehrend des Laufs beendet ihn. Zeile "Planung: ... s" im Log.
* `sequence.approach_problems` (immer, vor jeder Bewegung): Punkt vor einem
  `approach`-Punkt >= 10 mm darueber, <= 15 mm seitlich
  (`config.APPROACH_*`).
* `bc/probe.py`, Standard ausser SimRobot, `--ohne-probefahrt` / GUI-Haken:
  ideale Bahn zeitlich gestreckt (`config.PROBE_SPEED_FACTOR` 0.4, NICHT
  Override), Greifer offen, nicht aufgezeichnet, zurueck auf der
  Zuruecklege-Bahn; dann Freigabe "j" (Zeile `PROBEFAHRT`, GUI-Dialog,
  Standardknopf Abbrechen). GUI haelt stdin dafuer offen.
* Tests: `tests/test_probe.py` (10).

**Nachtrag 2026-10-26: Bildrate, berechnete Punkte, Teach nach dem Lauf**

* Erste Datensatzaufnahme verworfen (20-24 % ueber Budget): Wrist am USB-Hub
  23 statt 61 fps (Simulation reproduziert Anteil und Muster). Direkt am
  Laptop 61/30. Nach Platztausch in der GUI blieb die 30-fps-Begrenzung in
  der Kamera -- "nativ" setzt jetzt `AcquisitionFrameRateMode` OFF.
  Messungen: `Dokumentation/Kamera-Inbetriebnahme.md` (Bildrate).
* Bildrate je Platz: `--camera NAME=BACKEND[:GERAET][@FPS|@nativ]`
  (`adapters.split_camera_fps`/`with_fps`), GUI-Feld je Kamera.
  `CameraPort.settings()` liest zurueck (Daheng), Metadaten `camera_fps`/
  `camera_settings`; `sync.camera_rate_findings` warnt in Vorschau und
  `check_cameras.py`.
* Berechnete Punkte (`"above"`/`"dz"` in der Ablaufdatei, `sequence.py`,
  IK geseedet mit dem Bezugspunkt, `config.COMPUTED_POINT_MAX_JUMP_RAD`):
  `sequences/pick_to_station.json` (Original umgestellt 2026-10-26, PRE_GRASP heisst jetzt PRE_PICK) -- je Lage nur PICK teachen,
  PRE_PICK 50 mm, ANFLUG 100 mm darueber. Daheng beide 60 fps Vorgabe. Touch-up/Teach-Serie
  ueberspringen berechnete Zeilen.
* `record.py --nach-ende-teach` / GUI-Haken (Standard an): nach dem Lauf
  `NeuraRobot.switch_to_teach()` (RPC `switch_to_teach_mode`, an der Anlage
  UNGEPRUEFT). Automatik beim Start war schon da (`ensure_automatic`).
* Tests: `test_camera_rate.py` (6), `test_computed_points.py` (12). Suite 432/432.
* Systemcheck "Code-Stand" (`bc/gui/reload.py`): KEIN importlib.reload
  (Mischzustand im Prozess, der den Roboter bedient), sondern Anzeige
  (bc/ = Neustart noetig, apps/ tools/ = wirkt sofort, eigener Prozess) und
  Knopf `MainWindow.restart_gui` -- gesperrt, solange `busy_reason()` eines
  Reiters etwas meldet; im Plugin-Fall ohne Knopf.
* ArUco: Rektifizierung ist NICHT Teil der Aufnahme (bc/rectify.py nur in
  Werkzeugen) -- spaeter auf den Rohdaten. `record.save_reference_images`
  legt je Aufruf ein Vollbild je echter Kamera nach `<out>/referenzbilder/`
  (Metadaten `reference_images`). Suite 436/436.
* Aufnahme-Reiter umgebaut: Punkte-Liste (`bc/gui/points.py`, eine Zeile je
  Punkt: Art, Hoehe berechneter Punkte, Greifer, Status, Teachen/Touch-up/
  Anfahren; Aenderungen gehen in die Ablauftabelle und werden sofort in der
  Arbeitskopie gespeichert), Ablauftabelle + Teach-Serie unter "Ablauf im
  Detail" eingeklappt. "PICK teachen" = Teach-Modus + Serie fuer genau einen
  Punkt (`_series_single`). "Anfahren": `NeuraRobot.prepare_motion()`
  (Automatik, init_program, power_on, Stopp quittieren) + PTP ueber
  `points.approach_path` (an PICK senkrecht von oben, von PICK erst hinauf),
  STOPP = emergency_stop. Linke Spalte 740 px min. Doppelklick aufs Bild =
  Grossansicht. Metadaten Licht/Kamerapose/Objekt als Auswahl
  (`bc/gui/vocabulary.py`, `einstellungen/metadaten_auswahl.json` eingecheckt,
  gleiche Schreibweise erzwungen). Suite 440/440.
* Anlage 26.10. nachmittags: Probefahrt ok, Teach-Wechsel per RPC ok, dann
  ServoGuard-Abbruch in Episode 0 (Gelenk 1, 1,47 rad/s geplant). Der Planer
  pruefte nur IK_MAX_DELTA_Q_RAD (0,2 rad/Schritt = 3 rad/s). Jetzt
  `noise.joint_speed` + `config.PLAN_MAX_JOINT_SPEED_RADS` 0.85 in
  solve_ideal/generate_plan (Rauschsample verwerfen)/plan_put_back; Zeile
  "Gelenktempo" im Log; ServoLimitError in record.py ohne Traceback.
  Verdacht: CLEAR_FOV nahe Schulter-Singularitaet (x ~0,17 m). Suite 443/443.
* Tischreferenz (`bc/table.py`, Anwender 26.10.): ID0..4 je 1 mm ueber
  dem Tisch mittig ueber den ArUco-Markern (`"table"` in der Ablaufdatei,
  optional, fehlende Punkte = wie bisher). Ebene (lstsq), Untergrenze
  `TABLE_MIN_CLEARANCE_M` 3 mm (table_problems vor der Bewegung,
  `TableSurface` im Kollisionsmodell nur fuer den TCP -- Werkzeugkugel 6 cm
  + 3 cm Marge passt nicht zu 8 mm Greifhoehe). "Ausrichten" PICK:
  senkrecht zur Ebene, Yaw bleibt, `pick_height` (8 mm) darueber, per IK +
  Touch-up mit Sicherung; nach "PICK teachen" automatisch (Haken).
  Anfahren an Tischpunkte senkrecht von oben (50 mm), von dort erst hinauf.
  Metadaten `table`, `table_points`, `pick_over_table_m`. Suite 450/450.
* Tischpunkte heissen ID0-ID3 (wie die ArUco-Marker). Sperrzone
  `"keepout": ["IGNORE"]` (Schraube im Tisch): +-5 cm, darin TCP >= 50 mm
  ueber dem Tisch (`table.Keepout`, `keepout_problems`, `KeepoutSurface`).
  Anlage 26.10. (nur gelesen, `sequences/points_anlage_2026-10-26.json`, 33
  Punkte inkl. der anderen Gruppe): Tisch 1,12 Grad geneigt, Punkte 0,4 mm
  in der Ebene, PICK 6,0 mm ueber Tisch, ausserhalb der Sperrzone; alle
  Vorab-Pruefungen ok. Suite 452/452.
* Ablegen beim Zuruecklegen: exakt auf der Greifpose, Abstieg mit
  `PUT_BACK_APPROACH_SPEED_MS` 0,02 m/s, danach Nachgreifen zu/auf
  (`put_back.with_regrip`, `config.PUT_BACK_REGRIP`, `--ohne-nachgreifen`)
  -- Parallelgreifer zentriert das Objekt. Suite 453/453.
* Block zaehlt hoch (`recording.next_block`), wenn nach einer Aufnahme PICK
  neu gesetzt wird (Touch-up/Teachen/Ausrichten, `_block_used`). record.py
  schreibt `object_xy_m` und `object_yaw_deg` (0..180 um die Tischnormale,
  `table.yaw_deg`) aus PICK. Suite 454/454.
* Automatische Lagen (`bc/auto_layout.py`, `record.py --lagen N --drehung D
  --stopp-datei F`): nach der letzten Fahrt einer Lage wird an die naechste
  gezogene Lage abgelegt (deren Rueckfahrt-Plan = Ablegen dort), nach der
  letzten zurueck an den geteachten PICK. Ziehen: konvexe Huelle ID0-3 minus
  `AUTO_EDGE_MARGIN_M` 4 cm, ausserhalb Sperrzonen, >= `AUTO_MIN_DIST_M` 3 cm
  Abstand, Drehung +-D um die geteachte, Hoehe/Neigung wie Ausrichten;
  Pruefungen und plan_all je Lage, sonst neu ziehen (`AUTO_PLAN_TRIES`).
  Block je Lage hochgezaehlt, Metadaten `object_source`, `layout_index`,
  eigene `repeat_group` je Lage. GUI: "Fahrten je Lage", "Lagen", "Drehung
  +-", "Nach dieser Lage beenden" (Stoppdatei), "Naechster freier Block".
  Sperrzonen je Zone mit Groesse (`{"point":..., "size":...}`), "+ Sperrzone"/
  "Entfernen" in der Punkte-Liste. Kamera-Auswahl 60 fps vorgewaehlt.
  Suite 459/459.
* 27.10.: Bewertungsdialog "nicht erneut anzeigen" (restliche Episoden
  unbewertet, leere Antwort). `--nachgreifen lagenwechsel|immer|nie`
  (Standard lagenwechsel: `regrip_plan` nur beim Umlegen/Rueckkehr), GUI-Haken.
  Dauer: `gui/recording.estimate_duration_s` (config.ESTIMATE_*, gemessen
  26.10.) als Anzeige + Tooltip 1/10/50/100/150 Lagen; record.py druckt nach
  der Planung "Geschaetzte Dauer: ca. ..." aus den geplanten Bahnen.
  Suite 461/461.
* Randabstand automatischer Lagen einstellbar: `--randabstand` (m), GUI "Abstand zum
  Rand" (mm), Vorgabe `AUTO_EDGE_MARGIN_M` 4 cm. Suite 462/462. Suite 414/414 (System-Python),
  bc_env 413/414 (ArUco, OpenCV 4.13).

---

## 7. Stil

* Code und Docstrings auf **Deutsch, aber ASCII** — `ae/oe/ue/ss` statt
  Umlauten (durchgaengig so im Bestand). Markdown-Dateien duerfen Umlaute
  haben.
* Docstrings nennen das Arbeitspaket, zu dem der Code gehoert (`AP 2.4`),
  und begruenden Entscheidungen, statt nur zu beschreiben.
* Provisorische Werte tragen ein `*_VERIFIED = False` bzw. einen
  PROVISORISCH-Hinweis.
* Neue Werkzeuge nach `tools/` im Stil der vorhandenen `check_*`-Skripte:
  `import _bootstrap`, `section()`-Ueberschriften, Abnahmeliste am Ende.
