# -*- coding: utf-8 -*-
"""Besprechungsgrundlage "Sauggreifer: Top-Kandidaten und Ansatz" (HTML, dann PDF per Edge).

Gehoert zur Objektauswahl Sauggreifer, NICHT zum aktuellen Projekt/Abschlussbericht.
Liest sauger_fahrten.csv (aus sauger_nachrechnung.py).
Aufruf: python sauger_bericht_erzeugen.py <ausgabe.html>
"""
import csv
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HIER / "sauger_fahrten.csv", encoding="utf-8"), delimiter=";"))
sub = [r for r in rows if r["lauf"].startswith("2026-11-30") and r["glaettung"] == "0.5"]
g2b = [r for r in sub if r["modell"].startswith("G2b")]
g2c = [r for r in sub if r["modell"].startswith("G2c")]
T = lambda v: v == "True"  # noqa: E731

CUP_R, ERR, BOARD = 10.0, 6.0, "#3b3f45"
COIN_TOL = 38.0 / 2 - 1.0 - CUP_R        # Coin D 38, 1 mm Rand -> 8 mm radial


# ---------------------------------------------------------------- Zahlen
def qlr(r, s):
    return abs(float(r[s + "_quer"])), abs(float(r[s + "_laengs"]))


def zaehle(rs, s, test):
    k = sum(1 for r in rs if r.get(s + "_quer") and test(r, s))
    n = sum(1 for r in rs if r.get(s + "_quer"))
    return k, n


TESTS = {
    "alt": lambda r, s: T(r[s + "_backen_frei"]),
    "schoko": lambda r, s: T(r[s + "_o0_dicht"]),
    "zelle": lambda r, s: T(r[s + "_o1_dicht"]),
    "coin": lambda r, s: math.hypot(*qlr(r, s)) <= COIN_TOL,
    "ab5": lambda r, s: max(qlr(r, s)) <= 5.0 and abs(float(r[s + "_dreh"])) <= 5.0,
    "ab8": lambda r, s: max(qlr(r, s)) <= 8.0 and abs(float(r[s + "_dreh"])) <= 5.0,
}


def p(rs, s, key):
    k, n = zaehle(rs, s, TESTS[key])
    return round(100 * k / n)


def spanne(s, key):
    a, b = sorted((p(g2b, s, key), p(g2c, s, key)))
    return "%d %%" % a if a == b else "%d–%d %%" % (a, b)


# ---------------------------------------------------------------- Zeichnungen
def cup(x, y):
    return ('<circle cx="%g" cy="%g" r="%g" fill="#4fc3f7" fill-opacity="0.13" stroke="#4fc3f7" '
            'stroke-width="0.6" stroke-dasharray="1.6 1.2"/>'
            '<circle cx="%g" cy="%g" r="%g" fill="#4fc3f7" fill-opacity="0.35" stroke="#0288d1" stroke-width="0.7"/>'
            '<circle cx="%g" cy="%g" r="1.2" fill="#0288d1"/>' % (x, y, CUP_R + ERR, x, y, CUP_R, x, y))


def pfeil(x0, y0, x1, y1):
    return ('<path d="M%g,%g Q%g,%g %g,%g" fill="none" stroke="#ffd54f" stroke-width="0.9" '
            'stroke-dasharray="2.5 1.8" marker-end="url(#spitze)"/>' % (x0, y0, (x0 + x1) / 2, min(y0, y1) - 25, x1, y1))


def tasche_seite(halb_aussen, halb_innen, tiefe_fase, boden, hoehe, rand):
    """Schnitt durch eine Tasche mit Fase (mm, y nach oben negativ)."""
    return ("M%g,0 L%g,0 L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g Z"
            % (-rand, rand, rand, -hoehe, halb_aussen, -hoehe, halb_innen, -hoehe + tiefe_fase,
               halb_innen, -boden, -halb_innen, -boden, -halb_innen, -hoehe + tiefe_fase,
               -halb_aussen, -hoehe, -rand, -hoehe))


