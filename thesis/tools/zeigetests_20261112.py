"""Zeigetests vom Labortag 12.11.2026 als Vektorplot (Kap. Objekterkennung, Positionskorrektur).

Quelle: code/logs/point_tests.csv. Die ersten 21 Zeilen sind die Zeigetests ohne
Positionskorrektur, die letzten 11 die Kontrollmessungen mit Korrektur. dx/dy ist die
Verschiebung, die der Greifpunkt gebraucht hätte; der Fehler der erkannten Mitte ist also
-(dx, dy). Ausgabe: thesis/figures/eval/zeigetests_20261112.pdf (+ .png zur Vorschau).

Aufruf aus dem Repo-Wurzelverzeichnis:  python thesis/tools/zeigetests_20261112.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
CSV = ROOT / "code" / "logs" / "point_tests.csv"
FIG = ROOT / "thesis" / "figures" / "eval"

WS = 330.0          # Kantenlänge Arbeitsbereich in mm (config/system.yaml: workspace.size_mm)
REF = (227.0, 164.0)  # Bezugspunkt (x0, y0) der Korrektur
MARKER_OUT = 35.0   # Markermitten liegen 35 mm außerhalb des Arbeitsbereichs (400 mm Abstand)
SCALE = 6.0         # Pfeile 6-fach vergrößert
N_BEFORE = 21


def read() -> list[dict]:
    with CSV.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    return [{"x": float(r["x_ws_mm"]), "y": float(r["y_ws_mm"]),
             "ex": -float(r["dx_mm"]), "ey": -float(r["dy_mm"])} for r in rows]


def panel(ax, pts: list[dict], title: str, show_ref: bool) -> None:
    ax.add_patch(Rectangle((0, 0), WS, WS, fill=False, lw=0.8, ec="0.3"))
    m0, m1 = -MARKER_OUT, WS + MARKER_OUT   # Markermitten 400 mm auseinander
    for cx, cy in ((m0, m0), (m1, m0), (m0, m1), (m1, m1)):
        ax.add_patch(Rectangle((cx - 12, cy - 12), 24, 24, fc="0.15", ec="none"))
    for p in pts:
        if p["ex"] == 0 and p["ey"] == 0:
            ax.plot(p["x"], p["y"], "o", mfc="white", mec="#2a9d8f", ms=4.5, mew=1.0)
        else:
            ax.plot(p["x"], p["y"], "o", color="#264653", ms=2.5)
            ax.annotate("", xy=(p["x"] + SCALE * p["ex"], p["y"] + SCALE * p["ey"]),
                        xytext=(p["x"], p["y"]),
                        arrowprops=dict(arrowstyle="-|>", lw=1.1, color="#e76f51",
                                        mutation_scale=7, shrinkA=0, shrinkB=0))
    if show_ref:
        ax.plot(*REF, "+", color="0.4", ms=7, mew=1.0)
        ax.annotate("Bezugspunkt", REF, xytext=(REF[0] - 18, REF[1] + 16), fontsize=6.5,
                    color="0.35", ha="right")
    ax.set_title(title, fontsize=8)
    ax.set_xlim(-60, WS + 60)
    ax.set_ylim(-60, WS + 60)
    ax.set_aspect("equal")
    ax.set_xlabel("$x$ im Arbeitsbereich / mm", fontsize=7.5)
    ax.tick_params(labelsize=6.5)
    ax.set_xticks([0, 110, 220, 330])
    ax.set_yticks([0, 110, 220, 330])


def main() -> None:
    pts = read()
    before, after = pts[:N_BEFORE], pts[N_BEFORE:]
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 3.35))
    panel(axs[0], before, f"ohne Korrektur ({len(before)} Zeigetests)", True)
    panel(axs[1], after, f"mit Korrektur ({len(after)} Kontrollmessungen)", False)
    axs[0].set_ylabel("$y$ im Arbeitsbereich / mm", fontsize=7.5)
    # Maßstabspfeil: 5 mm Versatz
    ax = axs[1]
    x_end, y_bar = WS - 60, -35
    ax.annotate("", xy=(x_end, y_bar), xytext=(x_end - SCALE * 5, y_bar),
                arrowprops=dict(arrowstyle="-|>", lw=1.1, color="#e76f51", mutation_scale=7,
                                shrinkA=0, shrinkB=0))
    ax.text(x_end - SCALE * 5 - 6, y_bar, "5 mm", fontsize=6.5, ha="right", va="center",
            color="#e76f51")
    handles = [
        plt.Line2D([], [], color="#e76f51", lw=1.1, marker=">", ms=4,
                   label=f"Versatz der erkannten Mitte ({SCALE:.0f}-fach vergrößert)"),
        plt.Line2D([], [], ls="", marker="o", mfc="white", mec="#2a9d8f", ms=4.5,
                   label="kein Versatz sichtbar"),
        plt.Line2D([], [], ls="", marker="s", color="0.15", ms=4, label="ArUco-Marker"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=6.8, frameon=False,
               bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "zeigetests_20261112.pdf")
    fig.savefig(FIG / "zeigetests_20261112.png", dpi=200)
    print(f"{len(before)} ohne, {len(after)} mit Korrektur -> {FIG / 'zeigetests_20261112.pdf'}")


if __name__ == "__main__":
    main()
