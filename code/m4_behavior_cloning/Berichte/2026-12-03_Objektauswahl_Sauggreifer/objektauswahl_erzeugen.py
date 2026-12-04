# -*- coding: utf-8 -*-
"""Erzeugt die Ideensammlung 'Neues Objekt fuer den Sauggreifer' als HTML (danach PDF per Edge)."""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
S = 1.6          # px je mm in den Zeichnungen
CUP_R = 10.0     # Annahme Saugnapf d 20 mm
ERR = 6.0        # Lagefehler Policy (Anlagentest var_C2: 2-6 mm)
BOARD = "#3b3f45"


def cup(x, y):
    return ('<circle cx="%g" cy="%g" r="%g" fill="#4fc3f7" fill-opacity="0.13" stroke="#4fc3f7" '
            'stroke-width="0.5" stroke-dasharray="1.6 1.2"/>'
            '<circle cx="%g" cy="%g" r="%g" fill="#4fc3f7" fill-opacity="0.35" stroke="#0288d1" stroke-width="0.6"/>'
            '<circle cx="%g" cy="%g" r="1" fill="#0288d1"/>'
            % (x, y, CUP_R + ERR, x, y, CUP_R, x, y))


def jig(x0, y0, s, e, r=6.5):
    """Puzzleteil, Kanten oben/rechts/unten/links: 1 Nase raus, -1 Nase rein, 0 gerade."""
    p = ["M%g,%g" % (x0, y0)]
    corners = [(x0, y0), (x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s), (x0, y0)]
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[i + 1]
        if e[i]:
            dx, dy = (bx - ax) / s, (by - ay) / s
            mx, my = (ax + bx) / 2, (ay + by) / 2
            p.append("L%g,%g" % (mx - dx * r, my - dy * r))
            p.append("A%g,%g 0 1 %d %g,%g" % (r, r, 1 if e[i] > 0 else 0, mx + dx * r, my + dy * r))
        p.append("L%g,%g" % (bx, by))
    return " ".join(p) + "Z"


def poly(pts):
    return "M" + " L".join("%g,%g" % p for p in pts) + "Z"


# ---------- Zeichnungen: (Draufsicht in mm um 0,0 / Seitenansicht in mm, y nach oben negativ) ----------
def d_ref():
    top = ('<path d="%s" fill="#8e5bd6" stroke="#5b3a91" stroke-width="0.6"/>'
           % poly([(-30, -20), (22, -20), (30, -12), (30, 20), (-30, 20)]) + cup(0, 0))
    side = ('<rect x="-30" y="-15" width="60" height="15" fill="#8e5bd6" stroke="#5b3a91" stroke-width="0.5"/>'
            '<circle cx="-8" cy="-7.5" r="5" fill="#222"/><rect x="10" y="-11" width="12" height="6" fill="#fff"/>'
            '<text x="16" y="-7" font-size="3.4" text-anchor="middle" fill="#000">12345</text>')
    return top, side


def d_coaster():
    house = [(-20, 20), (20, 20), (20, -6), (0, -22), (-20, -6)]
    recess = " ".join("%g,%g" % (x * 0.98 - 32, y * 0.98) for x, y in house)
    top = ('<circle cx="-32" cy="0" r="45" fill="#efe6d4" stroke="#b9a785" stroke-width="0.6"/>'
           '<polygon points="%s" fill="#c9b994" stroke="#8d7b55" stroke-width="0.5" stroke-dasharray="1.5 1"/>'
           '<g transform="translate(52,0)"><path d="%s" fill="#e4572e" stroke="#a63a1b" stroke-width="0.6"/>'
           '<text x="0" y="8" font-size="8" font-weight="700" text-anchor="middle" fill="#fff">LOGO</text></g>'
           % (recess, poly(house)) + cup(52, 2))
    side = ('<path d="M-77,0 L13,0 L13,-6 L-12,-6 L-12,-3 L-52,-3 L-52,-6 L-77,-6Z" fill="#efe6d4" stroke="#8d7b55" stroke-width="0.5"/>'
            '<rect x="32" y="-4" width="40" height="4" fill="#e4572e" stroke="#a63a1b" stroke-width="0.5"/>')
    return top, side


def d_nfc():
    shell = ('<rect x="-26" y="-17" width="52" height="34" rx="7" fill="#26a69a" stroke="#00695c" stroke-width="0.6"/>'
             '<circle cx="-18" cy="0" r="3.2" fill="%s"/>'
             '<text x="7" y="12.5" font-size="4" text-anchor="middle" fill="#e0f2f1">NFC · tap me</text>' % BOARD)
    top = ('<g transform="translate(-22,0)">%s'
           '<circle cx="7" cy="-2" r="12.5" fill="none" stroke="#004d40" stroke-width="0.5" stroke-dasharray="1.4 1"/></g>'
           '<g transform="translate(48,-20)"><circle r="12.5" fill="#fafafa" stroke="#999" stroke-width="0.5"/>'
           '<rect x="-6" y="-6" width="12" height="12" fill="none" stroke="#c49a2c" stroke-width="0.8"/>'
           '<rect x="-1.5" y="-1.5" width="3" height="3" fill="#333"/></g>'
           '<g transform="translate(48,22)"><circle r="13.5" fill="#80cbc4" stroke="#00695c" stroke-width="0.5"/>'
           '<text y="1.5" font-size="3.6" text-anchor="middle" fill="#004d40">Deckel</text></g>'
           % shell + cup(-15, -2))
    side = ('<rect x="-48" y="-5" width="52" height="5" rx="1" fill="#26a69a" stroke="#00695c" stroke-width="0.5"/>'
            '<rect x="-27.5" y="-5" width="25" height="2" fill="#004d40"/>'
            '<rect x="35.5" y="-1" width="25" height="1" fill="#fafafa" stroke="#999" stroke-width="0.3"/>')
    return top, side


