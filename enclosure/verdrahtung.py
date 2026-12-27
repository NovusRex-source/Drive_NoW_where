#!/usr/bin/env python3
"""Kabelwege der Basis-Blackbox prüfen und als OpenSCAD-Daten ausgeben.

Aufruf aus enclosure/:  python3 verdrahtung.py
Liest die Modulliste aus gehaeuse.scad, prüft jede Leitung und schreibt verdrahtung.scad.
Die Passplatte (part="test") graviert die Leitungen und Beschriftungen in den Boden.

Koordinaten: Innenraum, x nach rechts, y nach hinten (0 = Innenseite Vorderwand).
"""
import re
import sys

INNER = (115, 80)
CLEAR, RIM_T = 0.4, 1.2
O = CLEAR + RIM_T
GROOVE = 0.8          # Rillenbreite
MIN_GAP = 1.2         # Mindestabstand zwischen parallelen Rillen (Kante zu Kante)
CHAR_W = 0.72         # Zeichenbreite / Schriftgrösse (Liberation Sans, grob)

# Leitungen: Name, Punkte. Endpunkte an einer Tasche müssen in einer Aussparung liegen.
ROUTES = [
    ("12V Zuendschloss", [(33, 80), (33, 77.5), (16, 77.5), (16, 80)]),
    ("+12V_S1",          [(12, 80), (12, 64.5), (62, 64.5), (62, 62.4)]),
    ("GND",              [(39, 80), (39, 67), (67, 67), (67, 62.4)]),
    ("+12V_PROT",        [(76.1, 40), (80.5, 40), (80.5, 14), (75.6, 14)]),
    ("VBAT",             [(75.6, 8), (90.8, 8)]),
    ("+5V",              [(90.8, 40), (87, 40), (87, 27.5), (31, 27.5), (31, 33.4)]),
    ("+5V ESP",          [(23, 33.4), (23, 29), (12, 29), (12, 26.6)]),
    ("SIG",              [(16, 26.6), (16, 31.4), (34, 31.4), (34, 25.2), (77.3, 25.2), (77.3, 64.4), (83.8, 64.4)]),
    ("SPI",              [(38, 25.2), (38, 22.1)]),
    ("I2C",              [(50, 25.2), (50, 23.6)]),
]
# Dome der Halter: x, y, Radius (wie esp_posts, perf_posts, gps_posts in gehaeuse.scad)
POSTS = [(5, 29.2, 2.6), (27.5, 24.9, 2.6), (9, 59.4, 3.2), (46, 59.4, 3.2), (81.1, 55, 2.6), (81.1, 73.8, 2.6)]
# Beschriftung: Text, Mitte x, Mitte y, Drehung, Schriftgrösse
LABELS = [
    ("12V ZUENDSCHLOSS", 25, 75.1, 0, 1.6),
    ("GND", 46, 69.2, 0, 2.2),
    ("+12V S1", 22, 62.4, 0, 1.8),
    ("12V PROT", 82.6, 20, 90, 1.8),
    ("VBAT", 83, 5.6, 0, 1.8),
    ("+5V", 84.7, 34, 90, 1.8),
    ("SIG", 40.5, 30.2, 0, 1.8),   # Signalbündel: SPI zur SD, I2C zum INA226, UART zum GPS
]
# Durchbrüche Rückwand (Innenseite y = 80): Kabel enden dort
BACK = {"S1": (14, 9.1), "Verschraubung": (36, 12.2), "Druckausgleich": (58, 12.2)}