def schoko(x, y, dreh=0.0):
    return ('<g transform="translate(%g,%g) rotate(%g)">'
            '<rect x="-23" y="-23" width="46" height="46" rx="2.5" fill="#1f7a4d" stroke="#0f4a2d" stroke-width="0.7"/>'
            '<rect x="-23" y="-7" width="46" height="14" fill="#f2e3b3"/>'
            '<text y="2.6" font-size="7" font-weight="700" text-anchor="middle" fill="#0f4a2d">MESSE</text>'
            '<path d="M-23,-15 L23,-15 M-23,15 L23,15" stroke="#0f4a2d" stroke-width="0.4" stroke-dasharray="1.2 1"/></g>'
            % (x, y, dreh))


def d_schoko():
    tray = ['<rect x="-37" y="-67" width="134" height="134" rx="5" fill="#d9d4c7" stroke="#8a8475" stroke-width="0.8"/>']
    for cx in (-4, 64):
        for cy in (-33, 33):
            tray.append('<rect x="%g" y="%g" width="62" height="62" rx="2" fill="#c3bdae" stroke="#8a8475" '
                        'stroke-width="0.5"/><rect x="%g" y="%g" width="50" height="50" rx="1.5" fill="#a9a293"/>'
                        % (cx - 31, cy - 31, cx - 25, cy - 25))
    top = ("".join(tray) + schoko(64, -33, 3) + schoko(-4, -33, -2) + schoko(-90, 22, 28)
           + cup(-90, 22) + pfeil(-82, 6, 58, 35)
           + '<text x="-90" y="-20" font-size="6.5" fill="#cfd8dc" text-anchor="middle">Lage beliebig</text>'
           + '<text x="18" y="77" font-size="6" fill="#cfd8dc" text-anchor="middle">Tray, Tasche 50 mm, Fase 6 mm</text>')
    side = ('<path d="%s" fill="#d9d4c7" stroke="#8a8475" stroke-width="0.4"/>'
            '<rect x="-23" y="-14" width="46" height="10" rx="1" fill="#1f7a4d" stroke="#0f4a2d" stroke-width="0.4"/>'
            '<text x="34" y="-14" font-size="3.4" fill="#555">Fase 6</text>'
            % tasche_seite(31, 25, 5, 4, 12, 45))
    return top, side, 1.0, 2.0


def d_zelle():
    def zelle(x, y, dreh=0.0):
        return ('<g transform="translate(%g,%g) rotate(%g)">'
                '<rect x="-30" y="-20" width="60" height="40" rx="2" fill="#1e63b5" stroke="#0d3c73" stroke-width="0.7"/>'
                '<rect x="-24" y="-8" width="48" height="16" fill="#fff"/>'
                '<text y="-1" font-size="5" font-weight="700" text-anchor="middle" fill="#0d3c73">3,7 V Li-Ion</text>'
                '<text y="5.5" font-size="3.6" text-anchor="middle" fill="#333">SN 40217 · DUMMY</text>'
                '<rect x="-30" y="-14" width="3" height="8" fill="#c62828"/><rect x="-30" y="6" width="3" height="8" fill="#222"/>'
                '</g>' % (x, y, dreh))
    frame = ['<rect x="9" y="-60" width="82" height="120" rx="4" fill="#9aa3ab" stroke="#4f5a63" stroke-width="0.8"/>']
    for cy in (-28, 28):
        frame.append('<rect x="15" y="%g" width="70" height="50" rx="2" fill="#87909a" stroke="#4f5a63" stroke-width="0.5"/>'
                     '<rect x="18" y="%g" width="64" height="44" rx="1.5" fill="#6f7882"/>' % (cy - 25, cy - 22))
    top = ("".join(frame) + zelle(50, -28, 2) + zelle(-62, 18, -24) + cup(-62, 18) + pfeil(-55, 0, 44, 30)
           + '<text x="-62" y="-14" font-size="6" fill="#cfd8dc" text-anchor="middle">Lage beliebig</text>'
           + '<text x="50" y="70" font-size="6" fill="#cfd8dc" text-anchor="middle">Modulrahmen</text>')
    side = ('<path d="%s" fill="#9aa3ab" stroke="#4f5a63" stroke-width="0.4"/>'
            '<rect x="-30" y="-15" width="60" height="12" rx="1" fill="#1e63b5" stroke="#0d3c73" stroke-width="0.4"/>'
            % tasche_seite(35, 32, 3, 3, 10, 41))
    return top, side, 1.15, 2.0