def d_puzzle():
    s, g = 45, 1.0
    cols = ["#5c6bc0", "#7986cb", "#3f51b5", "#9fa8da"]
    edges = [(0, 1, -1, 0), (0, 0, 1, -1), (1, -1, 0, 0), (-1, 0, 0, 1)]
    pos = [(-s - g, -s - g), (g, -s - g), (-s - g, g), (g, g)]
    top = ""
    for (x0, y0), e, c in zip(pos, edges, cols):
        top += '<path d="%s" fill="%s" stroke="#1a237e" stroke-width="0.6"/>' % (jig(x0, y0, s, e), c)
    top += ('<text x="0" y="5" font-size="14" font-weight="800" text-anchor="middle" fill="#fff" '
            'fill-opacity="0.85">LOGO</text>') + cup(-23.5, -25)
    side = '<rect x="-46" y="-6" width="92" height="6" fill="#5c6bc0" stroke="#1a237e" stroke-width="0.5"/>' \
           '<line x1="0" y1="-6" x2="0" y2="0" stroke="#1a237e" stroke-width="0.5"/>'
    return top, side


def d_button():
    top = ('<defs><radialGradient id="dome" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#fff59d"/>'
           '<stop offset="0.55" stop-color="#ffb300"/><stop offset="1" stop-color="#e65100"/></radialGradient></defs>'
           '<circle r="28" fill="url(#dome)" stroke="#bf360c" stroke-width="0.6"/>'
           '<circle r="20" fill="none" stroke="#fff" stroke-width="1"/>'
           '<text y="-4" font-size="6" font-weight="700" text-anchor="middle" fill="#4e342e">ICH WAR</text>'
           '<text y="5" font-size="6" font-weight="700" text-anchor="middle" fill="#4e342e">AM STAND</text>'
           '<text y="14" font-size="5" text-anchor="middle" fill="#4e342e">&#9733;</text>' + cup(0, 0))
    side = ('<path d="M-28,0 L-28,-3 C-20,-9 20,-9 28,-3 L28,0Z" fill="#ffb300" stroke="#bf360c" stroke-width="0.5"/>'
            '<rect x="-24" y="-1.2" width="48" height="1.2" fill="#555"/>')
    return top, side


def d_ttt():
    grid = ""
    for k in (-25, 25):
        grid += ('<line x1="%g" y1="-75" x2="%g" y2="75" stroke="#cfd8dc" stroke-opacity="0.35" stroke-width="1.2"/>'
                 '<line x1="-75" y1="%g" x2="75" y2="%g" stroke="#cfd8dc" stroke-opacity="0.35" stroke-width="1.2"/>'
                 % (k, k, k, k))
    top = (grid + '<g transform="translate(0,0)"><circle r="20" fill="#fafafa" stroke="#90a4ae" stroke-width="0.6"/>'
           '<path d="M-8,-8 L8,8 M8,-8 L-8,8" stroke="#e53935" stroke-width="3" stroke-linecap="round"/></g>'
           '<g transform="translate(50,0)"><circle r="20" fill="#fafafa" stroke="#90a4ae" stroke-width="0.6"/>'
           '<circle r="8.5" fill="none" stroke="#1e88e5" stroke-width="3"/></g>'
           '<g transform="translate(-50,0)"><circle r="20" fill="#fafafa" stroke="#90a4ae" stroke-width="0.6"/>'
           '<circle r="8.5" fill="none" stroke="#1e88e5" stroke-width="3"/></g>' + cup(0, 0))
    side = '<rect x="-20" y="-6" width="40" height="6" rx="1.5" fill="#fafafa" stroke="#90a4ae" stroke-width="0.5"/>'
    return top, side


def d_cheese():
    outline = "M-40,0 L40,-32 Q48,0 40,32 Z"
    holes = [(-18, 1, 3.5), (28, -20, 4.5), (31, 18, 3.8), (-30, -1, 2.2), (0, 13, 2.5)]
    top = ('<path d="%s" fill="#f6c945" stroke="#c79100" stroke-width="0.6"/>'
           '<path d="M40,-32 Q48,0 40,32 L37,30 Q44,0 37,-30Z" fill="#e6a817"/>' % outline
           + "".join('<circle cx="%g" cy="%g" r="%g" fill="#d9a520" stroke="#b07f00" stroke-width="0.4"/>' % h
                     for h in holes) + cup(14, -2))
    side = ('<rect x="-40" y="-25" width="85" height="25" fill="#f6c945" stroke="#c79100" stroke-width="0.5"/>'
            '<rect x="41" y="-25" width="4" height="25" fill="#e6a817"/>'
            '<ellipse cx="-15" cy="-9" rx="3" ry="4" fill="#d9a520"/><ellipse cx="20" cy="-16" rx="4" ry="5" fill="#d9a520"/>')
    return top, side


def d_banana():
    body = "M-72,-12 Q0,52 70,-14 Q0,18 -72,-12Z"
    top = ('<path d="%s" fill="#ffe14d" stroke="#c9a400" stroke-width="0.7"/>'
           '<path d="M-72,-12 Q0,40 70,-14" fill="none" stroke="#e8c400" stroke-width="0.6"/>'
           '<path d="M70,-14 L76,-19 L78,-16 L72,-12Z" fill="#6d4c41"/>'
           '<circle cx="-72" cy="-12" r="2" fill="#4e342e"/>' % body + cup(0, 8))
    side = ('<ellipse cx="0" cy="-16" rx="74" ry="16" fill="#ffe14d" stroke="#c9a400" stroke-width="0.5"/>'
            '<line x1="-30" y1="-32" x2="30" y2="-32" stroke="#0288d1" stroke-width="0.8" stroke-dasharray="2 1"/>')
    return top, side


