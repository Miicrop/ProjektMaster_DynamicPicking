"""Abbildungen fuer Dokument B, aus den Rohdaten neu gezeichnet (nur lesend).

    E:\\Enviroments\\bc_env\\Scripts\\python.exe skripte/abbildungen_b.py

Ausgabe nach ../abbildungen/:
  spektrum.pdf         Kap. 5: Spektrum der Beschleunigung je Fahrt (Handy, 13.10.)
  c2_quer_hoehe.pdf    Kap. 6: Versatz quer zu den Backen ueber der Hoehe, C2 an der Anlage (16.11.)
  licht_vergleich.png  Kap. 6: Handgelenkbild am Greifpunkt ohne Leuchte (09.11.) und mit Leuchte (19.11.)
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ABGABE = Path(__file__).resolve().parents[1]
M4 = ABGABE.parents[2]
ZIEL = ABGABE / "abbildungen"
sys.path.insert(0, str(M4))
sys.path.insert(0, str(M4 / "tools"))

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3})


# -- 1. Spektrum --------------------------------------------------------------
def spektrum():
    import report_zittern as rz
    handy = rz.handy_auswerten(str(M4 / "Berichte" / "2026-10-13_17-00_Handy-Beschleunigung_Gelenk5.xlsx"))
    namen = ["1: online, Tempo 1,3 / Beschl. 1,5", "2: online, Tempo 2 / Beschl. 1,5",
             "3: online, Tempo 2 / Beschl. 2", "4: online, Tempo 2 / Beschl. 3",
             "5: online, Tempo 2 / Beschl. 3 / Vorlauf 1", "6: servo_j 60 Hz, Override 1"]
    # gut unterscheidbare Farben (Okabe-Ito), servo_j kraeftig rot
    farben = ["#0072B2", "#56B4E9", "#009E73", "#E69F00", "#CC79A7", "#D55E00"]
    stil = ["-", "--", "-.", ":", (0, (5, 1, 1, 1)), "-"]
    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    for i, fa in enumerate(handy["fahrten"]):
        m = (fa["f"] > 3) & (fa["f"] < 70)
        ax.plot(fa["f"][m], rz._gleit(fa["spektrum"][m], 3), color=farben[i], ls=stil[i],
                lw=2.0 if i == 5 else 1.3, label=namen[i])
    for f0 in (15, 30, 45, 60):
        ax.axvline(f0, color="#999", ls=":", lw=0.8)
    ax.annotate("Zittern 7–8 Hz (servo_j)", xy=(8.5, 0.48), xytext=(24, 0.36), fontsize=8,
                color="#D55E00", arrowprops=dict(arrowstyle="->", color="#D55E00", lw=0.8))
    ax.annotate("15-Hz-Pulsieren (online)", xy=(16, 0.38), xytext=(30, 0.24), fontsize=8,
                color="#555", arrowprops=dict(arrowstyle="->", color="#555", lw=0.8))
    ax.set_xlabel("Frequenz [Hz]  (gepunktet: 15-Hz-Zieltakt und Vielfache)")
    ax.set_ylabel("Amplitude [m/s²]")
    ax.set_xlim(0, 70)
    ax.legend(fontsize=7, ncol=2, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0))
    fig.tight_layout()
    fig.savefig(ZIEL / "spektrum.pdf")
    plt.close(fig)


# -- 2. C2: Versatz quer zu den Backen ueber der Hoehe -------------------------
def c2_quer():
    from bc import known_pose
    from bc.table import yaw_deg
    from types import SimpleNamespace
    runs = []
    for d in sorted(glob.glob(str(M4 / "checkpoints" / "var_C2" / "policy" / "rollouts" / "2026-11-16_*"))):
        sj = Path(d) / "summary.json"
        if not sj.exists():
            continue
        for ep in json.load(open(sj, encoding="utf-8"))["episodes"]:
            if not ep.get("lage"):
                continue
            z = np.load(Path(d) / ("rollout_%03d.npz" % ep["episode"]))
            if "lage_pick" not in z.files:
                continue
            pick = np.asarray(z["lage_pick"], float)
            known = SimpleNamespace(pick=pick, table=None, pick_yaw_deg=yaw_deg(pick, None))
            phi = np.radians(known_pose.jaw_axis_deg(pick, None))
            across = np.array([np.cos(phi), np.sin(phi)])
            tcp = np.vstack([z["tcp"], z["final_tcp"][None]])
            n = min(len(tcp), len(z["lage_dz_pick"]))
            quer = 1e3 * np.abs((tcp[:n, :2] - pick[:2]) @ across)
            runs.append((1e3 * z["lage_dz_pick"][:n], quer, tuple(np.round(pick[:2], 3))))
    lagen = sorted({r[2] for r in runs}, key=lambda k: (k[0], k[1]))
    farben = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7"]
    fig, ax = plt.subplots(figsize=(6.3, 3.3))
    for dz, q, key in sorted(runs, key=lambda r: lagen.index(r[2])):
        m = dz <= 120
        i = lagen.index(key)
        ax.plot(dz[m], q[m], color=farben[i % 5], lw=1.4, label="Lage %d" % (i + 1))
        ax.plot(dz[m][-1], q[m][-1], "o", ms=4.5, color=farben[i % 5], mec="white", mew=1.0)
        a50 = np.flatnonzero(dz <= 50)
        unter = q[a50[0]:] if a50.size else q[-1:]
        print("  Lage %d: quer bei PRE_PICK %.1f mm, max darunter %.1f mm, am Stopp %.1f mm (dz %.1f)"
              % (i + 1, q[a50[0]] if a50.size else np.nan, unter.max(), q[-1], dz[-1]))
    h, l = ax.get_legend_handles_labels()
    eindeutig = dict(zip(l, h))
    ax.axhspan(0, 2.45, color="#009E73", alpha=0.12, lw=0)
    ax.axhline(2.45, color="#009E73", lw=1.0, ls="--")
    ax.text(118, 3.0, "Spiel 2,45 mm je Backe: darunter frei", color="#006b4f", fontsize=8)
    ax.axvline(50, color="#888", lw=0.8, ls=":")
    ax.text(51, 21, "PRE_PICK", color="#666", fontsize=8, ha="right", rotation=90, va="top")
    ax.set_xlim(120, 0)
    ax.set_ylim(0, 25)
    ax.set_xlabel("Höhe des TCP über dem Greifpunkt [mm]  (Abstieg →)")
    ax.set_ylabel("Versatz quer zu den Backen [mm]")
    ax.legend(eindeutig.values(), eindeutig.keys(), fontsize=7.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(ZIEL / "c2_quer_hoehe.pdf")
    plt.close(fig)
    print("C2: %d Fahrten auf %d Lagen" % (len(runs), len(lagen)))


# -- 3. Licht: Handgelenkbild am Greifpunkt ------------------------------------
def bild_ds1(ep_index):
    import av
    import pandas as pd
    ds = M4 / "datasets" / "2026-11-09"
    e = pd.read_parquet(ds / "meta" / "episodes" / "chunk-000" / "file-000.parquet")
    row = e[e["episode_index"] == ep_index].iloc[0]
    d = pd.read_parquet(ds / "data" / "chunk-000" / ("file-%03d.parquet" % row["data/file_index"]))
    d = d[d["episode_index"] == ep_index]
    g = np.flatnonzero(np.stack(d["action"].values)[:, 6] > 0.5)[0]
    fps = json.load(open(ds / "meta" / "info.json"))["fps"]
    t = row["videos/observation.images.wrist/from_timestamp"] + g / fps
    pfad = ds / "videos" / "observation.images.wrist" / ("chunk-%03d" % row["videos/observation.images.wrist/chunk_index"]) \
        / ("file-%03d.mp4" % row["videos/observation.images.wrist/file_index"])
    with av.open(str(pfad)) as c:
        s = c.streams.video[0]
        c.seek(int(max(t - 1.0, 0) / s.time_base), stream=s)
        for fr in c.decode(s):
            if fr.time is not None and fr.time >= t - 0.5 / fps:
                return fr.to_ndarray(format="rgb24")


def bild_ds2(ep):
    z = np.load(M4 / "data_vm" / "2026-11-19" / ep / "arrays.npz")
    g = np.flatnonzero(z["action"][:, 6] > 0.5)[0]
    return z["observation__images__wrist"][g]


def licht():
    dunkel = bild_ds1(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    hell = bild_ds2(sys.argv[2] if len(sys.argv) > 2 else "ep_00000")
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
    for ax, img, titel in ((axs[0], dunkel, "erster Datensatz, ohne Leuchte"),
                           (axs[1], hell, "zweiter Datensatz, mit Leuchte")):
        ax.imshow(img)
        ax.set_title("%s\n(mittlere Helligkeit %.0f von 255)" % (titel, img.mean()), fontsize=8)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(ZIEL / "licht_vergleich.png", dpi=200)
    plt.close(fig)
    print("Licht: Helligkeit %.1f gegen %.1f" % (dunkel.mean(), hell.mean()))


if __name__ == "__main__":
    spektrum()
    c2_quer()
    licht()
