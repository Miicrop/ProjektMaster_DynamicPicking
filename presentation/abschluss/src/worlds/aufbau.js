// Blätter für das Muster „Aufgabe → Idee → Am Aufbau → Lösung“ (Konzept 26.11.): 1.7, 3.7, 3.8, 5.7,
// 5.8. Inhalte aus plan/07_erledigt.md (06.10., 12.11.), thesis Kap. 10 (26.11.) und data.json
// (lab, lab2, lab3). Rotstift = was am Aufbau schiefging, Grün = was daraus wurde.
import * as THREE from 'three';
import { T, MODULE_COLOR, color } from '../theme.js';
import { PhotoCard, text, v3 } from '../kit/ink.js';
import { sheetScene, SHEET_W, clamp01 } from '../kit/sheet.js';

const X0 = -SHEET_W / 2 + 0.6;
const fmt = (v, d = 1) => Number(v).toFixed(d).replace('.', ',');
const circ = (cx, cy, r, n = 40) => Array.from({ length: n }, (_, i) => [cx + r * Math.cos((i / n) * 2 * Math.PI), cy + r * Math.sin((i / n) * 2 * Math.PI)]);
const arcPts = (cx, cy, r, a0, a1, n = 24) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + ((a1 - a0) * i) / n; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
const rot = ([x, y], a, [cx, cy] = [0, 0]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)];
const MONO = { font: 'mono', size: 0.14, hex: T.inkSoft, letterSpacing: 0.06 };
const day = (iso) => iso.split('-').reverse().slice(0, 2).join('.') + '.';

function arrow(api, step, [x0, y0], [x1, y1], opts, timing) {
  const a = Math.atan2(y1 - y0, x1 - x0);
  const h = Math.min(0.16, Math.hypot(x1 - x0, y1 - y0) * 0.45);
  const head = (s) => [x1 - h * Math.cos(a + s * 0.45), y1 - h * Math.sin(a + s * 0.45)];
  return [api.line(step, [[x0, y0], [x1, y1]], opts, timing), api.line(step, [head(1), [x1, y1], head(-1)], opts, timing)];
}
// Haken im Kreis (grün) und Blitz (Rotstift) als Tuschezeichen
const check = (api, step, [x, y], r, timing, hex = T.good) => [
  api.line(step, circ(x, y, r), { closed: true, width: 1.8, hex }, timing),
  api.line(step, [[x - r * 0.45, y + r * 0.02], [x - r * 0.1, y - r * 0.35], [x + r * 0.5, y + r * 0.38]], { width: 2.6, hex }, { ...timing, delay: (timing?.delay ?? 0) + 0.15 }),
];
const bolt = (api, step, [x, y], s, timing, hex = T.signal) =>
  api.line(step, [[x + 0.15 * s, y + 0.6 * s], [x - 0.25 * s, y - 0.02 * s], [x + 0.08 * s, y + 0.02 * s], [x - 0.18 * s, y - 0.6 * s], [x + 0.32 * s, y + 0.12 * s], [x - 0.02 * s, y + 0.1 * s], [x + 0.28 * s, y + 0.6 * s]], { closed: true, width: 2.2, hex }, timing);

function card(api, step, f, [x, y], width, r = 0, timing = {}) {
  if (!f) return null;
  const c = new PhotoCard(f.url, { width, aspect: f.h / f.w });
  c.object.position.set(x, y, 0.05);
  c.object.rotation.z = r;
  c.opacity = 0;
  return api.add(step, c, { dur: 0.6, ...timing });
}

/** Gefülltes Rechteck (Mitte x, y), Deckkraft folgt dem Schritt. */
function fill(api, step, [x, y], w, h, hex, timing, { z = 0.004, opacity = 1 } = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: color(hex), transparent: true, opacity: 0, depthWrite: false }));
  m.position.set(x, y, z);
  m.renderOrder = 1;
  api.scene.add(m);
  api.add(step, (v) => { m.material.opacity = v * opacity; m.visible = v > 0.001; }, timing);
  return m;
}