def d_choc():
    def zig(x, w):
        pts = []
        for i in range(9):
            pts.append((x + (w if i % 2 else 0), -16 + 4 * i))
        return pts
    left = [(-24, -16)] + [(p[0] - 0, p[1]) for p in zig(-24, 3)] + [(-20, 16), (-20, -16)]
    top = ('<rect x="-20" y="-16" width="40" height="32" fill="#5d3a1a" stroke="#3e2410" stroke-width="0.6"/>'
           '<polyline points="%s" fill="#cfa93a" stroke="#8d6e1f" stroke-width="0.4"/>'
           '<polyline points="%s" fill="#cfa93a" stroke="#8d6e1f" stroke-width="0.4"/>'
           '<rect x="-20" y="-5" width="40" height="10" fill="#cfa93a"/>'
           '<text y="2" font-size="5.5" font-weight="700" text-anchor="middle" fill="#3e2410">CHOCO</text>'
           % (" ".join("%g,%g" % p for p in [(-20, -16)] + zig(-24, 4) + [(-20, 16)]),
              " ".join("%g,%g" % p for p in [(20, -16)] + [(-px, py) for px, py in zig(-24, 4)] + [(20, 16)]))
           + '<g opacity="0.35"><rect x="32" y="-50" width="40" height="32" fill="#5d3a1a"/>'
             '<rect x="-72" y="22" width="40" height="32" fill="#5d3a1a"/></g>' + cup(0, 0))
    side = ('<path d="M-24,-0.5 L-20,-1 L-20,-6 L20,-6 L20,-1 L24,-0.5 L24,0 L-24,0Z" fill="#5d3a1a" stroke="#3e2410" stroke-width="0.4"/>')
    return top, side


def d_eh():
    top = ('<rect x="-13" y="-13" width="26" height="26" rx="2" fill="#b0bec5" stroke="#546e7a" stroke-width="0.6"/>'
           + "".join('<circle cx="%g" cy="%g" r="1.6" fill="%s"/>' % (x, y, BOARD) for x in (-9.5, 9.5) for y in (-9.5, 9.5))
           + '<circle r="8" fill="#78909c" stroke="#37474f" stroke-width="0.6"/><circle r="5.5" fill="#263238"/>'
           + "".join('<circle cx="%g" cy="%g" r="0.7" fill="#ffd54f"/>' % p for p in [(-2.5, -2.5), (2.5, -2.5), (2.5, 2.5), (-2.5, 2.5)])
           + '<rect x="-1" y="-7.6" width="2" height="1.6" fill="#263238"/>'
           + cup(0, 0)
           + '<text x="0" y="40" font-size="5" text-anchor="middle" fill="#cfd8dc">Platzhalter: Teil noch unbekannt</text>')
    side = ('<rect x="-13" y="-3" width="26" height="3" fill="#b0bec5" stroke="#546e7a" stroke-width="0.5"/>'
            '<rect x="-8" y="-17" width="16" height="14" fill="#78909c" stroke="#37474f" stroke-width="0.5"/>'
            '<rect x="-5.5" y="-26" width="11" height="9" fill="#90a4ae" stroke="#37474f" stroke-width="0.5"/>')
    return top, side


def d_cell():
    top = ('<rect x="-30" y="-20" width="60" height="40" rx="2" fill="#1e63b5" stroke="#0d3c73" stroke-width="0.6"/>'
           '<rect x="30" y="-14" width="5" height="9" fill="#c62828"/><rect x="30" y="5" width="5" height="9" fill="#212121"/>'
           '<text x="26" y="-7" font-size="5" text-anchor="end" fill="#fff">+</text>'
           '<text x="26" y="12" font-size="5" text-anchor="end" fill="#fff">&#8722;</text>'
           '<rect x="-26" y="10" width="26" height="7" fill="#fff"/>'
           '<text x="-13" y="15.3" font-size="4.2" text-anchor="middle" fill="#000">SN 40217</text>' + cup(-4, -3))
    side = ('<rect x="-30" y="-12" width="60" height="12" rx="1" fill="#1e63b5" stroke="#0d3c73" stroke-width="0.5"/>'
            '<rect x="30" y="-8" width="5" height="4" fill="#c62828"/>')
    return top, side


def d_pcb():
    top = ('<rect x="-30" y="-20" width="60" height="40" rx="4" fill="#f5f5f5" stroke="#9e9e9e" stroke-width="0.6"/>'
           + "".join('<circle cx="%g" cy="-15.5" r="1.8" fill="%s" stroke="#555" stroke-width="0.3"/>' % (x, c)
                     for x, c in zip((-24, -17, -10, -3, 4), ("#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5")))
           + '<circle cx="18" cy="2" r="10.5" fill="#bdbdbd" stroke="#616161" stroke-width="0.6"/>'
             '<text x="18" y="3.5" font-size="4" text-anchor="middle" fill="#424242">CR2032</text>'
             '<path d="M-24,12 L-16,0 L-8,12 Z" fill="none" stroke="#424242" stroke-width="0.8"/>'
             '<text x="-14" y="17.5" font-size="3.4" text-anchor="middle" fill="#424242">EUER LOGO</text>'
           + cup(-12, 1))
    side = ('<rect x="-30" y="-1.6" width="60" height="1.6" fill="#f5f5f5" stroke="#9e9e9e" stroke-width="0.4"/>'
            '<rect x="7.5" y="-5.6" width="21" height="4" fill="#bdbdbd" stroke="#616161" stroke-width="0.4"/>'
            + "".join('<rect x="%g" y="-3" width="2" height="1.4" fill="#e53935"/>' % x for x in (-25, -18, -11, -4, 3)))
    return top, side


def d_tile():
    top = ('<defs><linearGradient id="glaze" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7cc4f2"/>'
           '<stop offset="0.45" stop-color="#2f8fce"/><stop offset="1" stop-color="#1d6aa3"/></linearGradient></defs>'
           '<g opacity="0.4">'
           '<rect x="-77" y="-24" width="48" height="48" rx="2" fill="#f2f2f2"/>'
           '<rect x="29" y="-24" width="48" height="48" rx="2" fill="#26a69a"/>'
           '<rect x="-24" y="-77" width="48" height="48" rx="2" fill="#f2f2f2"/>'
           '<rect x="-24" y="29" width="48" height="48" rx="2" fill="#f2f2f2"/></g>'
           '<rect x="-24" y="-24" width="48" height="48" rx="2" fill="url(#glaze)" stroke="#0d4b78" stroke-width="0.6"/>'
           '<path d="M-24,-14 L-24,-22 A2,2 0 0 1 -22,-24 L-14,-24 Z" fill="#fff"/>'
           '<path d="M-14,-18 Q0,-24 14,-14" stroke="#fff" stroke-opacity="0.55" stroke-width="2" fill="none"/>'
           + cup(2, 2))
    side = ('<path d="M-24,0 L-24,-4.2 L-23.2,-5 L23.2,-5 L24,-4.2 L24,0Z" fill="#2f8fce" stroke="#0d4b78" stroke-width="0.4"/>'
            '<rect x="-24" y="-1.4" width="48" height="1.4" fill="#d7ccc8"/>')
    return top, side