def d_coin():
    top = ('<rect x="14" y="-27" width="54" height="54" rx="6" fill="#26a69a" stroke="#00695c" stroke-width="0.7"/>'
           '<circle cx="41" cy="0" r="23" fill="#1f8e84" stroke="#00695c" stroke-width="0.5"/>'
           '<circle cx="41" cy="0" r="20" fill="#17766e"/>'
           '<text x="41" y="33" font-size="4.5" text-anchor="middle" fill="#cfd8dc">Schale liegt fest</text>'
           '<g transform="translate(-38,4)"><circle r="19" fill="#f5f5f5" stroke="#999" stroke-width="0.6"/>'
           '<path d="M-6,-5 Q0,-11 6,-5 M-4,-2 Q0,-6 4,-2 M-2,1 Q0,-1 2,1" fill="none" stroke="#26a69a" stroke-width="0.9"/>'
           '<text y="10" font-size="4.2" text-anchor="middle" fill="#333">tap me</text></g>'
           + cup(-38, 4) + pfeil(-30, -10, 36, -4))
    side = ('<path d="%s" fill="#26a69a" stroke="#00695c" stroke-width="0.35"/>'
            '<rect x="-19" y="-5.5" width="38" height="3" rx="0.8" fill="#f5f5f5" stroke="#999" stroke-width="0.3"/>'
            % tasche_seite(23, 20, 2, 2.5, 6, 27))
    return top, side, 1.55, 3.0


def svg(draw):
    top, side, s_top, s_side = draw()
    w, h = 270, 214
    cid = "c" + draw.__name__
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, sans-serif">'
            '<defs><marker id="spitze" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="5" markerHeight="5" orient="auto">'
            '<path d="M0,0 L6,3 L0,6Z" fill="#ffd54f"/></marker></defs>'
            '<clipPath id="%s"><rect x="0" y="0" width="%d" height="160" rx="6"/></clipPath>'
            '<rect x="0" y="0" width="%d" height="160" rx="6" fill="%s"/>'
            '<g clip-path="url(#%s)"><g transform="translate(135,80) scale(%g)">%s</g></g>'
            '<line x1="10" y1="204" x2="260" y2="204" stroke="#8d8d8d" stroke-width="1"/>'
            '<g transform="translate(135,204) scale(%g)">%s</g>'
            '<g transform="translate(212,150)"><line x1="0" y1="0" x2="%g" y2="0" stroke="#fff" stroke-width="2"/>'
            '<text x="%g" y="-4" font-size="8" fill="#fff" text-anchor="middle">20 mm</text></g>'
            '<text x="8" y="13" font-size="8" fill="#cfd8dc">Draufsicht</text>'
            '<text x="8" y="174" font-size="8" fill="#777">Schnitt durch die Ablage</text>'
            '</svg>' % (w, h, cid, w, w, BOARD, cid, s_top, top, s_side, side, 20 * s_top, 10 * s_top))


