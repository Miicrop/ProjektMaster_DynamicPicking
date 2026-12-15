"""Zwei Ansichten der M4-Oberflaeche als Bild, ohne Steuerung (nur Daten auf der Platte).

    C:\\Enviroments\\bc_env\\Scripts\\python.exe skripte/gui_ansichten.py

* abbildungen/gui_raster.png:    Reiter Vergleich, Draufsicht mit dem Lagenraster einer
  echten Versuchsreihe (vergleiche/2026-11-30_12-36-44) und der Trainingsabdeckung von G2b.
* abbildungen/gui_abdeckung.png: Reiter Aufnahme, Tischabdeckung des ersten Datensatzes
  (data_vm/2026-11-02, -03, -09) mit Lagen und Drehabschnitten.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
ABGABE = Path(__file__).resolve().parents[1]
M4 = ABGABE.parents[2]
sys.path.insert(0, str(M4))
os.chdir(M4)

import numpy as np  # noqa: E402
from PySide6.QtGui import QColor, QFont, QPalette  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from bc.gui import coverage_map, operation, pick_view, vergleich  # noqa: E402
from bc.table import yaw_deg  # noqa: E402

VERGLEICH = M4 / "vergleiche" / "2026-11-30_12-36-44"
MODELL = "G2b_580_dagger_nur_griff"
DATENSATZ1 = [M4 / "data_vm" / d for d in ("2026-11-02", "2026-11-03", "2026-11-09")]


def weiss(widget):
    pal = widget.palette()
    pal.setColor(QPalette.ColorRole.Window, QColor("white"))
    widget.setPalette(pal)
    widget.setAutoFillBackground(True)


def raster():
    run = json.loads((VERGLEICH / "vergleich.json").read_text(encoding="utf-8"))
    # Tischpunkte aus der juengsten Aufnahme vor der Versuchsreihe (dieselbe Anlage)
    _spots, latest = coverage_map.load_episodes([M4 / "data_vm" / "2026-11-23"])
    region = coverage_map.region_from_meta(latest[1], latest[0]) if latest else None
    table_points = region.points if region else None
    # wie der Reiter: Lage 1 ist der Ausgangs-PICK, danach die geplanten Lagen 2..n
    erste = next(r for r in run["fahrten"] if r["lage"] == 1 and r.get("pick_x_mm") is not None)
    plan_xy = [((erste["pick_x_mm"] / 1e3, erste["pick_y_mm"] / 1e3), erste.get("pick_drehung_grad"))]
    plan_xy += [((p[0], p[1]), yaw_deg(np.asarray(p, dtype=float)))
                for p in run["geplante_lagen"]]
    info = operation._read_json(operation.policy_dir(M4 / "checkpoints" / MODELL)
                                / operation.POLICY_MARKER)
    train = vergleich.training_xy(info)
    training = {MODELL: train}
    rows = run["fahrten"]
    state = pick_view.PickState(table_points or {})
    state.lagen = vergleich.lagen_view(rows, plan_xy, None, training)
    state.training_xy = [tuple(p) for p in train] if train is not None else []
    state.heat = vergleich.heat_grid(train)
    view = pick_view.PickView()
    weiss(view)
    view.set_state(state)
    view.resize(540, 560)
    ziel = ABGABE / "abbildungen" / "gui_raster.png"
    view.grab().save(str(ziel))
    erledigt = sum(1 for lage in state.lagen if lage["status"] != "geplant")
    print("gespeichert", ziel, "-", len(state.lagen), "Lagen,", erledigt, "angefahren")


def abdeckung():
    spots, latest = coverage_map.load_episodes(DATENSATZ1)
    region = coverage_map.region_from_meta(latest[1], latest[0]) if latest else None
    snap = coverage_map.build_snapshot(region, spots)
    view = coverage_map.CoverageMap()
    weiss(view)
    view.set_snapshot(snap)
    view.resize(1000, 640)
    ziel = ABGABE / "abbildungen" / "gui_abdeckung.png"
    view.grab().save(str(ziel))
    print("gespeichert", ziel, "-", snap.summary() if snap else "kein Bereich")


qapp = QApplication(sys.argv)
qapp.setStyle("Fusion")
qapp.setFont(QFont("Segoe UI", 10))
raster()
abdeckung()
