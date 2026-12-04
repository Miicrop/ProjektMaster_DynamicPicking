"""Abbildungen fuer Dokument B, Kap. 8 (aus fahrten_nachgerechnet.csv).

Ausgabe: Dokumentation/LaTeX/Abgabe/abbildungen/greif_stufen.pdf, greif_hoehe.pdf
"""
import csv
import math
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HIER = Path(__file__).resolve().parents[1]
M4 = HIER.parents[1]
ZIEL = M4 / "Dokumentation" / "LaTeX" / "Abgabe" / "abbildungen"
ZIEL.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(HIER / "fahrten_nachgerechnet.csv", encoding="utf-8"), delimiter=";"))
T = lambda v: v == "True"  # noqa: E731

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "DejaVu Sans"})
BLAU, HELL, GRAU = "#2a5d8f", "#9dbbd8", "#888888"


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


lauf = [r for r in rows if r["lauf"] == "2026-11-30_11-12-30"]
b = [r for r in lauf if r["modell"].startswith("G2b")]
c = [r for r in lauf if r["modell"].startswith("G2c")]

# --- Stufen -------------------------------------------------------------------
stufen = [("G2c\nPolicy bis Griff", c, "frei", "streng"),
          ("G2b (+DAgger)\nPolicy bis Griff", b, "frei", "streng"),
          ("G2b + Endabstieg\nab 12 mm", b, "ea12_frei", "ea12_streng"),
          ("G2b + Endabstieg\nab 20 mm", b, "ea20_frei", "ea20_streng")]
fig, ax = plt.subplots(figsize=(6.3, 2.9))
for i, (name, rs, kf, ks) in enumerate(stufen):
    n = len(rs)
    for dx, key, col, lab in ((-0.18, kf, BLAU, "frei (Spiel ≥ 0)"), (0.18, ks, HELL, "streng (Spiel ≥ 0,5 mm)")):
        k = sum(T(r[key]) for r in rs)
        p = 100 * k / n
        lo, hi = wilson(k, n)
        ax.bar(i + dx, p, 0.34, color=col, label=lab if i == 0 else None)
        ax.errorbar(i + dx, p, yerr=[[p - lo], [hi - p]], color="black", lw=0.8, capsize=2)
        ax.text(i + dx, 2, "%d %%" % round(p), ha="center", va="bottom", fontsize=8,
                color="white" if col == BLAU else "black")
ax.set_xticks(range(len(stufen)))
ax.set_xticklabels([s[0] for s in stufen])
ax.set_ylabel("Anteil Griffe [%]")
ax.set_ylim(0, 100)
ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
fig.tight_layout()
fig.savefig(ZIEL / "greif_stufen.pdf")

# --- Hoehe des Endabstiegs ----------------------------------------------------
H = (5, 10, 12, 15, 20, 25)
fig, ax = plt.subplots(figsize=(6.3, 2.6))
for rs, name, col in ((b, "G2b", BLAU), (c, "G2c", GRAU)):
    n = len(rs)
    y = [100 * sum(T(r["ea%d_frei" % h]) for r in rs) / n for h in H]
    ax.plot(H, y, "o-", color=col, label="%s, Endabstieg ab Höhe" % name)
    pol = 100 * sum(T(r["frei"]) for r in rs) / n
    ax.axhline(pol, color=col, ls="--", lw=0.9)
    ax.text(25.6, pol + (1.2 if name == "G2b" else -1.2), "%s Policy bis Griff" % name, va="bottom" if name == "G2b" else "top", fontsize=8, color=col)
ax.set_xlabel("Starthöhe des Endabstiegs über der Objektoberkante [mm]")
ax.set_ylabel("frei [%]")
ax.set_xlim(4, 33)
ax.set_xticks(H)
ax.set_ylim(40, 100)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(ZIEL / "greif_hoehe.pdf")

# Kennzahlen fuer den Text
vm = [float(r.get("vorhersage_ms") or "nan") for r in rows]
print("Fahrten", len(rows))