# ---------------------------------------------------------------- Streubild
def streubild(stufe, titel):
    W, H, S = 330, 322, 6.5
    cx, cy = 165, 140

    def rect(hl, hq, farbe, strich, text, unten=False, rechts=False):
        x0, y0, x1, y1 = cx - hl * S, cy - hq * S, cx + hl * S, cy + hq * S
        tx, anchor = (x1 - 3, "end") if rechts else (x0 + 3, "start")
        ty = y1 + 9 if unten else y0 + 10
        return ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='none' stroke='%s' stroke-width='1.4' "
                "stroke-dasharray='%s'/><text x='%.1f' y='%.1f' fill='%s' font-size='8.5' text-anchor='%s'>%s</text>"
                % (x0, y0, x1 - x0, y1 - y0, farbe, strich, tx, ty, farbe, anchor, text))

    out = ["<svg viewBox='0 0 %d %d' width='%d' height='%d' xmlns='http://www.w3.org/2000/svg' "
           "font-family='Segoe UI, sans-serif'>" % (W, H, W, H)]
    out.append("<rect x='0' y='0' width='%d' height='%d' fill='#fafafa' stroke='#ddd'/>" % (W, 2 * cy))
    out.append("<rect x='0' y='%.1f' width='%d' height='%.1f' fill='#f4c7c3' opacity='0.55'/>"
               % (cy - 2.45 * S, W, 2 * 2.45 * S))
    out.append("<rect x='6' y='%d' width='12' height='8' fill='#f4c7c3'/><text x='22' y='%d' fill='#a33' "
               "font-size='8.5'>Parallelgreifer: Spiel quer ±2,45 mm</text>" % (2 * cy - 14, 2 * cy - 7))
    out.append(rect(5, 5, "#2a7", "4 2", "Ablage ±5", unten=True))
    out.append(rect(8, 8, "#2a7", "", "Fangfase ±8"))
    out.append(rect(12, 12, "#36c", "", "Sauger auf Schoko ±12"))
    out.append(rect(18.5, 8.9, "#a6c", "6 3", "Zelle ±18,5 × ±8,9", unten=True, rechts=True))
    for r in sub:
        if not r.get(stufe + "_quer"):
            continue
        q, l = float(r[stufe + "_quer"]), float(r[stufe + "_laengs"])
        x, y = cx + l * S, cy - q * S
        if 0 <= x <= W and 0 <= y <= 2 * cy:
            farbe = "#222" if T(r[stufe + "_backen_frei"]) else "#d33"
            out.append("<circle cx='%.1f' cy='%.1f' r='2.6' fill='%s' opacity='0.8'/>" % (x, y, farbe))
    out.append("<line x1='%d' y1='0' x2='%d' y2='%d' stroke='#999' stroke-width='0.6'/>" % (cx, cx, 2 * cy))
    out.append("<line x1='0' y1='%d' x2='%d' y2='%d' stroke='#999' stroke-width='0.6'/>" % (cy, W, cy))
    out.append("<text x='%d' y='%d' font-size='10' text-anchor='middle'>längs [mm] (lange Seite), hoch: quer [mm]</text>"
               % (cx, 2 * cy + 13))
    out.append("<text x='%d' y='%d' font-size='11' font-weight='600' text-anchor='middle'>%s</text>"
               % (cx, 2 * cy + 27, titel))
    for v in (-20, -10, 10, 20):
        out.append("<text x='%.1f' y='%d' font-size='8' fill='#777' text-anchor='middle'>%d</text>"
                   % (cx + v * S, cy + 10, v))
        out.append("<text x='%d' y='%.1f' font-size='8' fill='#777'>%d</text>" % (cx + 3, cy - v * S + 3, v))
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- Inhalt
KANDIDATEN = [
    dict(rang="1", art="Industrie", name="Batteriezellen-Dummy in Modulrahmen", draw=d_zelle,
         warum=["Zellen in ein Modul setzen ist eine echte Montageaufgabe aus der Batteriefertigung.",
                "Fast so groß wie das bisherige Bauteil (60 × 40 × 12 mm). Dieselben Lagen lassen sich mit Sauger "
                "fahren, damit ist der Vergleich Parallelgreifer gegen Sauger direkt.",
                "Gedruckt, matt, mit Etikett: Die Kamera hat Kanten, auch ganz unten.",
                "Um 180° symmetrisch: Für den Griff zählt die Drehung nicht, für den Rahmen reicht ±5°."],
         zahlen="Saugbereich ±18,5 mm längs, ±8,9 mm quer. Griff nach alten Fahrten %s (Policy allein), Ablage mit "
                "±8 mm Fangbereich %s." % (spanne("policy", "zelle"), spanne("policy", "ab8")),
         offen="Gewicht durch Füllung festlegen (z. B. 40–60 g wie eine kleine Zelle). Etikett mit Kanten und Text."),
    dict(rang="2", art="Messe", name="Schoko-Minis ins Tray sortieren", draw=d_schoko,
         warum=["Gäste bekommen die Tafel mit: Die Anwendung erklärt sich von selbst und zieht Leute an.",
                "Flach und quadratisch: Die Drehung muss nur auf 90° stimmen, die Auto-Aufnahme legt sie selbst um.",
                "Bedruckte Verpackung gibt der Kamera Kanten und Muster. Der Sauger saugt dauernd, Folie und Knicke "
                "stören deshalb kaum.",
                "Gleiche Policy-Aufgabe wie die Zelle: flach greifen, geteacht ablegen."],
         zahlen="Saugbereich ±12 mm je Achse. Griff nach alten Fahrten %s, Ablage mit ±8 mm Fangbereich %s."
                % (spanne("policy", "schoko"), spanne("policy", "ab8")),
         offen="Produkt wählen, z. B. quadratische Minis mit etwa 46 × 46 mm und 17 g (Maße und Höhe nachmessen). "
               "Glanz der Folie im Kamerabild prüfen. Für die Aufnahme dieselben Tafeln immer wieder verwenden."),
    dict(rang="Reserve", art="Messe · Funktion", name="NFC-Coin in feste Schale einlegen", draw=d_coin,
         warum=["Der Gast nimmt einen funktionierenden Anhänger mit und tippt mit dem Handy drauf.",
                "Die Schale liegt fest, nur der Coin wird eingelegt. Ein fertiger Coin mit ⌀ 38 mm ist groß genug.",
                "Rund: Die Drehung spielt weder für den Griff noch für die Ablage eine Rolle."],
         zahlen="Saugbereich 8 mm um die Mitte. Griff nach alten Fahrten %s (Policy allein), %s mit Endabstieg."
                % (spanne("policy", "coin"), spanne("ea12", "coin")),
         offen="Erst nach Zelle oder Schoko. Fotos auf dem Chip sind verworfen, der Chip trägt nur einen Link."),
]