// Spalte mit Kopf (Rotstift/Grün) und Text; liefert die Objekte für fade()
function note(api, step, [x, y], head, body, { hex = T.ink, width = 4, size = 0.25, delay = 0 } = {}) {
  const h = api.text(step, head, { font: 'sansMedium', size, hex, anchorY: 'top', maxWidth: width }, [x, y], { delay });
  const b = body ? api.text(step, body, { font: 'sans', size: size * 0.8, hex: T.inkSoft, anchorY: 'top', maxWidth: width, lineHeight: 1.3 }, [x, y - size * 1.35], { delay: delay + 0.08 }) : null;
  return [h, b].filter(Boolean);
}

// ---------------------------------------------------------------- 1.7 Das Muster
function sheet17(api) {
  const W = 3.3, GAP = 0.45, XS = X0 + 0.75;
  const cx = (i) => XS + i * (W + GAP);
  const cols = [
    ['Aufgabe', 'Was das Modul liefern muss – und an wen.', T.ink],
    ['Idee', 'Das Verfahren, entwickelt an Testbildern und im Simulator.', T.ink],
    ['Am Aufbau', 'Was am echten Roboter, mit echtem Licht und echten Menschen anders war.', T.signal],
    ['Lösung', 'Was wir geändert haben – und was es gebracht hat.', T.good],
  ];
  const OY = -1.0; // ohne Beispiel darunter: Spalten mittig aufs Blatt
  const IY = 1.75 + OY;
  cols.forEach(([t, b, hex], i) => {
    const d = 0.1 + i * 0.35;
    const x = cx(i), m = x + W / 2;
    api.line(0, [[x, 2.55 + OY], [x + W, 2.55 + OY], [x + W, -0.95 + OY], [x, -0.95 + OY]], { closed: true, width: 1.2, hex: i >= 2 ? hex : T.inkSoft }, { delay: d, dur: 0.6 });
    if (i === 0) {
      api.line(0, circ(m, IY, 0.5), { closed: true, width: 1.8 }, { delay: d + 0.1 });
      api.line(0, circ(m, IY, 0.18), { closed: true, width: 1.8, hex: T.part }, { delay: d + 0.2 });
      api.line(0, [[m - 0.72, IY], [m + 0.72, IY]], { width: 1.2 }, { delay: d + 0.15 });
      api.line(0, [[m, IY - 0.72], [m, IY + 0.72]], { width: 1.2 }, { delay: d + 0.15 });
    } else if (i === 1) {
      // Glühbirne: Kolben, Hals, Sockel, Glühfaden, Strahlen
      const BY = IY + 0.16, BR = 0.42, A = (54 * Math.PI) / 180;
      const bulb = [[m - 0.17, IY - 0.42], ...arcPts(m, BY, BR, -Math.PI / 2 - A + 2 * Math.PI, -Math.PI / 2 + A, 40), [m + 0.17, IY - 0.42]];
      api.line(0, bulb, { width: 1.8 }, { delay: d + 0.1 });
      api.line(0, [[m - 0.19, IY - 0.48], [m + 0.19, IY - 0.48]], { width: 1.6 }, { delay: d + 0.2 });
      api.line(0, [[m - 0.15, IY - 0.58], [m + 0.15, IY - 0.58]], { width: 1.6 }, { delay: d + 0.22 });
      api.line(0, [[m - 0.07, IY - 0.67], [m + 0.07, IY - 0.67]], { width: 1.6 }, { delay: d + 0.24 });
      api.line(0, [[m - 0.1, IY - 0.38], [m - 0.1, IY + 0.08], [m - 0.04, IY + 0.18], [m + 0.04, IY + 0.08], [m + 0.1, IY + 0.18], [m + 0.1, IY - 0.38]], { width: 1.1, hex: T.inkSoft }, { delay: d + 0.25 });
      [-60, -25, 25, 60].forEach((deg) => {
        const a = ((90 + deg) * Math.PI) / 180;
        api.line(0, [[m + Math.cos(a) * 0.55, BY + Math.sin(a) * 0.55], [m + Math.cos(a) * 0.72, BY + Math.sin(a) * 0.72]], { width: 1.2, hex: T.inkSoft }, { delay: d + 0.3 });
      });
    } else if (i === 2) {
      bolt(api, 0, [m, IY], 0.9, { delay: d + 0.1 });
    } else {
      check(api, 0, [m, IY], 0.55, { delay: d + 0.1 });
    }
    api.text(0, `${i + 1}`, { font: 'mono', size: 0.16, hex: T.inkSoft }, [x + 0.2, 2.3 + OY], { delay: d });
    api.text(0, t, { font: 'title', size: 0.42, hex, anchorX: 'center' }, [m, 0.55 + OY], { delay: d + 0.2 });
    api.text(0, b, { font: 'sans', size: 0.2, hex: T.inkSoft, anchorX: 'center', anchorY: 'top', maxWidth: W - 0.4, align: 'center', lineHeight: 1.3 }, [m, 0.15 + OY], { delay: d + 0.25 });
    if (i < 3) arrow(api, 0, [x + W + 0.06, 0.55 + OY], [x + W + GAP - 0.06, 0.55 + OY], { width: 1.4 }, { delay: d + 0.3 });
  });
}

