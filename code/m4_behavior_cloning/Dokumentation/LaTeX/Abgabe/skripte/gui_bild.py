"""Bildschirmfoto der M4-Oberflaeche ohne Bildschirm und ohne Verbindung (nur Fenster bauen).

    set QT_QPA_PLATFORM=offscreen
    E:\\Enviroments\\bc_env\\Scripts\\python.exe skripte/gui_bild.py [modus ...]

Baut das Hauptfenster (keine Verbindung zur Steuerung, keine Kamera), schaltet auf
den gewuenschten Reiter und speichert ../abbildungen/gui_<modus>.png.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ABGABE = Path(__file__).resolve().parents[1]
M4 = ABGABE.parents[2]
sys.path.insert(0, str(M4))
os.chdir(M4)

os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtGui import QFont  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from bc.gui import app as gui_app  # noqa: E402

modi = sys.argv[1:] or ["comparison"]
qapp = QApplication(sys.argv)
qapp.setStyle("Fusion")
qapp.setFont(QFont("Segoe UI", 9))
fenster = gui_app.MainWindow(start_mode=modi[0])
fenster.resize(1400, 900)
fenster.show()


def fotos():
    for m in modi:
        if m in gui_app.MODES:
            fenster.tabs.setCurrentIndex(gui_app.MODES.index(m))
        qapp.processEvents()
        ziel = ABGABE / "abbildungen" / ("gui_%s.png" % m)
        fenster.grab().save(str(ziel))
        print("gespeichert", ziel)
    fenster.close()
    qapp.quit()


QTimer.singleShot(1500, fotos)
qapp.exec()
