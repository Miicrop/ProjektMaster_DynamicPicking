"""Sättigung S (HSV) und Buntheit C* (CIELAB) auf einem Testfoto der Objekterkennung.

Zeigt, warum die Segmentierung die Buntheit statt der Sättigung nutzt: Ein bläulicher Reflex
auf der dunklen Platte hat eine hohe Sättigung, aber eine geringe Buntheit. Gerechnet wird wie
in code/m1_vision_topdown/part.py (Schwellen relativ zum Median der Draufsicht).
Ausgabe: thesis/figures/grundlagen/saettigung_buntheit.pdf (+ .png zur Vorschau).

Aufruf aus dem Repo-Wurzelverzeichnis:  python thesis/tools/saettigung_buntheit.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
from common.config import load_config  # noqa: E402
from m1_vision_topdown.workspace import find_workspace  # noqa: E402

PHOTO = ROOT / "code" / "m1_vision_topdown" / "tests" / "data" / "PXL_20261005_130218511.jpg"
OUT = ROOT / "thesis" / "figures" / "grundlagen"
S_DELTA = 40   # frühere Fassung: Sättigung > Median + 40
C_DELTA = 20   # aktuelle Fassung: Buntheit > Median + 20


def main() -> None:
    cfg = load_config()
    img = cv2.imread(str(PHOTO))
    rect = find_workspace(img, cfg).rectify(img)
    s = cv2.cvtColor(rect, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
    lab = cv2.cvtColor(rect, cv2.COLOR_BGR2LAB).astype(np.float32)
    c = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    s_thr, c_thr = np.median(s) + S_DELTA, np.median(c) + C_DELTA

    # Draufsicht zur Anzeige aufhellen (nur Darstellung)
    hsv = cv2.cvtColor(rect, cv2.COLOR_BGR2HSV)
    hsv[..., 2] = np.clip((hsv[..., 2] / 255.0) ** 0.6 * 255, 0, 255).astype(np.uint8)
    shown = cv2.cvtColor(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), cv2.COLOR_BGR2RGB)

    fig, axs = plt.subplots(1, 3, figsize=(6.3, 2.55))
    axs[0].imshow(shown)
    axs[0].set_title("Draufsicht (aufgehellt)", fontsize=7.5)
    spacer = fig.colorbar(plt.cm.ScalarMappable(cmap="magma"), ax=axs[0], fraction=0.046, pad=0.02)
    spacer.ax.set_visible(False)   # gleiche Bildgröße wie die beiden anderen Teilbilder
    for ax, data, thr, title in ((axs[1], s, s_thr, "Sättigung $S$"),
                                 (axs[2], c, c_thr, "Buntheit $C^*_{ab}$")):
        im = ax.imshow(data, cmap="magma", vmin=0, vmax=np.percentile(data, 99.8))
        ax.contour(data > thr, levels=[0.5], colors="#2ec4b6", linewidths=0.7)
        ax.set_title(f"{title}, Schwelle {thr:.0f}", fontsize=7.5)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
        cb.ax.tick_params(labelsize=6)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout(pad=0.3, w_pad=0.6)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "saettigung_buntheit.pdf", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / "saettigung_buntheit.png", dpi=200, bbox_inches="tight")
    print(f"S: Median {np.median(s):.0f}, Schwelle {s_thr:.0f}; "
          f"C*: Median {np.median(c):.1f}, Schwelle {c_thr:.1f} -> {OUT}")


if __name__ == "__main__":
    main()