// ---------------------------------------------------------------- 3.7 Probleme im Arbeitsraum
function sheet37(api) {
  const L = api.ctx.data.lab3;
  if (!L) return;
  const cy = L.cycles;
  const markers = cy.filter((c) => /ArUco/.test(c.error)).length;
  const flipped = cy.filter((c) => /upside/i.test(c.error)).length;
  const stopped = cy.filter((c) => /stopped/i.test(c.error)).length;
  const W = 4.5, XS = X0 + 0.7, GAP = 0.5;
  const cx = (i) => XS + i * (W + GAP);
  const PY = 0.85;
  // Fall 1: Hand über Marker 2
  card(api, 0, L.photos?.hand, [cx(0) + W / 2, PY], 3.3, 0.02, { delay: 0.1 });
  note(api, 0, [cx(0), -0.85], `Marker verdeckt (${markers}×)`, 'Beim Nachlegen liegt eine Hand über Marker 2. Ohne alle vier Marker keine Entzerrung – die Erkennung bricht ab, statt eine ungenaue Pose zu liefern.', { hex: T.signal, width: W, delay: 0.3 });
  // Fall 2: Hand als Bauteil – kein Bild gespeichert, deshalb als Skizze
  const hx = cx(1) + W / 2, hy = PY;
  api.line(0, [[hx - 1.6, hy - 1.2], [hx + 1.6, hy - 1.2], [hx + 1.6, hy + 1.2], [hx - 1.6, hy + 1.2]], { closed: true, width: 1.2, hex: T.inkSoft }, { delay: 0.5 });
  fill(api, 0, [hx, hy], 3.2, 2.4, T.board, { delay: 0.5, dur: 0.5 }, { opacity: 0.9 });
  const hand = [[-1.6, 0.75], [-0.4, 0.45], [0.1, 0.4], [0.55, 0.3], [0.62, 0.12], [0.3, 0.05], [0.6, -0.05], [0.55, -0.22], [0.15, -0.2], [0.4, -0.35], [0.3, -0.5], [-0.2, -0.35], [-0.6, -0.15], [-1.6, -0.1]];
  api.line(0, hand.map(([x, y]) => [hx + x, hy + y, 0.01]), { width: 2, hex: '#E8D9C8' }, { delay: 0.7, dur: 0.6 });
  fill(api, 0, [hx + 0.62, hy - 0.42], 0.55, 0.3, T.part, { delay: 0.9 }, { z: 0.008 });
  api.line(0, [[hx - 0.75, hy - 0.62], [hx + 0.75, hy - 0.62], [hx + 0.75, hy + 0.55], [hx - 0.75, hy + 0.55]], { closed: true, width: 2.2, hex: T.signal, dashed: true }, { delay: 1.1 });
  api.text(0, 'erkannt: „Bauteil“', { font: 'monoMedium', size: 0.15, hex: T.signal }, [hx - 0.75, hy + 0.72], { delay: 1.2 });
  api.text(0, 'Skizze – kein Bild gespeichert', { font: 'mono', size: 0.12, hex: T.inkSoft, anchorX: 'center' }, [hx, hy - 1.38], { delay: 1.2 });
  note(api, 0, [cx(1), -0.85], `Hand als Bauteil (${stopped}×)`, 'Hell genug und groß genug: der Zyklus startet, LARA fährt los. Der Bediener hält sie im Anflug mit dem Software-Stopp an.', { hex: T.signal, width: W, delay: 1.2 });
  // Fall 3: Teil kopfüber
  card(api, 0, L.photos?.kopfueber, [cx(2) + W / 2, PY], 2.5, -0.02, { delay: 1.4 });
  note(api, 0, [cx(2), -0.85], 'Teil kopfüber', 'Zuerst gegriffen und richtig als SCHLECHT aussortiert – Etikett und Kerbe fehlen auf der Rückseite. Das Urteil stimmte, der Zyklus war unnötig.', { hex: T.signal, width: W, delay: 1.6 });
  // Schritt 1: aus jedem Fall eine Prüfung
  const sol = [
    ['Abbruch vor dem Greifen', 'Bleibt so gewollt. Dazu die Ruheprüfung: ein Zyklus startet erst, wenn der Arbeitsraum drei Aufnahmen lang unverändert ist.'],
    ['Form- und Ruheprüfung', 'Nur Konturen mit Maßen und Füllgrad des Bauteils zählen; solange sich etwas bewegt, startet kein Zyklus.'],
    ['Fasenseite prüfen', `Die Fase liegt immer auf derselben Seite der Längsachse. Gespiegelt → „bitte umdrehen“, bevor LARA fährt${flipped ? ` (${flipped}× ausgelöst)` : ''}.`],
  ];
  sol.forEach(([t, b], i) => {
    check(api, 1, [cx(i) + 0.22, -2.95], 0.2, { delay: 0.15 + i * 0.3 });
    note(api, 1, [cx(i) + 0.55, -2.8], t, b, { hex: T.good, width: W - 0.55, size: 0.24, delay: 0.2 + i * 0.3 });
  });
}

