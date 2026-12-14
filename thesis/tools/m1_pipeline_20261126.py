"""Zwischenbilder der Objekterkennung (M1) für die Thesis, aufgehellt und mit Ausschnitt.

Teilbilder 1-3 und 8 (Kamerabild, Marker, Draufsicht, Ergebnis mit Posenangabe) bleiben
vollständig und werden aufgehellt. Teilbilder 4-7 zeigen einen quadratischen Ausschnitt der
Draufsicht um das Bauteil.
Quelle: code/logs/20261126/114227_c001/steps, Ausgabe: thesis/figures/eval/m1_pipeline_20261126.png

Aufruf aus dem Repo-Wurzelverzeichnis:  python thesis/tools/m1_pipeline_20261126.py
"""
from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STEPS = ROOT / "code" / "logs" / "20261126" / "114227_c001" / "steps"
OUT = ROOT / "thesis" / "figures" / "eval" / "m1_pipeline_20261126.png"

CROP_MM = 120          # Kantenlänge des Ausschnitts in mm
PX_PER_MM = 2          # Maßstab der Draufsicht

PANELS = [  # Datei, Titel, Ausschnitt?
    ("m1_01_original.jpg", "1 Kamerabild", False),
    ("m1_02_aruco_markers.jpg", "2 ArUco-Marker", False),
    ("m1_03_rectified.jpg", "3 Draufsicht", False),
    ("m1_04_part_mask.png", "4 Farbmaske", True),
    ("m1_07_part_closed.png", "5 Bereinigt", True),
    ("m1_08_part_candidates.jpg", "6 Kandidaten", True),
    ("m1_09_part_pose.jpg", "7 Pose + Fase", True),
    ("m1_10_result.jpg", "8 Ergebnis", False),
]


def brighten(img: np.ndarray) -> np.ndarray:
    """Hellt dunkle Bilder auf: Gamma auf den Hellwert, Farben bleiben erhalten."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l = lab[:, :, 0].astype(np.float32) / 255.0
    l = np.clip(l ** 0.55 * 255.0, 0, 255).astype(np.uint8)
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(l)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def part_center(mask_file: str) -> tuple[int, int]:
    m = cv2.imread(str(STEPS / mask_file), cv2.IMREAD_GRAYSCALE)
    n, _, stats, cent = cv2.connectedComponentsWithStats((m > 127).astype(np.uint8))
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return int(cent[i][0]), int(cent[i][1])


def main() -> None:
    cx, cy = part_center("m1_07_part_closed.png")
    h = CROP_MM * PX_PER_MM // 2
    fig, axs = plt.subplots(2, 4, figsize=(6.3, 3.45))
    for ax, (fn, title, crop) in zip(axs.flat, PANELS):
        img = cv2.imread(str(STEPS / fn))
        is_mask = fn.endswith(".png")
        if not is_mask:
            img = brighten(img)
        if crop:
            H, W = img.shape[:2]
            x0, y0 = max(0, cx - h), max(0, cy - h)
            img = img[y0:min(H, y0 + 2 * h), x0:min(W, x0 + 2 * h)]
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        ax.set_title(title, fontsize=7)
        ax.axis("off")
    fig.tight_layout(pad=0.3, w_pad=0.4, h_pad=0.6)
    fig.savefig(OUT, dpi=300, bbox_inches="tight")
    print(f"Bauteilmitte in der Draufsicht: ({cx}, {cy}) px -> {OUT}")


if __name__ == "__main__":
    main()