def d_paver():
    pts = [(-25, -20.5), (-8, -20.5), (-5, -14), (5, -14), (8, -20.5), (25, -20.5),
           (25, 20.5), (8, 20.5), (5, 14), (-5, 14), (-8, 20.5), (-25, 20.5)]
    ghost = '<path d="%s" fill="#b5523b" opacity="0.35" transform="translate(%g,%g)"/>'
    top = (ghost % (poly(pts), 0, -42) + ghost % (poly(pts), 51, -21) + ghost % (poly(pts), -51, 21)
           + '<path d="%s" fill="#b5523b" stroke="#6d2a1c" stroke-width="0.6"/>' % poly(pts)
           + '<path d="M-25,-14 L-25,-20.5 L-18.5,-20.5Z" fill="#f0e0d8"/>' + cup(0, 0))
    side = ('<path d="M-25,0 L-25,-18.5 L-23,-20 L23,-20 L25,-18.5 L25,0Z" fill="#b5523b" stroke="#6d2a1c" stroke-width="0.5"/>')
    return top, side


def d_solar():
    cells = ""
    for i in range(4):
        cells += '<rect x="%g" y="-26" width="12" height="52" fill="#1d2b53" stroke="#3a4f8a" stroke-width="0.4"/>' % (-26 + 13 * i)
    lines = "".join('<line x1="-26" y1="%g" x2="26" y2="%g" stroke="#cfd8dc" stroke-width="0.5"/>' % (y, y) for y in (-13, 0, 13))
    top = ('<rect x="-30" y="-30" width="60" height="60" rx="1" fill="#fafafa" stroke="#9e9e9e" stroke-width="0.6"/>'
           + cells + lines + '<circle cx="23" cy="23" r="1.5" fill="#e53935"/>' + cup(0, 0))
    side = ('<rect x="-30" y="-3" width="60" height="3" fill="#1d2b53" stroke="#9e9e9e" stroke-width="0.4"/>'
            '<rect x="-30" y="-3" width="60" height="0.6" fill="#90caf9"/>')
    return top, side


def svg(draw, wide=False):
    top, side = draw()
    w, h = 260, 222
    cid = "c%d" % id(draw)
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">'
            '<clipPath id="%s"><rect x="0" y="0" width="%d" height="152" rx="6"/></clipPath>'
            '<rect x="0" y="0" width="%d" height="152" rx="6" fill="%s"/>'
            '<g clip-path="url(#%s)"><g transform="translate(130,76) scale(%g)">%s</g></g>'
            '<line x1="10" y1="214" x2="250" y2="214" stroke="#8d8d8d" stroke-width="1"/>'
            '<g transform="translate(130,214) scale(%g)">%s</g>'
            '<g transform="translate(200,140)"><line x1="0" y1="0" x2="%g" y2="0" stroke="#fff" stroke-width="2"/>'
            '<text x="%g" y="-4" font-size="8" fill="#fff" text-anchor="middle">20 mm</text></g>'
            '<text x="8" y="14" font-size="8" fill="#cfd8dc">Draufsicht</text>'
            '<text x="8" y="166" font-size="8" fill="#777">Seitenansicht</text>'
            '</svg>' % (w, h, cid, w, w, BOARD, cid, S, top, S, side, 20 * S, 10 * S))


# ---------- Inhalte ----------
KRIT = [("saug", "Saugen trotz Versatz"), ("flach", "Liegt flach / Auto-Aufnahme"), ("dreh", "Drehung klar"),
        ("bild", "Kamerabild"), ("konst", "Sieht immer gleich aus"), ("aufg", "Einfache Policy-Aufgabe"),
        ("messe", "Messe-Wirkung"), ("mit", "Mitbringsel"), ("aufw", "Aufwand / Kosten")]


def R(saug, flach, dreh, bild, konst, aufg, messe, mit, aufw):
    return dict(saug=saug, flach=flach, dreh=dreh, bild=bild, konst=konst, aufg=aufg, messe=messe, mit=mit, aufw=aufw)