// ---------------------------------------------------------------- 3.8 Außerdem am Aufbau (M1)
function sheet38(api) {
  const L2 = api.ctx.data.lab2, L3 = api.ctx.data.lab3;
  // Schritt 0: Belichtung – Helligkeit V (0–255) von Platte und Teil
  const AX = X0 + 1.4, AY = -3.2, AH = 4.3, k = AH / 255;
  api.text(0, 'HELLIGKEIT IM BILD DER KAMERA OBEN (V, 0–255)', MONO, [X0 + 0.7, 2.6], { delay: 0.05 });
  api.line(0, [[AX, AY], [AX, AY + AH + 0.1]], { width: 1.2 }, { delay: 0.1 });
  api.line(0, [[AX, AY], [AX + 6.2, AY]], { width: 1.2 }, { delay: 0.1 });
  [0, 64, 128, 192, 255].forEach((v) => {
    api.line(0, [[AX - 0.08, AY + v * k], [AX, AY + v * k]], { width: 1.2 }, { delay: 0.12 });
    api.text(0, String(v), { font: 'mono', size: 0.13, anchorX: 'right' }, [AX - 0.14, AY + v * k], { delay: 0.12 });
  });
  api.line(0, [[AX, AY + AH], [AX + 6.2, AY + AH]], { width: 1, hex: T.signal, dashed: true }, { delay: 0.2 });
  api.text(0, 'Sättigung', { font: 'mono', size: 0.13, hex: T.signal, anchorX: 'right', anchorY: 'bottom' }, [AX + 6.2, AY + AH + 0.05], { delay: 0.2 });
  const bar = (x, v, hex, label, d) => {
    const h = v * k;
    fill(api, 0, [x, AY + h / 2], 0.7, h, hex, { delay: d, dur: 0.6 });
    api.text(0, label, { font: 'sans', size: 0.17, hex: T.inkSoft, anchorX: 'center', anchorY: 'top' }, [x, AY - 0.12], { delay: d });
  };
  api.text(0, 'Automatik', { font: 'sansMedium', size: 0.22, hex: T.signal, anchorX: 'center' }, [AX + 1.4, AY + AH + 0.45], { delay: 0.3 });
  bar(AX + 1.4, 255, T.part, 'Teil', 0.35);
  api.text(0, 'weiß, übersteuert', { font: 'monoMedium', size: 0.14, hex: T.signal, anchorX: 'center', anchorY: 'bottom' }, [AX + 1.4, AY + AH + 0.08], { delay: 0.8 });
  const exp = fmt((L2?.exposure_us ?? 15000) / 1000, 0);
  api.text(0, `fest ${exp} ms, 0 dB`, { font: 'sansMedium', size: 0.22, hex: T.good, anchorX: 'center' }, [AX + 4.4, AY + AH + 0.45], { delay: 0.6 });
  bar(AX + 3.9, 40, T.board, 'Platte', 0.7);
  bar(AX + 4.9, 190, T.part, 'Teil', 0.8);
  api.line(0, [[AX + 3.5, AY + 40 * k], [AX + 5.3, AY + 40 * k]], { width: 1, hex: T.inkSoft, dashed: true }, { delay: 1.1 });
  api.text(0, '150', { font: 'monoMedium', size: 0.16, hex: T.good }, [AX + 5.4, AY + 115 * k], { delay: 1.2 });
  arrow(api, 0, [AX + 5.35, AY + 45 * k], [AX + 5.35, AY + 185 * k], { width: 1.2, hex: T.good }, { delay: 1.2 });
  note(api, 0, [0.6, 2.6], 'Belichtungsautomatik', 'Die dunkle Platte füllt fast das ganze Bild – die Automatik belichtet viel zu lang. Das Teil wird weiß, Kratzer und Schlieren landen in der Maske.', { hex: T.signal, width: 6.6, delay: 0.4 });
  note(api, 0, [0.6, 1.0], 'Fest eingestellt', 'Belichtungsreihe am Aufbau: Platte V 40, Teil V 190 – nichts übersteuert, die Trennung ist eindeutig.', { hex: T.good, width: 6.6, delay: 1.0 });
  // Schritt 1: Bilanz M1 vom 26.11.
  if (!L3) return;
  const cy = L3.cycles;
  const empty = cy.filter((c) => c.ok && !c.part).length;
  const full = cy.filter((c) => c.hole_mm != null).length;
  api.text(1, `BILANZ M1 AM ${day(L3.date)}`, MONO, [0.6, -0.55], { delay: 0.05 });
  const figs = [
    [`${full}`, 'Zyklen: erkannt\nund gegriffen'],
    [`${empty}`, 'Abfragen ohne Teil,\nkein Fehlstart'],
  ];
  figs.forEach(([big, small], i) => {
    const x = 0.6 + i * 2.3;
    api.text(1, big, { font: 'title', size: 0.5 }, [x, -1.1], { delay: 0.15 + i * 0.15 });
    api.text(1, small, { font: 'sans', size: 0.17, hex: T.inkSoft, anchorY: 'top', lineHeight: 1.3 }, [x, -1.5], { delay: 0.2 + i * 0.15 });
  });
  api.stamp(1, 'KEINE FALSCHE POSE', [3.4, -3.05], { size: 0.32, rot: -0.03, hex: T.good, sub: 'kein Teil daneben gegriffen' }, { delay: 0.8 });
}