def karte(k):
    return ("<div class='karte'><div class='kopf'><span class='rang'>%s</span><span class='art'>%s</span>"
            "<b>%s</b></div><div class='inhalt'><div class='bild'>%s</div><div class='text'><ul>%s</ul>"
            "<p><b>Zahlen:</b> %s</p><p><b>Offen:</b> %s</p></div></div></div>"
            % (k["rang"], k["art"], k["name"], svg(k["draw"]), "".join("<li>%s</li>" % w for w in k["warum"]),
               k["zahlen"], k["offen"]))


def ergebnis_tabelle():
    z = ["<table><tr><th>30.11., je 50 Lagen</th><th>Parallel&shy;greifer frei</th><th>Sauger auf Zelle</th>"
         "<th>Sauger auf Schoko</th><th>Sauger auf Coin</th><th>Ablage ±5 mm</th><th>Ablage ±8 mm</th></tr>"]
    for name, rs, s in (("G2b, Policy bis zum Griff", g2b, "policy"), ("G2c, Policy bis zum Griff", g2c, "policy"),
                        ("G2b, Endabstieg ab 12 mm", g2b, "ea12"), ("G2c, Endabstieg ab 12 mm", g2c, "ea12")):
        z.append("<tr><td>%s</td>%s</tr>" % (name, "".join(
            "<td>%s%d %%%s</td>" % ("<b>" if key != "alt" else "", p(rs, s, key), "</b>" if key != "alt" else "")
            for key in ("alt", "zelle", "schoko", "coin", "ab5", "ab8"))))
    z.append("</table>")
    return "".join(z)


def alle(key, s):
    k, n = zaehle(rows, s, TESTS[key])
    return "%d %%" % round(100 * k / n)


