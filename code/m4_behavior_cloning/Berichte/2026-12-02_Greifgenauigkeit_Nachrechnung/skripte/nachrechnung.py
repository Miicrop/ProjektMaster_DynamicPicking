"""Greifgenauigkeit aus den Vergleichslaeufen nachrechnen (Dokument B, Kap. 8).

Je Fahrt (vergleiche/<lauf>/lage_XX/<modell>_fahrtN):
  * amtlich: gespeicherte Griffpruefung (summary.json, Pose "vorhersage"/"griff"/"stopp")
  * nachgerechnet am selben Punkt mit eigener Umsetzung (Kontrolle)
  * Endabstieg senkrecht ab h mm ueber der Objektoberkante: xy und Drehung des TCP beim
    ersten Takt unter dieser Hoehe, z auf PICK (wie bc/endabstieg.py, Modus "senkrecht")

Kriterien (Hoehe zaehlt nicht, die plant der Abstieg):
  frei   = Backen setzen nicht auf (Spiel >= 0) und liegen am Objekt
  streng = Spiel >= 0,5 mm und |laengs| <= 5 mm (wie Griffpruefung ohne Hoehenwarnung)

Aufruf (aus m4_behavior_cloning):
  E:/Enviroments/bc_env/Scripts/python.exe Berichte/2026-12-02_Greifgenauigkeit_Nachrechnung/skripte/nachrechnung.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

M4 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(M4))
from bc import config  # noqa: E402
from bc.endabstieg import tool_yaw_deg  # noqa: E402
from bc.known_pose import jaw_clearance  # noqa: E402

OUT = Path(__file__).resolve().parents[1]
HOEHEN_MM = (5, 10, 12, 15, 20, 25)
TOP = config.PROBE_OBJECT_TOP_ABOVE_PICK_M


def pruefe(pose, pick, pick_yaw, achse_grad):
    """(stufe_frei, stufe_streng, quer_mm, laengs_mm, drehung_grad, spiel_mm)."""
    phi = np.radians(achse_grad)
    across = np.array([np.cos(phi), np.sin(phi)])
    along = np.array([-np.sin(phi), np.cos(phi)])
    d = np.asarray(pose[:2]) - np.asarray(pick[:2])
    quer, laengs = float(d @ across), float(d @ along)
    dreh = float((tool_yaw_deg(pose[3:7]) - pick_yaw + 90.0) % 180.0 - 90.0)
    plus, minus = jaw_clearance(quer, laengs, dreh)
    if plus is None:
        return False, False, 1e3 * quer, 1e3 * laengs, dreh, None
    spiel = min(plus, minus)
    half = config.GRASP_JAW_CONTACT_M / 2.0
    am_objekt = abs(laengs) <= config.GRASP_OBJECT_LENGTH_M / 2.0 - half
    frei = spiel >= 0.0 and am_objekt
    streng = frei and spiel >= config.GRASP_SAFETY_M and abs(laengs) <= config.GRASP_LONG_WARN_M
    return frei, streng, 1e3 * quer, 1e3 * laengs, dreh, 1e3 * spiel


def fahrten():
    for lauf in sorted((M4 / "vergleiche").iterdir()):
        vj = lauf / "vergleich.json"
        if not vj.is_file():
            continue
        meta = json.loads(vj.read_text(encoding="utf-8"))
        for s in sorted(lauf.glob("lage_*/*_fahrt*/summary.json")):
            d = json.loads(s.read_text(encoding="utf-8"))
            if not d.get("episodes"):
                continue
            ep = d["episodes"][0]
            lage = ep.get("lage") or {}
            gc = lage.get("grasp_check") or ep.get("grasp_check")
            if not lage.get("pick"):
                continue
            if not gc:  # vor der Griffpruefung (24.11.): Backenachse aus der PICK-Drehung
                pred = (lage.get("predicted") or {}).get("pose")
                gc = {"stufe": "nicht_bewertet", "quelle": "vorhersage" if pred else "stopp",
                      "backenachse_grad": (float(lage["pick_yaw_deg"])
                                           + config.GRASP_JAW_AXIS_FROM_TOOL_X_DEG) % 180.0,
                      "quer_m": float("nan"), "laengs_m": float("nan")}
            npz = s.parent / "rollout_000.npz"
            tcp = np.load(npz)["tcp"] if npz.is_file() else None
            yield lauf.name, meta, s.parent, d, ep, lage, gc, tcp


def main():
    rows = []
    kontrolle = [0, 0]
    for lauf, meta, ordner, d, ep, lage, gc, tcp in fahrten():
        args = d["args"]
        modell = Path(args["checkpoint"]).name
        pick = np.asarray(lage["pick"], dtype=float)
        pick_yaw = float(lage["pick_yaw_deg"])
        achse = float(gc["backenachse_grad"])
        r = {"lauf": lauf, "lage": ordner.parent.name, "modell": modell,
             "glaettung": args.get("glaettung"), "probe_mm": 1e3 * float(lage.get("probe_gap_m") or 0),
             "pick_x_mm": round(1e3 * pick[0], 1), "pick_y_mm": round(1e3 * pick[1], 1),
             "amtlich": gc["stufe"], "amtlich_quelle": gc.get("quelle"),
             "stopp": str(ep.get("stop_reason", ""))[:80]}
        # Kontrolle: eigene Pruefung am amtlichen Punkt
        quelle = gc.get("quelle")
        pose = None
        if quelle == "vorhersage" and (lage.get("predicted") or {}).get("pose"):
            pose = np.asarray(lage["predicted"]["pose"], dtype=float)
        elif tcp is not None and quelle == "griff" and ep.get("grasp_step") is not None:
            pose = tcp[ep["grasp_step"]]
        elif tcp is not None:
            pose = tcp[-1]
        if pose is not None:
            fr, st, q, lg, dr, sp = pruefe(pose, pick, pick_yaw, achse)
            r.update(frei=fr, streng=st, quer_mm=round(q, 2), laengs_mm=round(lg, 2),
                     drehung_grad=round(dr, 2), spiel_mm=None if sp is None else round(sp, 2))
            kontrolle[0] += 1
            kontrolle[1] += int(abs(q - 1e3 * gc["quer_m"]) < 0.05 and abs(lg - 1e3 * gc["laengs_m"]) < 0.05)
        # Endabstieg senkrecht
        if tcp is not None and len(tcp):
            for h in HOEHEN_MM:
                z_stop = pick[2] + TOP + 1e-3 * h
                unter = np.flatnonzero(tcp[:, 2] <= z_stop)
                if unter.size:
                    p = tcp[unter[0]].copy()
                    erreicht = True
                else:
                    p = tcp[int(np.argmin(tcp[:, 2]))].copy()
                    erreicht = False
                p[2] = pick[2]
                fr, st, q, lg, dr, sp = pruefe(p, pick, pick_yaw, achse)
                r["ea%d_frei" % h] = fr
                r["ea%d_streng" % h] = st
                r["ea%d_quer" % h] = round(q, 2)
                r["ea%d_erreicht" % h] = erreicht
        rows.append(r)
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(OUT / "fahrten_nachgerechnet.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print("Kontrolle eigene Pruefung = amtlich (quer/laengs +-0,05 mm): %d von %d" % (kontrolle[1], kontrolle[0]))
    print("Fahrten: %d" % len(rows))


if __name__ == "__main__":
    main()
