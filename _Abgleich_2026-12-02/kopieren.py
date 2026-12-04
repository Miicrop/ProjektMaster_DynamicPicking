"""Uebernimmt die Unterschiede aus G/F nach E laut vergleich.csv und protokolliert jede Aktion."""
import csv
import shutil
import sys
from pathlib import Path

ZIEL = Path(r"E:\Projekt\ProjektMaster_DynamicPicking")
ABG = ZIEL / "_Abgleich_2026-12-02"
G = Path(r"G:\ProjektMaster_DynamicPicking-main")
M4 = "code/m4_behavior_cloning/"
TEST_2311 = M4 + "data/2026-11-23/"
TEST_2311_NEU = M4 + "data/2026-11-23_vormittag_test35mm_G5090/"
# G-Fassung ist Fortsetzung des E-Stands (E = frueherer Teilstand) -> G ersetzt E
FORTSETZUNG = (M4 + "data/2026-11-17_dagger/index.json",
               M4 + "checkpoints/G2_licht_langsam_nur_griff/policy/rollouts/2026-11-25_17-02-15/")
LOKAL = M4 + "einstellungen/"

log = []


def kopie(src, dst, aktion):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    log.append({"aktion": aktion, "quelle": str(src), "ziel": str(dst), "bytes": src.stat().st_size})


def main(csv_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    for r in rows:
        if r["quelle"] != "G5090" or r["status"] == "identisch":
            continue
        rel, st = r["pfad"], r["status"]
        src = G / rel
        if rel.startswith(TEST_2311):
            continue  # unten als eigener Ordner komplett
        if rel.startswith(LOKAL):
            kopie(src, ABG / "G5090_rechnerlokal" / rel, "G-lokale Einstellung abgelegt (E unveraendert)")
            continue
        if st == "fehlt":
            kopie(src, ZIEL / rel, "fehlte in E, von G kopiert")
        elif st == "abweichend" and r["in_git"] == "ja":
            continue  # aeltere, im Git enthaltene Fassung
        elif st == "abweichend" and any(rel == f or rel.startswith(f) for f in FORTSETZUNG):
            kopie(ZIEL / rel, ABG / "ersetzt_E_Stand" / rel, "E-Stand gesichert vor Ersetzen")
            kopie(src, ZIEL / rel, "E ersetzt durch G (Fortsetzung desselben Laufs)")
        else:
            log.append({"aktion": "UNBEHANDELT", "quelle": str(src), "ziel": "", "bytes": r["groesse"]})
    # Vormittags-Testaufnahme 23.11. (G) als eigener Ordner
    src_dir = G / TEST_2311
    for p in sorted(src_dir.rglob("*")):
        if p.is_file():
            kopie(p, ZIEL / TEST_2311_NEU / p.relative_to(src_dir).as_posix(),
                  "eigene Aufnahme 23.11. vormittags (G), umbenannt wegen Namenskonflikt")
    out = ABG / "kopierprotokoll.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["aktion", "quelle", "ziel", "bytes"])
        w.writeheader()
        w.writerows(log)
    from collections import Counter
    c = Counter(x["aktion"] for x in log)
    b = Counter()
    for x in log:
        b[x["aktion"]] += int(x["bytes"])
    for k in c:
        print("%6d  %8.1f MB  %s" % (c[k], b[k] / 1e6, k))


if __name__ == "__main__":
    main(sys.argv[1])