// ---------------------------------------------------------------- 5.7 Die echte Kamera
function sheet57(api) {
  const W = 4.5, XS = X0 + 0.7, GAP = 0.5;
  const cx = (i) => XS + i * (W + GAP);
  const BY = 1.35, BH = 1.9;
  const frame = (i, d) => api.line(0, [[cx(i), BY - BH / 2], [cx(i) + W, BY - BH / 2], [cx(i) + W, BY + BH / 2], [cx(i), BY + BH / 2]], { closed: true, width: 1.2, hex: T.inkSoft }, { delay: d });
  // 1: Autofokus – unscharfe Ziffern als mehrfach versetzte Schrift
  frame(0, 0.05);
  const m0 = cx(0) + W / 2;
  const blur = [];
  [[-0.06, 0.03], [0.05, -0.04], [0.02, 0.06], [-0.04, -0.05], [0.07, 0.01]].forEach(([dx, dy], k) =>
    blur.push(api.text(0, '69420', { font: 'title', size: 0.62, hex: T.ink, anchorX: 'center', opacity: 0 }, [m0 + dx, BY + dy], { delay: 0.15 + k * 0.03 })));
  api.text(1, '69420', { font: 'title', size: 0.62, hex: T.ink, anchorX: 'center' }, [m0, BY], { delay: 0.3 });
  note(api, 0, [cx(0), -0.05], 'Unscharf', 'Die Logitech-Kamera startet im Autofokus und stellt auf den Hintergrund scharf – die Ziffern verschwimmen.', { hex: T.signal, width: W, delay: 0.3 });
  // 2: Rahmen wächst bis zum Bildrand
  frame(1, 0.4);
  const m1 = cx(1) + W / 2;
  fill(api, 0, [m1, BY - 0.15], 2.2, 0.75, T.part, { delay: 0.5 }, { opacity: 0.85 });
  api.line(0, circ(m1 + 0.4, BY - 0.15, 0.2), { closed: true, width: 1.6, hex: T.ink }, { delay: 0.55 });
  const grow = api.line(0, [[cx(1) + 0.05, BY - 0.6], [cx(1) + W - 0.05, BY - 0.6], [cx(1) + W - 0.05, BY + BH / 2 - 0.05], [cx(1) + 0.05, BY + BH / 2 - 0.05]], { closed: true, width: 2.4, hex: T.signal, dashed: true }, { delay: 0.8, dur: 0.6 });
  api.text(0, 'Box bis zum Rand → Loch 6,7 statt 9,5 mm', { font: 'monoMedium', size: 0.13, hex: T.signal }, [cx(1) + 0.1, BY + BH / 2 + 0.18], { delay: 1.0 });
  note(api, 0, [cx(1), -0.05], 'Rahmen bis zum Bildrand', 'Beim Schließen der Maske wertet OpenCV am Bildrand alles als Teil. Die Box wird zu groß, der Maßstab mm/px falsch.', { hex: T.signal, width: W, delay: 0.9 });
  // 3: Kerbe dunkler – Helligkeitsprofil über die Fläche
  frame(2, 0.8);
  const PX0 = cx(2) + 0.3, PX1 = cx(2) + W - 0.3, PY0 = BY - 0.7;
  const prof = Array.from({ length: 41 }, (_, j) => {
    const u = j / 40;
    const x = PX0 + u * (PX1 - PX0);
    const y = PY0 + 1.2 - 0.55 * u - (u > 0.7 && u < 0.85 ? 0.75 : 0);
    return [x, y];
  });
  api.line(0, prof, { width: 2, hex: T.ink }, { delay: 1.0, dur: 0.6 });
  api.text(0, 'Helligkeit über die Fläche → Kerbe', { font: 'monoMedium', size: 0.13, hex: T.inkSoft }, [cx(2) + 0.1, BY + BH / 2 + 0.18], { delay: 1.0 });
  api.line(0, [[PX0, PY0 + 0.75], [PX1, PY0 + 0.75]], { width: 1.4, hex: T.signal, dashed: true }, { delay: 1.3 });
  api.text(0, 'eine Schwelle für alles', { font: 'monoMedium', size: 0.13, hex: T.signal, anchorY: 'top' }, [PX0, PY0 + 0.68], { delay: 1.3 });
  note(api, 0, [cx(2), -0.05], 'Kerbe im Dunkeln', 'Zur Kerbe hin wird die Fläche dunkler. Mit einer gemeinsamen Schwelle gehört der halbe Rand schon zur „Kerbe“.', { hex: T.signal, width: W, delay: 1.3 });
  // Schritt 1: Lösungen
  api.fade(1, blur, { dur: 0.3 });
  api.fade(1, [grow], { dur: 0.3 });
  api.line(1, [[m1 - 1.12, BY - 0.54], [m1 + 1.12, BY - 0.54], [m1 + 1.12, BY + 0.24], [m1 - 1.12, BY + 0.24]], { closed: true, width: 2.4, hex: T.good }, { delay: 0.6 });
  api.line(1, [[PX0 + 0.7 * (PX1 - PX0), PY0 + 0.2], [PX1, PY0 + 0.2]], { width: 1.6, hex: T.good }, { delay: 0.9 });
  const sols = [
    ['Fokus fest', 'Im Programm gesetzt (focus 90), bei jedem Start gleich.'],
    ['Rand vor dem Schließen auffüllen', 'Die Maske bekommt einen schwarzen Rand, die Box liegt wieder eng am Teil.'],
    ['Eigene Schwelle für die Kerbe', 'Relativ zum Rand der Kerben-ROI (75 %) statt einer Schwelle für das ganze Teil.'],
  ];
  sols.forEach(([t, b], i) => {
    check(api, 1, [cx(i) + 0.22, -2.55], 0.2, { delay: 0.3 + i * 0.3 });
    note(api, 1, [cx(i) + 0.55, -2.4], t, b, { hex: T.good, width: W - 0.55, size: 0.24, delay: 0.35 + i * 0.3 });
  });
}

