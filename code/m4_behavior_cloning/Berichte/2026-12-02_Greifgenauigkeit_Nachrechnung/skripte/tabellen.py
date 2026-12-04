"""Tabellen aus fahrten_nachgerechnet.csv (nach nachrechnung.py)."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(OUT / "fahrten_nachgerechnet.csv", encoding="utf-8"), delimiter=";"))
T = lambda v: v == "True"  # noqa: E731
H = (5, 10, 12, 15, 20, 25)


def kurz(m):
    return (m.replace("_licht_langsam_nur_griff", "").replace("_580_dagger_nur_griff", "")
             .replace("_579_nur_griff", "").replace("_dagger2511", ""))


def zeile(name, rs):
    n = len(rs)
    if not n:
        return None
    amt = sum(r["amtlich"] in ("erfolg", "warnung") for r in rs)
    amt_s = sum(r["amtlich"] == "erfolg" for r in rs)
    fr = sum(T(r.get("frei")) for r in rs)
    st = sum(T(r.get("streng")) for r in rs)
    ea = ["%d/%d" % (sum(T(r.get("ea%d_frei" % h)) for r in rs), sum(T(r.get("ea%d_streng" % h)) for r in rs))
          for h in H]
    quer = sorted(abs(float(r["quer_mm"])) for r in rs if r.get("quer_mm") not in ("", None))
    med = quer[len(quer) // 2] if quer else float("nan")
    return "| %s | %d | %d (%d) | %d / %d | %.1f | %s |" % (name, n, amt, amt_s, fr, st, med, " | ".join(ea))


kopf = ("| Gruppe | n | amtlich Erfolg (davon ohne Warnung) | Policy-Griff frei / streng | |quer| Median | "
        + " | ".join("EA %d mm frei/streng" % h for h in H) + " |")
trenn = "|" + "---|" * (6 + len(H))

print("Abweichungen amtlich <-> eigene Pruefung (frei):")
for r in rows:
    amtlich_frei = r["amtlich"] in ("erfolg", "warnung")
    if amtlich_frei != T(r.get("frei")):
        print("  ", r["lauf"], r["lage"], kurz(r["modell"]), r["amtlich"], "quelle", r["amtlich_quelle"],
              "frei", r.get("frei"), "spiel", r.get("spiel_mm"), "laengs", r.get("laengs_mm"))

print("\n## Je Lauf und Modell\n")
print(kopf)
print(trenn)
g = defaultdict(list)
for r in rows:
    g[(r["lauf"], kurz(r["modell"]), r["glaettung"], r["probe_mm"])].append(r)
for (lauf, m, gl, pr), rs in sorted(g.items()):
    z = zeile("%s %s (Gl %s, Probe %s)" % (lauf, m, gl, pr), rs)
    if z:
        print(z)

print("\n## Je Modell ueber alle Laeufe mit Glaettung 0,5 und Probe 1 mm\n")
print(kopf)
print(trenn)
gm = defaultdict(list)
for r in rows:
    if r["glaettung"] == "0.5" and abs(float(r["probe_mm"]) - 1.0) < 0.01:
        gm[kurz(r["modell"])].append(r)
for m, rs in sorted(gm.items()):
    print(zeile(m, rs))

# gleiche Lagen: 30.11. ohne Glaettung (12-36) gegen mit (11-12)
print("\n## Gleiche Lagen 30.11.: ohne Glaettung (Probe 17) gegen Glaettung 0,5 (Probe 1)\n")
ohne = {(r["pick_x_mm"], r["pick_y_mm"], kurz(r["modell"])): r for r in rows if r["lauf"] == "2026-11-30_12-36-44"}
mit = {(r["pick_x_mm"], r["pick_y_mm"], kurz(r["modell"])): r for r in rows if r["lauf"] == "2026-11-30_11-12-30"}
def nah(k, d):
    for k2, v in d.items():
        if k2[2] == k[2] and abs(float(k2[0]) - float(k[0])) < 3 and abs(float(k2[1]) - float(k[1])) < 3:
            return v
    return None
paare = [(o, nah(k, mit)) for k, o in ohne.items()]
paare = [(o, m) for o, m in paare if m]
print("Paare gleiche Lage+Modell: %d" % len(paare))
print(kopf)
print(trenn)
print(zeile("ohne Glaettung", [o for o, _ in paare]))
print(zeile("Glaettung 0,5", [m for _, m in paare]))
