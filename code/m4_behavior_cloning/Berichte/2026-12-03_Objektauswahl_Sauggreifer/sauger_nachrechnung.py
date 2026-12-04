"""Vergleichsfahrten (24.-30.11.) mit einer Sauger-Pruefung neu bewerten.

Gehoert zur Objektauswahl Sauggreifer, NICHT zum aktuellen Projekt/Abschlussbericht.
Liest nur: vergleiche/ und die Nachrechnung vom 02.12. (Funktionen fahrten/pruefe).

Annahme: Die Policy macht beim neuen Objekt denselben Lagefehler wie beim alten
Bauteil. Der Fehler wird im Objekt-KS des alten Bauteils gemessen (quer = kurze
Seite, laengs = lange Seite), das neue Objekt liegt mittig an PICK.

Sauger-Kriterien je Objekt (Sauger rund, Radius CUP_R):
  dicht        Saugerrand ganz auf der nutzbaren Flaeche (Kante minus RAND_MM)
  ueberstand   Saugerrand darf bis UEBERSTAND_MM ueber die Kante ragen (Sauger mit
               hohem Volumenstrom, saugt dauernd)
  ablegbar     dicht und Versatz je Achse <= ABLAGE_MM und Drehung <= ABLAGE_GRAD
               (Tasche mit Fase faengt das ab, Ablage geteacht)

Aufruf (aus m4_behavior_cloning):
  E:/Enviroments/bc_env/Scripts/python.exe Berichte/2026-12-03_Objektauswahl_Sauggreifer/sauger_nachrechnung.py
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
M4 = HIER.parents[1]
sys.path.insert(0, str(M4))
sys.path.insert(0, str(M4 / "Berichte" / "2026-12-02_Greifgenauigkeit_Nachrechnung" / "skripte"))
from nachrechnung import TOP, fahrten, pruefe  # noqa: E402

CUP_R = 10.0          # Sauger-Radius mm (angenommen D 20)
RAND_MM = 1.0         # nicht nutzbarer Rand (Kantenradius, Siegelnaht)
UEBERSTAND_MM = 3.0   # zulaessiger Ueberstand bei dauernd saugendem Sauger
ABLAGE_MM = 5.0
ABLAGE_GRAD = 5.0
HOEHEN_MM = (5, 12, 20)

#: name: (laenge entlang "laengs", breite entlang "quer", Drehsymmetrie Grad)
OBJEKTE = {
    "Schoko-Mini 46x46": (46.0, 46.0, 90.0),
    "Batteriezelle 60x40": (59.0, 39.9, 180.0),
}


def halb_spiel(laenge, breite, extra=0.0):
    """Erlaubter Versatz je Achse (laengs, quer) fuer den Saugermittelpunkt."""
    return (laenge / 2.0 - RAND_MM - CUP_R + extra, breite / 2.0 - RAND_MM - CUP_R + extra)


def sauger(quer, laengs, dreh, objekt):
    laenge, breite, sym = OBJEKTE[objekt]
    dl, dq = halb_spiel(laenge, breite)
    ul, uq = halb_spiel(laenge, breite, UEBERSTAND_MM)
    dicht = abs(laengs) <= dl and abs(quer) <= dq
    ueber = abs(laengs) <= ul and abs(quer) <= uq
    d = (dreh + sym / 2.0) % sym - sym / 2.0
    ablegbar = dicht and abs(laengs) <= ABLAGE_MM and abs(quer) <= ABLAGE_MM and abs(d) <= ABLAGE_GRAD
    return dicht, ueber, ablegbar


def punkte(lage, ep, gc, tcp):
    """{stufe: (pose)} -- Policy bis zum Griff und senkrechter Endabstieg ab h."""
    pick = np.asarray(lage["pick"], dtype=float)
    out = {}
    quelle = gc.get("quelle")
    if quelle == "vorhersage" and (lage.get("predicted") or {}).get("pose"):
        out["policy"] = np.asarray(lage["predicted"]["pose"], dtype=float)
    elif tcp is not None and quelle == "griff" and ep.get("grasp_step") is not None:
        out["policy"] = tcp[ep["grasp_step"]]
    elif tcp is not None:
        out["policy"] = tcp[-1]
    if tcp is not None and len(tcp):
        for h in HOEHEN_MM:
            unter = np.flatnonzero(tcp[:, 2] <= pick[2] + TOP + 1e-3 * h)
            p = (tcp[unter[0]] if unter.size else tcp[int(np.argmin(tcp[:, 2]))]).copy()
            p[2] = pick[2]
            out["ea%d" % h] = p
    return out


def kurz(m):
    return (m.replace("_licht_langsam_nur_griff", "").replace("_580_dagger_nur_griff", "")
             .replace("_579_nur_griff", "").replace("_dagger2511", ""))


def wilson(k, n, z=1.96):
    if not n:
        return float("nan"), float("nan")
    p = k / n
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    c = p + z * z / (2 * n)
    d = 1 + z * z / n
    return 100 * (c - m) / d, 100 * (c + m) / d


def main():
    rows = []
    for lauf, meta, ordner, d, ep, lage, gc, tcp in fahrten():
        args = d["args"]
        pick = np.asarray(lage["pick"], dtype=float)
        r = {"lauf": lauf, "lage": ordner.parent.name, "modell": kurz(Path(args["checkpoint"]).name),
             "glaettung": args.get("glaettung")}
        for stufe, pose in punkte(lage, ep, gc, tcp).items():
            fr, _st, q, lg, dr, _sp = pruefe(pose, pick, float(lage["pick_yaw_deg"]), float(gc["backenachse_grad"]))
            r[stufe + "_quer"] = round(q, 2)
            r[stufe + "_laengs"] = round(lg, 2)
            r[stufe + "_dreh"] = round(dr, 2)
            r[stufe + "_backen_frei"] = fr
            for i, obj in enumerate(OBJEKTE):
                di, ue, ab = sauger(q, lg, dr, obj)
                r["%s_o%d_dicht" % (stufe, i)] = di
                r["%s_o%d_ueber" % (stufe, i)] = ue
                r["%s_o%d_ablegbar" % (stufe, i)] = ab
        rows.append(r)

    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(HIER / "sauger_fahrten.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, delimiter=";")
        w.writeheader()
        w.writerows(rows)

    stufen = ["policy"] + ["ea%d" % h for h in HOEHEN_MM]
    namen = {"policy": "Policy bis zum Griff", "ea5": "Endabstieg ab 5 mm",
             "ea12": "Endabstieg ab 12 mm", "ea20": "Endabstieg ab 20 mm"}
    gruppen = defaultdict(list)
    for r in rows:
        gruppen[("alle 405 Fahrten", "")].append(r)
        if r["lauf"].startswith("2026-11-30") and r["glaettung"] == 0.5:
            gruppen[("30.11., 50 Lagen", r["modell"])].append(r)

    def anteil(rs, key):
        n = sum(1 for r in rs if key in r)
        k = sum(1 for r in rs if r.get(key) is True)
        return k, n

    lines = []
    for (g, m), rs in sorted(gruppen.items(), key=lambda x: (x[0][0] != "30.11., 50 Lagen", x[0][1])):
        lines.append("### %s%s" % (g, (" -- " + m) if m else ""))
        lines.append("")
        lines.append("| Stufe | Backen frei (alt) | Schoko dicht | Schoko Ueberstand | Schoko ablegbar | "
                     "Zelle dicht | Zelle Ueberstand | Zelle ablegbar |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for s in stufen:
            zellen = []
            for key in ["%s_backen_frei" % s, "%s_o0_dicht" % s, "%s_o0_ueber" % s, "%s_o0_ablegbar" % s,
                        "%s_o1_dicht" % s, "%s_o1_ueber" % s, "%s_o1_ablegbar" % s]:
                k, n = anteil(rs, key)
                lo, hi = wilson(k, n)
                zellen.append("%d/%d = %.0f %% (%.0f-%.0f)" % (k, n, 100.0 * k / n, lo, hi) if n else "-")
            lines.append("| %s | %s |" % (namen[s], " | ".join(zellen)))
        # Verteilung des Versatzes
        for s in ("policy", "ea12"):
            v = np.array([[r[s + "_quer"], r[s + "_laengs"], r[s + "_dreh"]] for r in rs if s + "_quer" in r])
            if len(v):
                rad = np.hypot(v[:, 0], v[:, 1])
                lines.append("")
                lines.append("%s: |quer| Median %.1f / p90 %.1f / max %.1f mm, |laengs| Median %.1f / p90 %.1f / max %.1f mm, "
                             "Abstand Median %.1f / p90 %.1f mm, |Drehung| Median %.1f / p90 %.1f Grad" % (
                                 namen[s], *np.percentile(abs(v[:, 0]), [50, 90]), abs(v[:, 0]).max(),
                                 *np.percentile(abs(v[:, 1]), [50, 90]), abs(v[:, 1]).max(),
                                 *np.percentile(rad, [50, 90]), *np.percentile(abs(v[:, 2]), [50, 90])))
        lines.append("")
    text = "\n".join(lines)
    (HIER / "sauger_tabellen.md").write_text(text, encoding="utf-8")
    print(text)
    for obj in OBJEKTE:
        dl, dq = halb_spiel(*OBJEKTE[obj][:2])
        ul, uq = halb_spiel(*OBJEKTE[obj][:2], UEBERSTAND_MM)
        print("%s: dicht +-%.1f laengs / +-%.1f quer, mit Ueberstand +-%.1f / +-%.1f mm" % (obj, dl, dq, ul, uq))


if __name__ == "__main__":
    main()