IDEEN = [
    dict(nr="A1", grp="Messe · Montage", name="Untersetzer mit Logo-Einleger", draw=d_coaster, top=1,
         mass="Grundplatte ⌀ 90 × 6 mm mit Vertiefung, Einleger 40 × 42 × 4 mm (Hausform), mattes PLA zweifarbig",
         ablauf="Die Policy greift den Einleger irgendwo auf dem Tisch und richtet ihn aus. Eine feste geteachte Bewegung setzt ihn in die Grundplatte an fester Stelle. Der Gast nimmt den fertigen Untersetzer mit.",
         pro=["Große matte Saugfläche, der Ring mit 6 mm Versatz passt locker drauf",
              "Die Hausform macht die Drehung über 360° eindeutig wie heute die Fase. Die Demos werden nicht mehrdeutig",
              "Kräftige Farbe auf dunkler Platte, auch in der dunklen Handgelenkkamera gut zu sehen",
              "Jeder Druck sieht gleich aus, billig, Logo frei wählbar"],
         con=["Der Einleger hängt mit dem Griffversatz unter dem Sauger. Das Einsetzen braucht deshalb eine Einführschräge von 1,5 mm",
              "Die Policy muss neben der Position auch die Drehung treffen"],
         r=R(3, 3, 3, 3, 3, 2, 3, 3, 3)),
    dict(nr="A2", grp="Messe · Montage · eure Idee", name="NFC-Anhänger zum Zusammenstecken (RFID)", draw=d_nfc, top=3,
         mass="Schale 52 × 34 × 5 mm mit Öse, NFC-Chip ⌀ 25 mm (NTAG213, 13,56 MHz), Klickdeckel",
         ablauf="Die Policy holt die Schale. Chip und Deckel kommen an fester Stelle hinein, per geteachter Bewegung oder vom Gast. Der Gast tippt mit dem Handy drauf und landet auf eurer Projektseite.",
         pro=["Mitbringsel mit Funktion, jedes Handy liest NTAG-Chips ohne App",
              "Die Öse macht die Drehung eindeutig, die Schale hat eine glatte matte Saugfläche",
              "Ein USB-Leser (10–20 €) zeigt am Stand sofort, ob der Anhänger funktioniert",
              "Chips kosten etwa 0,20–0,50 € pro Stück"],
         con=["Der Chip allein (⌀ 25 mm, 1 mm dick) ist für Sauger ⌀ 20 mit 6 mm Versatz zu klein. Die Policy greift deshalb die Schale",
              "Leichtes Teil (≈ 6 g), beim Ablegen kurz abblasen"],
         r=R(3, 3, 3, 3, 3, 2, 3, 3, 2)),
    dict(nr="A3", grp="Messe · Montage", name="Logo-Puzzle aus vier Teilen", draw=d_puzzle,
         mass="4 Teile je ca. 45 × 45 × 6 mm, zusammen ein Untersetzer 90 × 90 mm",
         ablauf="Die Teile liegen verstreut. Der Roboter puzzelt das Logo zusammen, der Gast nimmt das Puzzle mit.",
         pro=["Jedes Teil ist durch seine Nasen eindeutig gedreht",
              "Puzzleteile setzt man von oben ein, das passt zum Sauger",
              "Sehr anschaulich, jeder versteht sofort, was passiert"],
         con=["Vier verschiedene Formen mit vier Zielen: die Policy muss das Teil erkennen und je Teil anders ablegen. Das sind vier Aufgaben in einem Modell und viermal so viele Demos",
              "Passung ±1 mm, die innere Nase rückt nah an die Saugzone"],
         r=R(3, 3, 3, 3, 3, 1, 3, 3, 2)),
    dict(nr="A4", grp="Messe · Mitbringsel", name="Kühlschrankmagnet-Button", draw=d_button,
         mass="⌀ 56 × 8 mm, Folie über Blech, flache Magnetrückseite",
         ablauf="Motiv wird gedruckt und gepresst. Die Policy nimmt den Button vom Tisch und legt ihn dem Gast an fester Stelle hin.",
         pro=["Folie ist dicht und glatt",
              "Flache Magnetrückseite, liegt sehr stabil",
              "Rund: die Drehung ist für den Griff egal. Die Policy lernt nur die Position, die Greifdrehung bleibt fest"],
         con=["Leicht gewölbt, besser ein Faltenbalgsauger",
              "Glänzende Folie spiegelt in der Handgelenkkamera, matte Folie nehmen",
              "Buttonmaschine 60–150 €, Rohlinge ca. 0,15 €"],
         r=R(2, 3, 3, 2, 3, 3, 3, 3, 2)),
    dict(nr="A5", grp="Messe · interaktiv", name="Tic-Tac-Toe gegen den Roboter", draw=d_ttt,
         mass="Spielsteine ⌀ 40 × 6 mm, Feld 3 × 3 mit 50 mm Raster",
         ablauf="Der Gast legt einen Stein, eine feste Bildauswertung erkennt das Feld, der Roboter setzt seinen Zug. Wer gewinnt, nimmt einen Stein mit Logo mit.",
         pro=["Interaktiv, das zieht Leute an den Stand",
              "Runde flache Steine sind ideal zum Saugen, die Drehung ist egal",
              "Weiß auf dunkler Platte, gut für beide Kameras"],
         con=["Spiellogik und Feld-Erkennung kommen als festes Programm dazu",
              "Die Policy greift nur. Das Zielfeld wechselt, das Ablegen läuft fest programmiert"],
         r=R(3, 3, 3, 3, 3, 2, 3, 2, 1)),
    dict(nr="B1", grp="Lebensmittel · eure Idee", name="Käsestück (3D-Druck-Modell)", draw=d_cheese, top=2,
         mass="Keil ca. 80 × 64 × 25 mm, gelbes PLA, Rinde an der Rückseite, Löcher außerhalb der Mitte",
         ablauf="Der Roboter legt Käsestücke in eine Verpackungsschale wie an einer Portionierlinie. Mitbringsel: ein verpackter Mini-Käse.",
         pro=["Liegt auf der großen Dreiecksfläche sehr stabil, ideal für die Auto-Aufnahme",
              "Die Keilform macht die Drehung über 360° eindeutig",
              "Knallgelb und matt, auch in der dunklen Handgelenkkamera kräftig",
              "Die Löcher geben der Handgelenkkamera Textur zum Ausrichten",
              "Ein Objekt, ein Griff: die Policy-Aufgabe bleibt wie heute"],
         con=["Löcher nur außerhalb der Saugzone drucken",
              "Echten Käse nicht für die Aufnahme nehmen. Er glänzt fettig und verändert sich"],
         r=R(3, 3, 3, 3, 3, 3, 3, 2, 3)),
    dict(nr="B2", grp="Lebensmittel · eure Idee", name="Banane", draw=d_banana,
         mass="ca. 150–190 mm lang, ⌀ 30–35 mm, gekrümmt",
         ablauf="Obst-Sortierung: der Roboter legt die Banane in eine Kiste, der Gast bekommt eine.",
         pro=["Jeder kennt sie, viel Witz am Stand",
              "Obst sortieren und verpacken ist ein echter Anwendungsfall"],
         con=["Rund und gekrümmt: kaum ebene Saugfläche, der Ring passt nicht",
              "Rollt oder kippt beim Ablegen. Die Auto-Aufnahme kennt danach die Lage nicht mehr genau",
              "Echte Bananen werden fleckig, jede ist anders gebogen. Die Bilder ändern sich von Tag zu Tag",
              "Ausweg: Druck-Banane mit abgeflachter Ober- und Unterseite (Saugstreifen ≥ 32 mm)"],
         r=R(1, 1, 2, 2, 1, 3, 3, 2, 2)),
    dict(nr="B3", grp="Lebensmittel · Mitbringsel", name="Schoko-Täfelchen in Geschenkbox", draw=d_choc,
         mass="ca. 40 × 32 × 6 mm im Flowpack, ca. 5 g",
         ablauf="Der Roboter packt vier Täfelchen in eine kleine Box, der Gast nimmt sie mit.",
         pro=["Stärkster Magnet am Stand",
              "Flach, der Aufdruck macht die Lage eindeutig",
              "Kommissionieren von Lebensmitteln ist Standard für Sauger"],
         con=["Folie mit Falten und Siegelnähten, besser Faltenbalg und Saugzone mittig",
              "Jede Folie knittert anders und glänzt. Das Kamerabild schwankt",
              "5 g klebt am Sauger, Abblasimpuls nötig"],
         r=R(2, 3, 2, 2, 2, 3, 3, 3, 3)),
    dict(nr="C1", grp="Industrie · eure Idee", name="Anschlussteil (Endress+Hauser)", draw=d_eh,
         mass="noch unbekannt. Gezeichnet als Platzhalter eine M12-Flanschdose 26 × 26 mm",
         ablauf="Montage von Feldgeräten: Teil greifen und an fester Stelle ablegen oder einsetzen.",
         pro=["Echtes Industrieteil mit Partnerbezug, starke Geschichte für Messe und Bericht"],
         con=["Steckverbinder sind meist rund, hohl oder tragen Pins mitten auf der Oberseite. Der Sauger findet dann keine geschlossene Fläche",
              "26 mm ist knapp für Sauger ⌀ 20 mit 6 mm Versatz",
              "Blankes Metall spiegelt in der Handgelenkkamera",
              "Gut geeignet, wenn das Teil eine ebene Seite hat (z. B. ein Gehäuse- oder Anschlussraumdeckel) oder eine aufgesteckte Saugkappe bekommt"],
         r=R(1, 2, 2, 2, 3, 3, 2, 1, 2)),
    dict(nr="C2", grp="Industrie · Vergleich zum Parallelgreifer", name="Batteriezellen-Dummy (prismatisch)", draw=d_cell,
         mass="60 × 40 × 12 mm, blaue Hülle, Pole an einer Stirnseite",
         ablauf="Batteriemodul-Montage: Zellen greifen und an fester Stelle in einen Modulrahmen legen.",
         pro=["Fast wie das heutige Teil: Parallelgreifer gegen Sauger lässt sich mit gleicher Pipeline direkt vergleichen",
              "Greifhöhe, Drehbereich und Fasen-Logik der Auto-Aufnahme bleiben fast gleich",
              "Pole machen die Drehung eindeutig",
              "Große ebene matte Fläche, Zellenhandling mit Vakuum ist Industriestandard"],
         con=["Wenig Mitbringsel-Wert", "Optisch nüchtern"],
         r=R(3, 3, 3, 3, 3, 3, 2, 1, 3)),
    dict(nr="C3", grp="Industrie · Elektronik", name="Platinen-Badge mit LEDs", draw=d_pcb,
         mass="60 × 40 × 1,6 mm, weiße Platine, alle Bauteile oben, Knopfzelle rechts",
         ablauf="Die Policy legt das Badge an fester Stelle ab, die LEDs leuchten. Der Gast steckt es an.",
         pro=["Lötstopplack ist glatt und dicht, Saugen ist in der Elektronikbestückung Standard",
              "Weiße Platine auf dunkler Platte, Drehung eindeutig",
              "Begehrtes Mitbringsel"],
         con=["Bauteile auf der Rückseite kippen das Teil, deshalb alles nach oben",
              "Leuchtende LEDs und glänzende Bauteile verändern das Kamerabild",
              "3–6 € pro Stück, Vorlauf für die Fertigung"],
         r=R(3, 2, 3, 2, 3, 3, 3, 3, 1)),
    dict(nr="D1", grp="Bau", name="Glasierte Mosaikfliese", draw=d_tile,
         mass="48 × 48 × 5 mm, Keramik glasiert, ca. 20 g, Baumarkt (Cent-Bereich)",
         ablauf="Fliesenleger im Kleinformat: der Roboter legt ein Pixelbild oder Logo an fester Stelle.",
         pro=["Glasur ist die ideale Saugfläche",
              "Schwer genug, löst sauber ab und verrutscht nicht",
              "Alle Fliesen sehen gleich aus und kosten fast nichts"],
         con=["Quadrat ist 90° symmetrisch. Ohne Markierung (Ecke, Punkt) werden die Demos mehrdeutig wie beim 180°-Befund vom 10.11.",
              "Glasur spiegelt im Licht, matte Fliesen nehmen",
              "Als Mitbringsel schwach"],
         r=R(3, 3, 2, 2, 3, 3, 2, 1, 3)),
    dict(nr="D2", grp="Bau", name="Verbundpflaster Doppel-T, Maßstab 1:4", draw=d_paver,
         mass="50 × 41 × 20 mm, Gipsguss oder Druck in Ziegelrot, glatte Oberseite",
         ablauf="Der Roboter verlegt eine kleine Pflasterfläche im Verband, wie ein Vakuum-Verlegegerät auf der Baustelle.",
         pro=["Vakuum-Verlegen ist ein echtes Bauverfahren",
              "Matt, gut für beide Kameras",
              "Steht sehr stabil"],
         con=["Doppel-T ist 180° symmetrisch, Fase oder Markierung nötig",
              "Grau auf grauer Platte geht nicht, also farbig",
              "Rauer Beton dichtet nicht, die Oberseite glatt ausführen"],
         r=R(2, 3, 2, 3, 3, 3, 2, 1, 3)),
    dict(nr="D3", grp="Bau · Energie", name="Mini-Solarmodul", draw=d_solar,
         mass="60 × 60 × 3 mm Epoxid oder Glas, ca. 1–3 €",
         ablauf="PV-Montage: der Roboter belegt ein Modelldach, ein Modul treibt einen Mini-Ventilator an.",
         pro=["Epoxid und Glas sind ideal zum Saugen",
              "Sichtbarer Effekt am Stand",
              "Energiethema zieht"],
         con=["Dunkelblau und spiegelnd auf dunkelgrauer Platte. Die ohnehin dunkle Handgelenkkamera sieht es schlecht",
              "Lötpads und Kabel hinten, ein Distanzrahmen ist nötig",
              "Busbars machen die Lage nur bis 180° eindeutig"],
         r=R(3, 2, 2, 1, 3, 3, 2, 2, 2)),
]


