"""Vergleicht Quellordner gegen Zielordner E (Pfad, Groesse, Hash, Git-Historie).

Ausgabe: CSV je Datei mit Status
  identisch      gleicher Inhalt in E
  fehlt          Pfad fehlt in E
  abweichend     Pfad in E vorhanden, Inhalt anders
und Zusatzspalte in_git: Blob der Quelldatei existiert in der Git-Historie von E
(dann ist der Inhalt schon im Repo enthalten, z. B. aeltere Fassung).
"""
import csv
import hashlib
import os
import subprocess
import sys
import zlib  # noqa: F401
from pathlib import Path

ZIEL = Path(r"E:\Projekt\ProjektMaster_DynamicPicking")
QUELLEN = {
    "G5090": Path(r"G:\ProjektMaster_DynamicPicking-main"),
    "G5090_alt": Path(r"G:\ProjektMaster_DynamicPicking-main\ProjektMaster_DynamicPicking-main"),
    "F_Laptop": Path(r"F:\Personal\OneDrive\Projekt\80_Github\ProjektMaster_DynamicPicking"),
}
AUSLASSEN = {".git", ".claude", "__pycache__", ".pytest_cache"}
GROSS = 64 * 1024 * 1024
BLOCK = 1024 * 1024


def walk(root, skip_sub=None):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in AUSLASSEN
                  and not (skip_sub and Path(dp, d) == skip_sub)]
        for f in fns:
            p = Path(dp, f)
            yield p.relative_to(root).as_posix(), p


def inhalt_hash(p, size):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        if size <= GROSS:
            for b in iter(lambda: fh.read(BLOCK * 4), b""):
                h.update(b)
        else:  # Stichprobe: 16 Bloecke gleichmaessig verteilt + Anfang/Ende
            pos = sorted({0, size - BLOCK} | {i * (size - BLOCK) // 15 for i in range(16)})
            for o in pos:
                fh.seek(o)
                h.update(fh.read(BLOCK))
            h.update(str(size).encode())
    return h.hexdigest()


def blob_hash(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main(out_csv):
    rows = []
    git_kandidaten = {}
    for name, root in QUELLEN.items():
        skip = QUELLEN["G5090_alt"] if name == "G5090" else None
        n = 0
        for rel, p in walk(root, skip):
            n += 1
            st = p.stat()
            ziel = ZIEL / rel
            r = {"quelle": name, "pfad": rel, "groesse": st.st_size,
                 "mtime": int(st.st_mtime), "status": "", "ziel_groesse": "",
                 "ziel_mtime": "", "in_git": ""}
            if not ziel.exists():
                r["status"] = "fehlt"
            else:
                zs = ziel.stat()
                r["ziel_groesse"], r["ziel_mtime"] = zs.st_size, int(zs.st_mtime)
                if zs.st_size != st.st_size:
                    r["status"] = "abweichend"
                elif inhalt_hash(p, st.st_size) == inhalt_hash(ziel, zs.st_size):
                    r["status"] = "identisch"
                else:
                    r["status"] = "abweichend"
            if r["status"] != "identisch" and st.st_size <= 20 * 1024 * 1024:
                data = p.read_bytes()
                hs = {blob_hash(data)}
                if b"\r\n" in data:
                    hs.add(blob_hash(data.replace(b"\r\n", b"\n")))
                git_kandidaten[(name, rel)] = hs
            rows.append(r)
        print(name, n, "Dateien", flush=True)
    # Git-Historie pruefen
    alle = sorted({h for hs in git_kandidaten.values() for h in hs})
    vorhanden = set()
    if alle:
        res = subprocess.run(["git", "-C", str(ZIEL), "cat-file", "--batch-check"],
                             input="\n".join(alle) + "\n", capture_output=True, text=True)
        for line in res.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1] != "missing":
                vorhanden.add(parts[0])
    for r in rows:
        hs = git_kandidaten.get((r["quelle"], r["pfad"]))
        if hs is not None:
            r["in_git"] = "ja" if hs & vorhanden else "nein"
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter((r["quelle"], r["status"], r["in_git"]) for r in rows)
    for k in sorted(c):
        print(k, c[k])


if __name__ == "__main__":
    main(sys.argv[1])