CSS = """
@page { size: A4; margin: 13mm 13mm 13mm 13mm; }
body { font-family: 'Segoe UI', sans-serif; font-size: 10pt; color: #222; line-height: 1.36; }
h1 { font-size: 17pt; margin: 0 0 2px 0; } h2 { font-size: 12.5pt; margin: 14px 0 6px; border-bottom: 1px solid #ccc; }
h3 { font-size: 10.5pt; margin: 9px 0 3px; }
.hinweis { background: #fff4d6; border-left: 4px solid #e0a800; padding: 5px 10px; margin: 7px 0; }
.kern { background: #e8f1fb; border-left: 4px solid #36c; padding: 6px 10px; margin: 7px 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 4px 0 8px; }
th, td { border: 1px solid #ccc; padding: 3px 5px; text-align: left; } th { background: #f0f0f0; }
.bilder { display: flex; gap: 10px; justify-content: center; page-break-inside: avoid; }
.klein { font-size: 8.6pt; color: #555; }
ul { margin: 3px 0 5px 16px; padding: 0; } li { margin: 2px 0; }
.seite { page-break-before: always; }
.karte { border: 1px solid #ccc; border-radius: 6px; margin: 8px 0; page-break-inside: avoid; }
.kopf { background: #f3f3f3; padding: 5px 9px; border-bottom: 1px solid #ddd; font-size: 11pt; }
.rang { display: inline-block; background: #36c; color: #fff; border-radius: 10px; padding: 0 8px; margin-right: 6px; font-size: 9pt; }
.art { color: #666; font-size: 9pt; margin-right: 8px; }
.inhalt { display: flex; gap: 10px; padding: 7px 9px; }
.bild { flex: 0 0 270px; } .bild svg { width: 270px; height: auto; }
.text { flex: 1; font-size: 9.4pt; } .text p { margin: 4px 0; }
ol { margin: 3px 0 5px 18px; padding: 0; }
"""