def dots(v):
    return "<span class='dots'>%s</span>" % "".join(
        '<span class="dot%s"></span>' % ("" if i < v else " off") for i in range(3))


def card(i):
    badge = '<div class="badge">Empfehlung %d</div>' % i["top"] if i.get("top") else ""
    rat = "".join('<div class="rk"><span>%s</span>%s</div>' % (lbl, dots(i["r"][k])) for k, lbl in KRIT)
    total = sum(i["r"].values())
    return ('<section class="card%s">%s<div class="hd"><span class="nr">%s</span><div><h3>%s</h3>'
            '<div class="grp">%s</div></div><div class="sum">%d/27</div></div>%s'
            '<p class="mass"><b>Maße:</b> %s</p><p><b>Ablauf:</b> %s</p>'
            '<div class="cols"><div><h4>Warum</h4><ul>%s</ul></div><div><h4>Haken</h4><ul>%s</ul></div></div>'
            '<div class="rating">%s</div></section>'
            % (" top" if i.get("top") else "", badge, i["nr"], i["name"], i["grp"], total, svg(i["draw"]),
               i["mass"], i["ablauf"], "".join("<li>%s</li>" % x for x in i["pro"]),
               "".join("<li>%s</li>" % x for x in i["con"]), rat))


def table():
    rows = ""
    for i in sorted(IDEEN, key=lambda x: -sum(x["r"].values())):
        rows += "<tr><td><b>%s</b> %s</td>%s<td class='t'>%d</td></tr>" % (
            i["nr"], i["name"], "".join("<td>%s</td>" % dots(i["r"][k]) for k, _ in KRIT), sum(i["r"].values()))
    head = "".join("<th>%s</th>" % l for _, l in KRIT)
    return "<table><tr><th>Objekt</th>%s<th>Summe</th></tr>%s</table>" % (head, rows)


