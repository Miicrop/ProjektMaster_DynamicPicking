"""Paarvergleich gleicher Lagen und Vertrauensbereiche (Wilson, 95 %)."""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(OUT / "fahrten_nachgerechnet.csv", encoding="utf-8"), delimiter=";"))
T = lambda v: v == "True"  # noqa: E731


def wilson(k, n, z=1.96):
    if not n:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def stufe(name, rs, key):
    k, n = sum(T(r.get(key)) for r in rs), len(rs)
    lo, hi = wilson(k, n)
    print("| %s | %d/%d | %.0f %% | %.0f–%.0f %% |" % (name, k, n, 100 * k / n, lo, hi))


lauf = [r for r in rows if r["lauf"] == "2026-11-30_11-12-30"]
b = {r["lage"]: r for r in lauf if r["modell"].startswith("G2b")}
c = {r["lage"]: r for r in lauf if r["modell"].startswith("G2c")}
print("## Stufen 30.11. (50 Lagen, Glaettung 0,5)\n")
print("| Stufe | Treffer | Anteil | 95-%-Bereich |")
print("|---|---|---|---|")
stufe("G2c Policy bis zum Griff, frei", list(c.values()), "frei")
stufe("G2c Policy bis zum Griff, streng", list(c.values()), "streng")
stufe("G2b Policy bis zum Griff, frei", list(b.values()), "frei")
stufe("G2b Policy bis zum Griff, streng", list(b.values()), "streng")
for h in (5, 10, 12, 15, 20):
    stufe("G2b + Endabstieg ab %d mm, frei" % h, list(b.values()), "ea%d_frei" % h)
    stufe("G2b + Endabstieg ab %d mm, streng" % h, list(b.values()), "ea%d_streng" % h)
for h in (12, 20):
    stufe("G2c + Endabstieg ab %d mm, frei" % h, list(c.values()), "ea%d_frei" % h)

print("\n## Paarweise G2b gegen G2c je Lage (30.11.)\n")
print("| Kriterium | beide | nur G2b | nur G2c | keins |")
print("|---|---|---|---|---|")
for key in ("frei", "streng", "ea12_frei", "ea20_frei"):
    bb = sum(T(b[l][key]) and T(c[l][key]) for l in b if l in c)
    ob = sum(T(b[l][key]) and not T(c[l][key]) for l in b if l in c)
    oc = sum(not T(b[l][key]) and T(c[l][key]) for l in b if l in c)
    kk = sum(not T(b[l][key]) and not T(c[l][key]) for l in b if l in c)
    print("| %s | %d | %d | %d | %d |" % (key, bb, ob, oc, kk))

print("\n## 26.11. (15 Lagen, je Modell einmal)\n")
print("| Stufe | Treffer | Anteil | 95-%-Bereich |")
print("|---|---|---|---|")
l26 = [r for r in rows if r["lauf"] == "2026-11-26_12-06-00"]
for m in ("G2_licht", "G2b_580", "G2-D_449_dagger2511_val_fest", "G2b-D_669_dagger2511_val_fest"):
    rs = [r for r in l26 if r["modell"].startswith(m)]
    if rs:
        stufe("%s frei" % m, rs, "frei")
        stufe("%s streng" % m, rs, "streng")
rs = [r for r in l26 if r["modell"].startswith("G2b_580")]
stufe("G2b + Endabstieg ab 12 mm, frei", rs, "ea12_frei")