def parse_modules(path="gehaeuse.scad"):
    src = open(path, encoding="utf-8").read()
    block = src[src.index("modules_basis = ["):]
    block = block[:block.index("\n];")]
    mods = []
    for m in re.finditer(r'\["(\w[\w-]*)",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),(.*?)(?=\n\s*(?://|\[")|\Z)', block, re.S):
        name = m.group(1)
        x, y, w, d = map(float, m.group(2, 3, 4, 5))
        rest = m.group(6)
        notches = []
        main = re.search(r'"(front|back|left|right)",\s*([\d.]+)', rest)
        if main:
            notches.append((main.group(1), float(main.group(2)), None))
        for n in re.finditer(r'\["(front|back|left|right)",\s*([\d.]+)(?:,\s*([\d.]+))?\]', rest):
            notches.append((n.group(1), float(n.group(2)), float(n.group(3)) if n.group(3) else None))
        mods.append(dict(name=name, rect=(x - O, y - O, x + w + O, y + d + O), w=w, d=d, notches=notches))
    return mods


def notch_spans(m):
    x0, y0, x1, y1 = m["rect"]
    spans = []
    for side, nw, pos in m["notches"]:
        if side in ("front", "back"):
            c = (x0 + x1) / 2 if pos is None else x0 + O + pos
            spans.append((side, y0 if side == "front" else y1, c - nw / 2, c + nw / 2))
        else:
            c = (y0 + y1) / 2 if pos is None else y0 + O + pos
            spans.append((side, x0 if side == "left" else x1, c - nw / 2, c + nw / 2))
    return spans


def seg_hits_rect(a, b, r, shrink=0.05):
    """Liegt ein Teil der Strecke (achsparallel) im Inneren des Rechtecks?"""
    x0, y0, x1, y1 = r[0] + shrink, r[1] + shrink, r[2] - shrink, r[3] - shrink
    if a[1] == b[1]:
        y = a[1]
        lo, hi = sorted((a[0], b[0]))
        return y0 < y < y1 and lo < x1 and hi > x0
    x = a[0]
    lo, hi = sorted((a[1], b[1]))
    return x0 < x < x1 and lo < y1 and hi > y0


def segs(route):
    pts = route[1]
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def crosses(s, t):
    (a, b), (c, d) = s, t
    h1, h2 = a[1] == b[1], c[1] == d[1]
    if h1 == h2:
        return False
    if not h1:
        (a, b), (c, d) = (c, d), (a, b)
    y = a[1]; x = c[0]
    return min(a[0], b[0]) < x < max(a[0], b[0]) and min(c[1], d[1]) < y < max(c[1], d[1])


def parallel_gap(s, t):
    """Abstand paralleler, überlappender Strecken (Kante zu Kante), sonst None."""
    (a, b), (c, d) = s, t
    if a[1] == b[1] and c[1] == d[1]:
        lo = max(min(a[0], b[0]), min(c[0], d[0])); hi = min(max(a[0], b[0]), max(c[0], d[0]))
        return abs(a[1] - c[1]) - GROOVE if hi > lo else None
    if a[0] == b[0] and c[0] == d[0]:
        lo = max(min(a[1], b[1]), min(c[1], d[1])); hi = min(max(a[1], b[1]), max(c[1], d[1]))
        return abs(a[0] - c[0]) - GROOVE if hi > lo else None
    return None