ref_top, _ = d_ref()
CSS = """
@page { size: A4; margin: 12mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; color: #1d1f23; margin: 0 auto; max-width: 1100px; padding: 18px; font-size: 13px; line-height: 1.42; }
h1 { font-size: 24px; margin: 0 0 2px; } h2 { font-size: 17px; margin: 22px 0 8px; border-bottom: 2px solid #e4572e; padding-bottom: 3px; }
.sub { color: #666; margin-bottom: 14px; }
.box { background: #f4f6f8; border-radius: 8px; padding: 10px 14px; margin: 8px 0; }
.box ul { margin: 4px 0; padding-left: 18px; }
.reco { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.reco div { background: #fff4ef; border: 1px solid #f3b49d; border-radius: 8px; padding: 8px 10px; }
.reco b { color: #c43d16; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.card { border: 1px solid #d5d9de; border-radius: 10px; padding: 12px; position: relative; break-inside: avoid; page-break-inside: avoid; }
.card.top { border: 2px solid #e4572e; }
.badge { position: absolute; top: -10px; right: 12px; background: #e4572e; color: #fff; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 10px; }
.hd { display: flex; gap: 10px; align-items: center; margin-bottom: 6px; }
.nr { background: #1d1f23; color: #fff; font-weight: 700; border-radius: 6px; padding: 3px 7px; font-size: 12px; }
.hd h3 { margin: 0; font-size: 15px; } .grp { color: #777; font-size: 11.5px; }
.sum { margin-left: auto; font-weight: 700; color: #444; font-size: 13px; }
svg { width: 100%; height: auto; display: block; margin: 4px 0 6px; }
.card p { margin: 4px 0; } .mass { color: #444; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.cols h4 { margin: 6px 0 2px; font-size: 12.5px; } .cols ul { margin: 0; padding-left: 16px; } .cols li { margin: 2px 0; }
.rating { display: grid; grid-template-columns: 1fr 1fr; gap: 1px 14px; margin-top: 8px; font-size: 11.5px; color: #444; }
.rk { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px dotted #ddd; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #2e9d5b; margin-left: 2px; }
.dot.off { background: #dfe3e6; }
table { border-collapse: collapse; width: 100%; font-size: 11.5px; break-inside: avoid; }
th, td { border-bottom: 1px solid #ddd; padding: 4px 5px; text-align: center; } th { background: #f4f6f8; font-weight: 600; }
td:first-child, th:first-child { text-align: left; } td.t { font-weight: 700; }
.legend { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; font-size: 12px; }
.ref { display: grid; grid-template-columns: 260px 1fr; gap: 14px; align-items: center; }
.pb { page-break-before: always; }
"""

LEG = ('<svg viewBox="0 0 60 30" style="width:60px;display:inline"><rect width="60" height="30" rx="4" fill="%s"/>'
       '<g transform="translate(30,15) scale(0.75)">%s</g></svg>' % (BOARD, cup(0, 0)))