// ---------------------------------------------------------------- 5.8 Loch zu klein (12.11.)
function sheet58(api) {
  const L = api.ctx.data.lab2;
  if (!L) return;
  const full = L.cycles.filter((c) => c.ok);
  const good = full.filter((c) => c.good).length;
  const nom = L.hole_nominal_mm, tol = L.hole_tolerance_mm;
  api.row(0, 1, 'Die Kette läuft durch', `${day(L.date)}: Seriennummer und Kerbe in allen ${full.length} vollständigen Zyklen erkannt – aber nur ${good} von ${full.length} als Gutteil sortiert.`, 2.65, { x: X0 + 0.7, width: 6.6, size: 0.3, delay: 0.1 });
  const A0 = 9.3, A1 = 10.6, AX = X0 + 0.9, AW = 6.8, AY = -0.4;
  const X = (v) => AX + ((v - A0) / (A1 - A0)) * AW;
  api.text(0, 'LOCHDURCHMESSER JE ZYKLUS (mm)', MONO, [AX, 0.75], { delay: 0.3 });
  api.line(0, [[X(nom - tol), AY], [X(nom + tol), AY]], { width: 26, hex: '#D6EBD8' }, { delay: 0.35 });
  api.line(0, [[X(A0), AY - 0.45], [X(A1), AY - 0.45]], { width: 1.2 }, { delay: 0.35 });
  [9.4, 9.6, 9.8, 10.0, 10.2, 10.4].forEach((v) => {
    api.line(0, [[X(v), AY - 0.52], [X(v), AY - 0.38]], { width: 1.2 }, { delay: 0.4 });
    api.text(0, fmt(v, 1), { font: 'mono', size: 0.15, anchorX: 'center', anchorY: 'top' }, [X(v), AY - 0.62], { delay: 0.4 });
  });
  api.text(0, `Toleranz ${fmt(nom, 0)} ± ${fmt(tol, 1)} mm`, { font: 'sans', size: 0.18, hex: T.good, anchorX: 'center' }, [X(nom), AY + 0.35], { delay: 0.45 });
  full.forEach((c, i) => {
    const y = AY + 0.18 - (i % 3) * 0.17;
    api.line(0, circ(X(c.hole_mm), y, 0.07, 13), { closed: true, width: 2.6, hex: c.good ? T.good : T.signal }, { delay: 0.6 + i * 0.12, dur: 0.3 });
  });
  const holes = full.map((c) => c.hole_mm);
  const lo = Math.min(...holes), hi = Math.max(...holes);
  api.text(0, `Alle ${holes.length} Messungen ${fmt(lo, 2)}–${fmt(hi, 2)} mm: gut wiederholbar, aber rund ${fmt((1 - (lo + hi) / 2 / nom) * 100, 0)} % zu klein – knapp an der Grenze.`, { font: 'sans', size: 0.21, anchorY: 'top', maxWidth: 6.8, lineHeight: 1.3 }, [AX, AY - 1.05], { delay: 1.1 });
  card(api, 0, L.photos?.m3_live, [4.0, 0.9], 6.0, -0.02, { delay: 0.5 });
  // Schritt 1: Ursache
  api.line(1, circ(5.14, 0.2, 0.5).map(([x, y]) => [x, y, 0.12]), { closed: true, width: 2.8, hex: T.signal }, { delay: 0.1, dur: 0.6 });
  api.row(1, 2, 'Spiegelung in der Bohrung', 'Fensterlicht fällt in das Loch. Die helle Bohrungswand sieht aus wie die Seitenfläche – die Kontur läuft unten nach innen.', -2.75, { x: 0.6, width: 6.6, size: 0.28, delay: 0.4 });
  api.stamp(1, 'SPIEGELUNG IM LOCH', [-3.6, -3.5], { size: 0.3, rot: 0.04, hex: T.signal, sub: 'am Testbild nicht da' }, { delay: 0.9 });
}

export function aufbauScenes(storyboard) {
  const e = (id) => storyboard.find((s) => s.id === id);
  return [
    sheetScene(e('1.7'), 1, sheet17, { durations: [2.2] }),
    sheetScene(e('3.7'), 2, sheet37, { durations: [2.4, 1.8] }),
    sheetScene(e('3.8'), 2, sheet38),
    sheetScene(e('5.7'), 2, sheet57, { durations: [2.0, 1.8] }),
    sheetScene(e('5.8'), 2, sheet58),
  ];
}