def label_rect(lb):
    text, x, y, rot, size = lb
    w, h = size * CHAR_W * len(text), size
    if rot == 90:
        w, h = h, w
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def main():
    mods = parse_modules()
    errors, notes = [], []
    rects = {m["name"]: m["rect"] for m in mods}

    for route in ROUTES:
        name, pts = route
        for p in pts:
            if not (-0.01 <= p[0] <= INNER[0] + 0.01 and -0.01 <= p[1] <= INNER[1] + 0.01):
                errors.append(f"{name}: Punkt {p} ausserhalb des Innenraums")
        for a, b in segs(route):
            if a[0] != b[0] and a[1] != b[1]:
                errors.append(f"{name}: Strecke {a}-{b} nicht achsparallel")
            for px, py, pr in POSTS:
                if seg_hits_rect(a, b, (px - pr, py - pr, px + pr, py + pr)):
                    errors.append(f"{name}: Strecke {a}-{b} läuft durch den Dom bei ({px}, {py})")
            for mn, r in rects.items():
                if seg_hits_rect(a, b, r):
                    errors.append(f"{name}: Strecke {a}-{b} läuft durch die Tasche {mn}")
        # Endpunkte an Taschen: in einer Aussparung?
        for p in (pts[0], pts[-1]):
            for m in mods:
                x0, y0, x1, y1 = m["rect"]
                on_edge = (abs(p[1] - y0) < 0.01 or abs(p[1] - y1) < 0.01) and x0 - 0.01 <= p[0] <= x1 + 0.01 \
                    or (abs(p[0] - x0) < 0.01 or abs(p[0] - x1) < 0.01) and y0 - 0.01 <= p[1] <= y1 + 0.01
                if not on_edge:
                    continue
                ok = False
                for side, pos, lo, hi in notch_spans(m):
                    coord = p[0] if side in ("front", "back") else p[1]
                    other = p[1] if side in ("front", "back") else p[0]
                    if abs(other - pos) < 0.01 and lo + GROOVE / 2 <= coord <= hi - GROOVE / 2:
                        ok = True
                if ok:
                    notes.append(f"{name}: endet in Aussparung von {m['name']} bei {p}")
                else:
                    errors.append(f"{name}: Endpunkt {p} an {m['name']} ohne Aussparung")

    # Kreuzungen und zu enge Parallelen
    crossings = []
    all_segs = [(r[0], s) for r in ROUTES for s in segs(r)]
    for i in range(len(all_segs)):
        for j in range(i + 1, len(all_segs)):
            (n1, s1), (n2, s2) = all_segs[i], all_segs[j]
            if n1 == n2:
                continue
            if crosses(s1, s2):
                crossings.append(f"{n1} kreuzt {n2}")
            g = parallel_gap(s1, s2)
            if g is not None and g < MIN_GAP:
                errors.append(f"{n1} und {n2} zu nah ({g:.1f} mm)")

    # Beschriftungen frei von Rillen und Taschen
    for lb in LABELS:
        lr = label_rect(lb)
        if lr[0] < 0 or lr[1] < 0 or lr[2] > INNER[0] or lr[3] > INNER[1]:
            errors.append(f"Beschriftung {lb[0]} ragt aus dem Innenraum")
        grown = (lr[0] - GROOVE / 2 - 0.3, lr[1] - GROOVE / 2 - 0.3, lr[2] + GROOVE / 2 + 0.3, lr[3] + GROOVE / 2 + 0.3)
        for r in ROUTES:
            for a, b in segs(r):
                if seg_hits_rect(a, b, grown, 0):
                    errors.append(f"Beschriftung {lb[0]} liegt auf Leitung {r[0]}")
        for mn, rr in rects.items():
            if lr[0] < rr[2] and lr[2] > rr[0] and lr[1] < rr[3] and lr[3] > rr[1]:
                errors.append(f"Beschriftung {lb[0]} liegt in Tasche {mn}")

    for n in notes:
        print("ok   ", n)
    for c in crossings:
        print("kreuz", c)
    for e in errors:
        print("FEHLER", e)

    with open("verdrahtung.scad", "w", encoding="utf-8") as f:
        f.write("// Erzeugt von verdrahtung.py – nicht von Hand ändern\n")
        f.write("wiring_routes = [\n")
        for name, pts in ROUTES:
            f.write(f'  ["{name}", [{", ".join(f"[{x}, {y}]" for x, y in pts)}]],\n')
        f.write("];\n")
        f.write("wiring_labels = [\n")
        for t, x, y, rot, size in LABELS:
            f.write(f'  ["{t}", {x}, {y}, {rot}, {size}],\n')
        f.write("];\n")
        f.write(f"wiring_groove = {GROOVE};\n")
    print(f"{len(ROUTES)} Leitungen, {len(crossings)} Kreuzungen, {len(errors)} Fehler")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