html = """<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Neues Objekt für den Sauggreifer</title><style>%s</style></head><body>
<h1>Neues Objekt für den Sauggreifer</h1>
<div class="sub">Ideensammlung, 03.12.2026 · nur Behavior Cloning (M4), M1 bis M3 fallen weg · 14 Ansätze aus Messe, Lebensmittel, Industrie und Bau · Zeichnungen maßstäblich (1,6 px/mm) auf der dunklen Arbeitsplatte</div>

<h2>Empfehlung</h2>
<div class="reco">
<div><b>1 · Untersetzer mit Logo-Einleger (A1)</b><br>Bester Mix aus großer matter Saugfläche, eindeutiger Drehung, Steckmontage und Mitbringsel. Die Policy greift und richtet aus, das Einsetzen läuft fest geteacht. Kostet fast nichts.</div>
<div><b>2 · Käsestück als Druckmodell (B1, eure Idee)</b><br>Für die Policy das dankbarste Objekt: liegt stabil, Drehung eindeutig, knallgelb in der dunklen Handgelenkkamera, ein Objekt und ein Griff wie heute.</div>
<div><b>3 · NFC-Anhänger (A2, eure RFID-Idee)</b><br>Steckmontage mit Funktion, der Gast tippt mit dem Handy drauf. Die Policy greift die Schale, der Chip kommt fest geteacht dazu.</div>
</div>
<div class="box"><b>Für den Bericht:</b> Batteriezellen-Dummy (C2). Er ist fast das heutige Teil. Damit lässt sich Parallelgreifer gegen Sauger mit gleicher Pipeline direkt vergleichen. <b>Banane (B2):</b> nur als Show-Einlage, nicht für die Aufnahme. <b>Endress+Hauser-Teil (C1):</b> hängt am konkreten Teil. Ein Deckel oder ein Gehäuse mit ebener Fläche passt gut, ein Steckverbinder mit Pins oben passt schlecht.</div>

<h2>Randbedingungen aus dem Projekt</h2>
<div class="box"><ul>
<li><b>Sauggreifer:</b> Typ noch offen, angenommen ist ein Saugnapf ⌀ 20 mm. Er braucht eine geschlossene glatte ebene Fläche. Die Policy setzt im Anlagentest 2–6 mm neben das Ziel. Die ebene Fläche sollte deshalb mindestens ⌀ 32 mm haben.</li>
<li><b>Automatische Aufnahme</b> (<code>bc/auto_layout.py</code>): Der Arm legt das Teil selbst an einer neuen Stelle mit neuer Drehung ab (±45° um die Mitte, 6 Drehabschnitte, 40 mm Randabstand, 30 mm Mindestabstand). Das Teil muss danach flach und ruhig liegen. Es darf nicht rollen, nicht kippen und nicht am Sauger kleben bleiben.</li>
<li><b>Nur M4:</b> M1 bis M3 fallen weg. Die Policy findet das Teil allein über Szenen- und Handgelenkkamera. Feste Abläufe dürfen bleiben, z. B. Ablegen oder Einsetzen an einer geteachten Stelle. Die Auto-Aufnahme kennt die Lage ohnehin, weil der Arm sie selbst hergestellt hat.</li>
<li><b>Drehung:</b> Beim Sauger ist die Greifdrehung für den Griff egal. Die Policy muss sie nur lernen, wenn das Teil ausgerichtet abgelegt wird. Dann muss die Form die Drehung über 360° eindeutig machen. Sonst werden die Demos mehrdeutig wie beim Befund vom 10.11. (die Hälfte der Demos griff um 180° gedreht). Runde Teile mit fester Greifdrehung umgehen das ganz.</li>
<li><b>Kamerabild:</b> Die Handgelenkkamera ist sehr dunkel (Mittelwert 4–30 von 255, Gain am Anschlag) und dominiert in den letzten 20 mm. Gut sind helle, kräftige und matte Teile mit etwas Textur. Glanz, Folie und blankes Metall spiegeln.</li>
<li><b>Gleiches Aussehen:</b> Für die Policy muss jedes Exemplar gleich aussehen und gleich bleiben, von der Aufnahme bis zur Messe. Echte Lebensmittel und Knitterfolie verletzen das.</li>
<li><b>Datensatz:</b> Ein neues Teil heißt neu aufnehmen. Die Pipeline bleibt. Der Greifbefehl wird Vakuum an/aus statt zu/auf.</li>
</ul>
<div class="legend">%s <span>Saugnapf ⌀ 20 mm (kräftig) und Bereich bei 6 mm Lagefehler (gestrichelt). Liegt der gestrichelte Kreis ganz auf ebener Fläche, verzeiht das Teil den Versatz der Policy.</span></div>
</div>
<div class="box ref"><svg viewBox="0 0 260 152"><rect width="260" height="152" rx="6" fill="%s"/><g transform="translate(130,76) scale(%g)">%s</g></svg>
<div><b>Zum Vergleich das bisherige Bauteil:</b> lila Quader 60 × 40 × 15 mm mit Fase. Der gestrichelte Kreis (⌀ 32 mm) passt gerade so auf die 40 mm Breite. Für den Sauger ist es also brauchbar, aber ohne Reserve. Als Messe-Objekt erklärt es sich nicht von selbst.<br><br><b>Kriterien:</b> „Drehung klar“ = rund (Drehung egal) oder über 360° eindeutig. „Einfache Policy-Aufgabe“ = ein Teil, ein Griff, ein Ziel.</div></div>

<h2 class="pb">Die Ansätze</h2>
<div class="grid">%s</div>

<h2 class="pb">Vergleich</h2>
<p>3 Punkte = gut. Bei „Aufwand / Kosten“ heißen 3 Punkte wenig Aufwand. Die Summe dient nur zur Orientierung, die Kriterien sind nicht gewichtet.</p>
%s

<h2>Hinweise für gedruckte Teile und Saugflächen</h2>
<div class="box"><ul>
<li>Die Saugfläche aufs Druckbett legen. Die glatte Bettseite wird dann zur Oberseite. Sonst mindestens 5 Deckschichten und Ironing, sonst zieht der Sauger Luft durch die Schichten.</li>
<li>In der Saugzone keine Löcher, keine erhabene Schrift und keine Naht. Gravur höchstens 0,5 mm tief und außerhalb des gestrichelten Kreises.</li>
<li>Gewicht etwa 10–60 g. Teile unter etwa 8 g bleiben am Sauger hängen, dann hilft ein Abblasimpuls.</li>
<li>Unten eine kleine Fase von 0,5 mm, damit das Teil beim Ablegen nicht auf einer Kante aufsetzt und springt.</li>
<li>Alles, was gesteckt wird, mit Einführschräge von 1–2 mm. So verzeiht die Montage den Lagefehler.</li>
<li>Kräftige helle Farbe gegen die dunkle Platte, matt statt glänzend (dunkle Handgelenkkamera, Spiegelungen). Nicht grau, nicht dunkelblau, nicht transparent.</li>
</ul></div>
</body></html>""" % (CSS, LEG, BOARD, S, ref_top, "".join(card(i) for i in IDEEN), table())

OUT.write_text(html, encoding="utf-8")
print("ok", OUT, len(IDEEN), "Ideen")
