# Abgleich der drei Arbeitsstände (2026-12-02)

Ziel: `E:\Projekt\ProjektMaster_DynamicPicking` (PC 5070 Ti) enthält alles aus allen drei Rechnern.

| Kürzel | Ort | Rechner |
|---|---|---|
| E | `E:\Projekt\ProjektMaster_DynamicPicking` | PC 5070 Ti (Ziel, Git-Repo) |
| G5090 | `G:\ProjektMaster_DynamicPicking-main` | Workstation 5090 (kein Git) |
| G5090_alt | `G:\...-main\ProjektMaster_DynamicPicking-main` | älterer ZIP-Stand auf der Workstation |
| F_Laptop | `F:\Personal\OneDrive\Projekt\80_Github\...` | Laptop über OneDrive |

## Vorgehen

1. `git pull` in E (35 Commits). Den lokalen Entwurf von `apps/train.py` (`--val-wie`) habe ich vorher gesichert:
   `git stash list` → „lokaler Entwurf val-wie train.py (5070ti) …“, zusätzlich als Patch unter `vor_pull_lokal_5070ti/`.
   Upstream enthält dieselbe Funktion in vollständigerer Form (mit `val_keys` in train_config.json).
2. Ich habe jede Datei aus G und F mit E verglichen (Pfad, Größe, SHA-256; bei Dateien über 64 MB über eine Stichprobe aus 16 Blöcken).
   Wenn eine Datei abweicht, prüfe ich zusätzlich, ob ihr Inhalt schon in der Git-Historie von E liegt.
3. Übernahmeregeln:
   - **fehlt in E** → kopiert (Zeitstempel bleiben erhalten).
   - **abweichend, aber in Git-Historie** → nicht kopiert (ältere Code- oder Dokumentfassung, schon im Repo enthalten).
   - **abweichend, G setzt denselben Lauf fort** → E-Stand nach `ersetzt_E_Stand/` gesichert, danach durch G ersetzt.
   - **abweichend, eigene Aufnahme** → unter neuem Namen abgelegt.
   - **rechnerlokale Einstellungen** (`einstellungen/*.local.json`) → nur hier abgelegt, E bleibt unverändert.

Details stehen in `kopierprotokoll.csv` (jede Aktion) und `vergleich_vorher.csv` / `vergleich_nachher.csv`.

## Ergebnis

Von G nach E übernommen (5730 Dateien, 36,3 GB):

- Checkpoint **var_C2** komplett (vorher fehlte er in E), inklusive `checkpoints/step_010000` und aller Rollouts vom 16., 17. und 19.11. sowie `vm_T60`.
- Rollouts für **C3_wie_C2_drehung_gewichtet** (19.11.), **G2_licht_langsam_nur_griff** (25.–27.11.) und **G2b_580_dagger_nur_griff** (25.11.–02.12.).
- Daten **data/2026-11-24_dagger**, **2026-11-25_dagger** und **2026-11-26_dagger**, dazu die Episoden 11–14 in **2026-11-17_dagger**.
- **data_vm/** 2026-11-17, 2026-11-19, 2026-11-19-2 und 2026-11-23 (in E gab es vorher kein data_vm).
- **vergleiche/** 2026-11-26_11-58-19, 2026-11-26_12-06-00, 2026-11-30_11-12-30 und 2026-11-30_12-36-44.
- **sequences/arbeitskopien/** (179 Dateien).

Durch G ersetzt (G ist die Fortsetzung desselben Laufs, der E-Stand war ein früherer Teilstand):

- `data/2026-11-17_dagger/index.json`: G hat 15 statt 11 Episoden.
- `checkpoints/G2_licht_langsam_nur_griff/policy/rollouts/2026-11-25_17-02-15/`: Die CSV in E ist ein Anfangsstück der CSV aus G. G hat 109 statt 44 Dateien.

Unter neuem Namen abgelegt:

- **`data/2026-11-23_vormittag_test35mm_G5090/`**: Vormittags-Testaufnahme vom 23.11. (Block „Test-35mm Endanflug“, 26 Episoden, 11:03–11:21 Uhr).
  In E heißt die Hauptaufnahme des Tages ebenfalls `data/2026-11-23` (180 Episoden ab 12:30 Uhr, Blöcke B01 …).
  Deshalb musste der Testlauf umbenannt werden. Die Hauptaufnahme ist unverändert.

Rechnerlokal, nur hier abgelegt: `G5090_rechnerlokal/` (aufnahme, oberflaeche und live_szene als `.local.json`).

Laptop (F, OneDrive):

- ProjektMaster: Alle 41 Dateien sind identisch in E (Checkpoints G2, G2c, G3, G4 und Berichte).
  Einzige Ausnahme ist `Testprotokoll.md`. Dort ist die Fassung in E neuer und enthält 18 Zeilen mehr.
- Altes Repo `Dynamic_Robot_Project`: Die LeRobot-Exporte `datasets/2026-10-27` und `2026-10-27_2` fehlten auf E und liegen jetzt in
  `E:\Projekt\Dynamic_Robot_Project\Behavior Cloning\datasets\`. Die Code-Abweichungen dort sind alle ältere Fassungen aus der Git-Historie.
- In `F_Laptop_OneDrive/` abgelegt:
  - die Zittern-Messungen vom 16.10. (`20_Dokumentation/Zittern/*.xlsx`)
  - `index.json` von data_vm-Tagen, deren Episodenordner auf OneDrive leer sind
  - die abweichende `CLAUDE.md` des alten Repos
- **Achtung:** In OneDrive auf diesem PC sind 10_Neura, 15_Greifer_Zimmer, 40_Bildverarbeitung, 60_QualityControl, 70_BehaviorCloning, __OLD_GROB
  und die Episodenordner unter `data_vm` nur leere Ordnergerüste. Was auf dem Laptop zusätzlich lokal liegt, ist hier nicht sichtbar.

## Zusätzlich vor dem Pull lokal auf E (nicht im Repo)

`Berichte/2026-11-20_Vorlaeufig_2026-11-19/skripte/`:

- `kette_dagger_2511_original_5070ti.sh`: das Original. Im Repo liegt nur ein Nachbau unter `kette_dagger_2511.sh`.
- `kette_dagger_2511_val_fest.sh`
- `val_fest_onedrive.ps1`

Diese Dateien sind noch nicht committet.