html = """<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<title>Sauggreifer: Top-Kandidaten und Ansatz</title><style>%(css)s</style></head><body>
<h1>Sauggreifer: Top-Kandidaten und Ansatz</h1>
<div class="klein">Stand 2026-12-03 · Grundlage für die Besprechung mit dem Betreuer · Teil der Objektauswahl Sauggreifer</div>
<div class="hinweis"><b>Nicht Teil des aktuellen Projekts.</b> Diese Planung gehört zu einem Folgeprojekt mit Sauger und
geht nicht in den Abschlussbericht ein. Die Zahlen stammen aus vorhandenen Fahrten, im Projekt wurde nichts geändert.</div>

<div class="kern"><b>Kurzfassung</b><ul>
<li><b>Objekte:</b> Batteriezellen-Dummy (Industrie) und Schoko-Minis im Tray (Messe). Beide sind dieselbe Policy-Aufgabe:
ein flaches Teil greifen und an einer geteachten Stelle ablegen. Reserve: NFC-Coin in fester Schale.</li>
<li><b>Sauger statt Backen:</b> Mit den alten Fahrten nachgerechnet greift die Policy allein in %(griff)s der Fälle statt
60–66 %%. Der Engpass wird die Ablage, ein Fangbereich von ±8 mm reicht für %(ab8)s.</li>
<li><b>Ansatz:</b> Rauschen bis kurz über die Oberfläche, damit unten Korrekturen in den Daten stehen. Weitwinkel-Objektiv
an der Hand. Aufsetzen und Anheben in die Demos aufnehmen. Real-Time Chunking (RTC) statt Mitteln und Glätten.</li>
</ul></div>

<h2>1 Top-Kandidaten</h2>
%(karten)s
<p class="klein">Blauer Kreis: Sauger ⌀ 20 mm (Annahme). Gestrichelter Ring: plus 6 mm, die 90-%%-Streuung der bisherigen Policy.
Aus der Ideensammlung mit 14 Ansätzen bleiben der Untersetzer mit Logo-Einleger und der Käse als Druckmodell gute Alternativen.
Tic-Tac-Toe braucht eine Zugplanung, die nicht zu BC passt. Banane und das Endress+Hauser-Teil sind vorerst zurückgestellt.</p>
<p><b>Vorschlag zur Reihenfolge:</b> zuerst die Zelle. Sie ist dem alten Bauteil am ähnlichsten und zeigt sauber, was der
Sauger allein bringt. Danach die Schoko mit derselben Kette, als Messe-Anwendung.</p>

<h2>2 Was die alten Fahrten für den Sauger vorhersagen</h2>
<p>Die 405 Vergleichsfahrten vom 24. bis 30.11. werden noch einmal bewertet, diesmal mit einer Sauger-Prüfung statt der
Backen-Prüfung. Bewertet wird dieselbe Stelle wie in der Nachrechnung vom 02.12.: die Griffstelle der Policy und der
senkrechte Endabstieg ab 12 mm. Angenommen ist, dass die Policy beim neuen Objekt denselben Lagefehler macht. Der Sauger
sitzt dicht, wenn sein Rand ganz auf der Fläche liegt (1 mm Rand abgezogen). Ablegbar heißt: Versatz je Achse höchstens
5 bzw. 8 mm und Drehung höchstens 5°.</p>
%(tabelle)s
<p class="klein">Über alle 405 Fahrten (auch frühe Modelle und Läufe ohne Glättung): Parallelgreifer frei %(a_alt)s,
Sauger auf Schoko %(a_schoko)s, auf Zelle %(a_zelle)s. Was auch mit Sauger nicht greift, sind Abbrüche weit vom Objekt,
keine knappen Fälle.</p>
<div class="bilder">%(bild_policy)s %(bild_ea)s</div>
<p class="klein">Versatz der Griffstelle gegen die Objektmitte, 30.11., G2b und G2c. Rot: Backen hätten aufgesetzt, schwarz:
Parallelgreifer frei. Fast alle Punkte liegen im Saugbereich, einige außerhalb von ±5 mm. Die Drehung liegt immer unter 5°.</p>

<h2>3 Ansatz für Aufnahme und Policy</h2>
<h3>a) Rauschen bis kurz über die Oberfläche</h3>
<ul>
<li>Bisher endete das Rauschen 2 cm über dem Bauteil, weil die Backen sonst aufgesetzt hätten. Deshalb fehlten unten die
Korrekturen und genau dort war die Policy ungenau. Das ist die zentrale Lehre aus dem bisherigen Projekt.</li>
<li>Der Sauger setzt nur von oben auf. Ein seitlicher Versatz kurz über der Fläche trifft nichts. Das Rauschen kann bis
3–5 mm über die Oberfläche reichen und der Planer korrigiert dort zurück.</li>
<li>Gewinnen würde vor allem die Ablage. Heute liegt die Streuung (p90) bei etwa 6 mm mit der Policy allein. Unter 5 mm
passt fast jedes Teil in eine Tasche mit Fase. Der geplante Endabstieg könnte dann ganz entfallen.</li>
</ul>
<h3>b) Weitwinkel- oder Fisheye-Objektiv an der Hand</h3>
<ul>
<li>Die Handgelenkkamera ist heute sehr dunkel, die Verstärkung steht am Anschlag. Ein lichtstärkeres Objektiv
(Fisheye oder das der Szenenkamera) löst das direkt.</li>
<li>Ein weiter Blickwinkel hält die Kanten des Objekts auch ganz unten im Bild. Mit dem jetzigen Objektiv sieht die Kamera
kurz über der Fläche nur noch die Oberseite und damit keinen Versatz.</li>
<li>Die Verzerrung stört nicht, wenn Aufnahme und Betrieb dasselbe Objektiv nutzen. Prüfen: Naheinstellgrenze bei
1–3 cm und dass der Sauger die Kanten nicht verdeckt.</li>
</ul>
<h3>c) Aufsetzen und Anheben in die Demos aufnehmen</h3>
<ul>
<li>Die Demos laufen über den Griff hinaus bis zum Anheben, gern auch mit Transport. An der Aufnahme ändert sich wenig.
Aus denselben Daten lassen sich beide Varianten trainieren: bis zum Aufsetzen (dann zeigt der Greiferkanal „fertig“ und
der Planer übernimmt) oder mit Anheben. Was nicht gebraucht wird, wird weggeschnitten.</li>
<li>Beim Anheben ändert sich das Bild deutlich: Das Teil bleibt fest vor der Kamera, der Tisch fällt weg. Hängt das Teil
nicht, bleibt es sichtbar liegen. Die Policy bekommt damit eine klare Rückmeldung aus dem Bild.</li>
<li>Kurz vor dem Anheben, beim Aufsetzen und Ansaugen, ändert sich das Bild dagegen wenig. Wann gestartet wird, lernt
die Policy aus der Wartezeit in den Demos. Sicherer ist ein Vakuumschalter, dessen Signal in den Zustand der Policy geht.</li>
<li>Bisher hat die Policy nie „schließen“ vorhergesagt, weil die Fahrten über dem Bauteil endeten. Mit dem Sauger darf
sie bis zum Kontakt fahren und erreicht die Stelle, an der das Signal kommt.</li>
</ul>
<h3>d) Real-Time Chunking (RTC)</h3>
<ul>
<li>Heute wird jeder Aktionsblock nur aus den aktuellen Bildern vorhergesagt. Überlappende Blöcke werden gemittelt und
geglättet. Ein Ja/Nein-Kanal wie „saugen“ verwischt dabei.</li>
<li>RTC erzeugt den neuen Block so, dass er die schon festgelegten Schritte fortsetzt. Steht dort „saugen“ oder „anheben“,
baut der nächste Block darauf auf. Die Policy bleibt bei ihrer Entscheidung, das hilft auch gegen Pendeln.</li>
<li>Die Vorhersage dauert an der Anlage 101 ms, das sind 2 Takte bei 15 Hz. RTC friert genau diese Schritte ein. Damit
wären auch mehr DDIM-Schritte wieder nutzbar.</li>
</ul>

<h2>4 Was das Projekt klärt</h2>
<p>Diese Punkte sind kein Auswahlkriterium, sie werden im Projekt herausgefunden: Verrutschen beim Aufsetzen, Anspringen
leichter Teile an den Sauger, Kippen bei Griff nahe am Rand, Ablösen trotz Dauersaugen (Abblasen?), Glanz der Folie im
Bild. Die Nachrechnung oben ist eine Abschätzung mit der alten Policy und keine Messung. Jedes Modell fuhr je Lage nur
einmal, bei 50 Lagen sind die Unsicherheiten etwa ±10 Prozentpunkte.</p>

<h2>5 Punkte für die Besprechung</h2>
<ol>
<li><b>Objekt:</b> Zelle zuerst und dann Schoko, oder gleich die Schoko als Messe-Anwendung?</li>
<li><b>Sauger:</b> Typ und Durchmesser, gibt es einen Vakuumschalter, lässt sich abblasen?</li>
<li><b>Kamera:</b> Objektivwechsel an der Hand (Fisheye oder Szenenkamera-Objektiv), dazu Licht am Greifer.</li>
<li><b>Umfang:</b> Anheben in den Demos und RTC als eigener Schritt, getrennt messbar gegen Mitteln und Glätten.</li>
<li><b>Vergleich:</b> Parallelgreifer gegen Sauger auf denselben Lagen als Ergebnis des Projekts?</li>
</ol>
<p class="klein">Skripte im selben Ordner: sauger_nachrechnung.py (Bewertung, sauger_fahrten.csv, sauger_tabellen.md) und
sauger_bericht_erzeugen.py (dieses Dokument). Beide nutzen die Nachrechnung vom 02.12. und ändern nichts im Projekt.</p>
</body></html>""" % {
    "css": CSS,
    "griff": "98–100 %",
    "ab8": spanne("policy", "ab8") + " (Policy allein) bzw. " + spanne("ea12", "ab8") + " (mit Endabstieg)",
    "karten": "".join(karte(k) for k in KANDIDATEN),
    "tabelle": ergebnis_tabelle(),
    "a_alt": alle("alt", "policy"), "a_schoko": alle("schoko", "policy"), "a_zelle": alle("zelle", "policy"),
    "bild_policy": streubild("policy", "Policy bis zum Griff"),
    "bild_ea": streubild("ea12", "Endabstieg ab 12 mm"),
}
Path(sys.argv[1]).write_text(html, encoding="utf-8")
print("geschrieben:", sys.argv[1])
