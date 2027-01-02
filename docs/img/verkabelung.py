#!/usr/bin/env python3
"""Erzeugt die Verkabelungsskizzen als SVG.

Aufruf: python3 docs/img/verkabelung.py
Ausgabe: docs/img/verkabelung_fahrzeug.svg, docs/img/verkabelung_blackbox.svg,
         docs/img/lochraster.svg, docs/img/lochraster_loeten.svg,
         docs/img/anschluesse.svg, docs/img/kabelplan.svg,
         docs/img/masseweg.svg, docs/img/c5_lochraster.svg
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

C = {
    "plus": "#d32f2f",      # Dauerplus
    "sw": "#ef6c00",        # über Relais geschaltet
    "ign": "#2e7d32",       # Zündung
    "usb": "#7b1fa2",       # USB-Plus von F2
    "gnd": "#212121",       # Masse
    "v5": "#c62828",        # 5 V
    "v33": "#00838f",       # 3,3 V
    "sig": "#1565c0",       # Signale
}


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h = w, h
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            'font-family="DejaVu Sans, Arial, sans-serif">',
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
            f'<text x="20" y="32" font-size="22" font-weight="bold">{title}</text>',
        ]

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=13, anchor="start", weight="normal", color="#212121"):
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" fill="{color}">{s}</text>')

    def box(self, x, y, w, h, title, fill="#eceff1", sub=None):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="#455a64" stroke-width="1.5"/>')
        self.text(x + w / 2, y + 20, title, 14, "middle", "bold")
        if sub:
            for i, line in enumerate(sub):
                self.text(x + w / 2, y + 38 + i * 16, line, 11, "middle", color="#455a64")

    def pin(self, x, y, label, side="left", size=11):
        self.add(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#455a64"/>')
        if side == "left":
            self.text(x + 8, y + 4, label, size)
        elif side == "right":
            self.text(x - 8, y + 4, label, size, "end")
        elif side == "top":
            self.text(x, y + 16, label, size, "middle")
        elif side == "bottom":
            self.text(x, y - 8, label, size, "middle")

    def wire(self, pts, color, width=2.5, label=None, at=0, dy=-6, dash=None, dx=0, anchor="middle"):
        d = " ".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linejoin="round"{da}/>')
        if label:
            (x1, y1), (x2, y2) = pts[at], pts[at + 1]
            self.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, label, 11, anchor, color=color)

    def dot(self, x, y, color):
        self.add(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')

    def ground(self, x, y, label=None):
        self.add(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 10}" stroke="{C["gnd"]}" stroke-width="2"/>')
        for i, w in enumerate((14, 9, 4)):
            yy = y + 10 + i * 4
            self.add(f'<line x1="{x - w}" y1="{yy}" x2="{x + w}" y2="{yy}" stroke="{C["gnd"]}" stroke-width="2"/>')
        if label:
            self.text(x + 18, y + 18, label, 10, color="#455a64")

    def flag(self, x, y, label, color, side="left"):
        """Netzlabel: kurzer Stich mit Namen."""
        dx = -26 if side == "left" else 26
        self.add(f'<line x1="{x}" y1="{y}" x2="{x + dx}" y2="{y}" stroke="{color}" stroke-width="2"/>')
        anchor = "end" if side == "left" else "start"
        self.text(x + dx + (-4 if side == "left" else 4), y + 4, label, 11, anchor, "bold", color)

    def vflag(self, x, y, label, color, down=True):
        dy = 22 if down else -22
        self.add(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + dy}" stroke="{color}" stroke-width="2"/>')
        self.text(x, y + dy + (13 if down else -5), label, 10, "middle", "bold", color)

    def legend(self, x, y, items):
        self.add(f'<rect x="{x}" y="{y}" width="300" height="{24 + 20 * len(items)}" rx="6" fill="#fafafa" stroke="#b0bec5"/>')
        self.text(x + 12, y + 18, "Legende (Farben sind ein Vorschlag)", 12, weight="bold")
        for i, (color, txt) in enumerate(items):
            yy = y + 38 + i * 20
            self.add(f'<line x1="{x + 12}" y1="{yy - 4}" x2="{x + 52}" y2="{yy - 4}" stroke="{color}" stroke-width="4"/>')
            self.text(x + 60, yy, txt, 11)

    def save(self, name):
        self.parts.append("</svg>")
        (OUT / name).write_text("\n".join(self.parts), encoding="utf-8")


def fahrzeug():
    s = Svg(1300, 800, "Verkabelung Fahrzeug – Condor A350")

    # Batterie
    s.box(40, 290, 150, 160, "Batterie 12 V", "#fff8e1")
    s.pin(190, 330, "+", "right", 14)
    s.pin(190, 410, "−", "right", 14)

    # Bestehendes Bordnetz
    s.box(300, 60, 300, 150, "Bordnetz (Bestand)", "#eceff1",
          ["Sicherungskasten 6-fach", "Zündung, Licht, Hupe", "Masseschiene am Sicherungskasten"])
    s.pin(300, 110, "")
    s.pin(600, 110, "", "right")
    s.pin(450, 210, "Masseschiene", "bottom", 10)

    # Zündschloss
    s.box(700, 50, 250, 170, "Zündschloss (Scheinwerfer)", "#e8f5e9", ["Schlüssel ist der Unterbrecher"])
    s.pin(700, 110, "", "left")
    s.pin(950, 110, "steckt: Hupe, Bremslicht", "right")
    s.pin(950, 150, "links: + Standlicht, Rücklicht", "right")
    s.pin(950, 190, "rechts: + Scheinwerfer, Rücklicht", "right")

    # Inline-Sicherung Blackbox
    s.box(1020, 280, 120, 46, "Inline 5 A", "#ffebee")
    s.pin(1080, 280, "", "top")
    s.pin(1080, 326, "", "bottom")

    # Blackbox
    s.box(900, 390, 330, 250, "Blackbox", "#ede7f6",
          ["4-adriges Kabel durch M12-Verschraubung", "Ader 1 Plus, Ader 2 Masse, 2 Reserve", "innen: siehe Verkabelung Blackbox"])
    s.pin(900, 500, "Plus", "left")
    s.pin(900, 580, "Masse", "left")

    # Sicherung Zuleitung Batterie
    s.box(190, 230, 120, 46, "15 A", "#ffebee")
    s.pin(250, 230, "", "top")
    s.pin(250, 276, "", "bottom")

    # Sicherung XT60 (Steckplatz im Sicherungskasten)
    s.box(300, 620, 120, 46, "Kasten 15 A", "#ffebee")
    s.pin(360, 620, "", "top")
    s.pin(360, 210, "", "bottom")
    s.pin(420, 643, "")

    # XT60
    s.box(620, 640, 160, 90, "XT60E-F Ladeport", "#fffde7", ["auf XT60-Halter"])
    s.pin(620, 680, "+", "left", 14)
    s.pin(620, 715, "−", "left", 14)

    # Leitungen
    s.wire([(190, 330), (250, 330), (250, 276)], C["plus"], 4)
    s.wire([(250, 230), (250, 110), (300, 110)], C["plus"], 4)
    s.wire([(600, 110), (700, 110)], C["plus"], 3, "bestehend", 0, -8)
    s.dot(1000, 110, C["ign"])
    s.wire([(950, 110), (1000, 110)], C["ign"], 2.5)
    s.wire([(1000, 110), (1000, 250), (1080, 250), (1080, 280)], C["ign"], 2, "Abgriff 0,75", 1, 0, dx=-6, anchor="end")
    s.wire([(1080, 326), (1080, 350), (860, 350), (860, 500), (900, 500)], C["ign"], 2.5, "Ader 1 – Plus", 2)
    s.wire([(900, 580), (450, 580), (450, 210)], C["gnd"], 2, "Ader 2 – Masse", 0, -8)
    s.wire([(190, 410), (220, 410), (220, 440)], C["gnd"], 4)
    s.dot(220, 440, C["gnd"])
    s.wire([(220, 440), (220, 470), (450, 470)], C["gnd"], 4)
    s.dot(450, 470, C["gnd"])
    s.wire([(360, 210), (360, 620)], C["plus"], 5)
    s.wire([(420, 643), (560, 643), (560, 680), (620, 680)], C["plus"], 5, "rot 12 AWG", 0)
    s.wire([(220, 440), (220, 715), (620, 715)], C["gnd"], 5, "schwarz 12 AWG", 1, 16)

    s.text(40, 770, "Blackbox läuft, solange der Schlüssel steckt; abgezogen ist sie stromlos.  "
           "15 A in der Zuleitung nah an der Batterie, 15 A für XT60 im Sicherungskasten.  Wippschalter S1 sitzt in der Blackbox.", 11, color="#455a64")

    s.legend(960, 660, [(C["plus"], "Batterie-Plus (abgesichert)"), (C["ign"], "Schlüssel steckt (geschaltet)"),
                        (C["gnd"], "Masse")])
    s.save("verkabelung_fahrzeug.svg")


def ausbau(s):
    """Unterer Teil der Blackbox-Skizze: Sensoren und Display. Gleiche Netznamen sind verbunden."""
    g, v, sig, grey = C["gnd"], C["v33"], C["sig"], "#455a64"
    s.add('<line x1="20" y1="900" x2="1300" y2="900" stroke="#b0bec5" stroke-width="1.5" stroke-dasharray="8 5"/>')
    s.text(20, 930, "Ausbau Stufe 1: Sensoren und Display", 17, weight="bold")
    s.text(400, 930, "(gleiche Netznamen sind verbunden, RPM = GPIO4, TEMP = GPIO7, SDA = GPIO8, SCL = GPIO9)", 11, color=grey)

    # IMU
    s.box(110, 960, 150, 150, "GY-521 (IMU)", "#fffde7", ["0x68"])
    for n, y, net, c in [("VCC", 1015, "3V3", v), ("GND", 1040, "GND", g), ("SDA", 1065, "SDA", sig), ("SCL", 1090, "SCL", sig)]:
        s.pin(110, y, n, "left")
        s.flag(110, y, net, c)
    s.text(185, 1128, "INT, AD0, XDA, XCL offen", 10, "middle", color=grey)

    # DS18B20
    s.box(410, 960, 150, 125, "Klemme DS18B20", "#e0f2f1", ["Fühler extern"])
    for n, y, net, c in [("G", 1015, "GND", g), ("V", 1040, "3V3", v), ("D", 1065, "TEMP", sig)]:
        s.pin(410, y, n, "left")
        s.flag(410, y, net, c)
    s.text(485, 1103, "Pullup 5,1 kΩ sitzt", 10, "middle", color=grey)
    s.text(485, 1117, "schon auf der Platine", 10, "middle", color=grey)
    s.wire([(560, 1040), (600, 1040)], sig, 1.8)
    s.text(606, 1036, "DS18B20", 10, color=grey)
    s.text(606, 1049, "3 Adern", 10, color=grey)

    # Display
    s.box(1080, 960, 170, 150, "OLED SH1106", "#e8eaf6", ["0x3C, im Cockpit"])
    for n, y, net, c in [("VCC", 1015, "3V3", v), ("GND", 1040, "GND", g), ("SDA", 1065, "SDA", sig), ("SCL", 1090, "SCL", sig)]:
        s.pin(1080, y, n, "left")
        s.flag(1080, y, net, c)
    s.text(1165, 1128, "Modul: GND, VDD, SCK, SDA", 10, "middle", color="#c62828")

    # Drehzahl
    s.box(700, 960, 210, 290, "PC817 (Drehzahl)", "#fbe9e7", ["eigene kleine Platine"])
    s.pin(910, 1080, "4 Kollektor", "right")
    s.pin(910, 1200, "3 Emitter", "right")
    s.pin(700, 1080, "1 Anode", "left")
    s.pin(700, 1200, "2 Kathode", "left")
    s.wire([(910, 1080), (960, 1080)], sig, 1.8)
    s.text(964, 1084, "RPM", 11, weight="bold", color=sig)
    s.dot(935, 1080, sig)
    s.wire([(935, 1080), (935, 1062)], v, 2)
    s.add('<rect x="929" y="1026" width="12" height="36" fill="#ffffff" stroke="#455a64" stroke-width="2"/>')
    s.wire([(935, 1026), (935, 1008)], v, 2)
    s.text(935, 1002, "3V3", 10, "middle", "bold", v)
    s.text(947, 1048, "R2 10 kΩ", 10, color=grey)
    s.flag(910, 1200, "GND", g, "right")
    # Eingang: R1 in Reihe, D7 antiparallel zur LED (Kathode an Pin 1)
    s.wire([(700, 1080), (620, 1080), (620, 1150), (590, 1150)], sig, 1.8)
    s.add('<rect x="554" y="1144" width="36" height="12" fill="#ffffff" stroke="#455a64" stroke-width="2"/>')
    s.text(572, 1138, "R1 (4,7 kΩ / 1 W)", 10, "middle", color=grey)
    s.wire([(554, 1150), (470, 1150)], sig, 1.8)
    s.wire([(700, 1200), (470, 1200)], g, 2)
    s.dot(660, 1080, sig)
    s.dot(660, 1200, g)
    s.wire([(660, 1080), (660, 1200)], grey, 1.8)
    s.add('<polygon points="650,1150 670,1150 660,1132" fill="#455a64"/>')
    s.add('<line x1="649" y1="1131" x2="671" y2="1131" stroke="#455a64" stroke-width="3"/>')
    s.text(652, 1172, "D7", 10, "end", color=grey)
    s.text(652, 1184, "1N914", 10, "end", color=grey)
    s.box(290, 1135, 180, 85, "Drehzahlsignal", "#ffffff", ["geplant: 2 × Gelb vom Stator", "zuerst Spannung messen"])
    s.text(480, 1145, "Signal", 10, color=grey)
    s.text(480, 1215, "zweite gelbe Ader", 10, color=grey)

    s.text(40, 1275, "• Display, DS18B20 und Drehzahl gehen durch die zweite Kabelverschraubung M12. "
           "Drehzahlleitung verdrillen und getrennt vom Displaykabel führen.", 11)
    s.text(40, 1291, "• D6 trennt den LM2596 von USB. Ob auch der Laptop geschützt ist, hängt vom Super Mini ab: "
           "Regel mit dem abgezogenen Schlüssel gilt weiter.", 11)


def blackbox():
    s = Svg(1320, 1300, "Verkabelung in der Blackbox")

    # Kabelverschraubung
    s.box(40, 60, 130, 320, "Kabel-", "#eceff1", ["verschraubung", "M12 (Rückwand)"])
    s.pin(170, 170, "Plus", "right")
    s.pin(170, 230, "(Reserve)", "right")
    s.pin(170, 290, "(Reserve)", "right")
    s.pin(170, 350, "Masse", "right")

    # Schalter
    s.box(230, 140, 100, 60, "S1 KCD11", "#fff3e0", ["Rückwand"])
    s.pin(230, 170, "")
    s.pin(330, 170, "")

    # Lochraster
    s.box(400, 100, 200, 140, "Lochraster", "#fff8e1", ["Verpolschutz D1, C6 0,22 µF", "Masse-Stern"])
    s.pin(400, 170, "+12V_S1", "left")
    s.pin(400, 220, "GND", "left")
    s.pin(600, 170, "+12V_PROT", "right")

    # INA226
    s.box(710, 90, 170, 140, "INA226", "#ffebee", ["Shunt 10 mΩ"])
    s.pin(710, 130, "IN+", "left")
    s.pin(880, 130, "IN−", "right")
    s.pin(880, 165, "VBUS", "right")
    for i, n in enumerate(["VCC", "GND", "SDA", "SCL", "ALER"]):
        s.pin(730 + i * 32, 230, n, "bottom", 10)

    # LM2596
    s.box(960, 60, 170, 160, "LM2596HVS", "#e3f2fd", ["auf 5,1 V einstellen!"])
    s.pin(960, 130, "IN+", "left")
    s.pin(960, 190, "IN−", "left")
    s.pin(1130, 130, "OUT+", "right")
    s.pin(1130, 190, "OUT−", "right")

    # ESP32
    s.box(920, 400, 220, 290, "ESP32-S3 Super Mini", "#eceff1")
    left = [("5V", 440), ("GND", 470), ("3V3", 500), ("GPIO1", 530), ("GPIO4", 560), ("GPIO7", 590), ("GPIO8", 620), ("GPIO9", 650)]
    for n, y in left:
        s.pin(920, y, n, "left")
    right = [("GPIO5", 430), ("GPIO6", 455), ("GPIO10", 530), ("GPIO11", 560), ("GPIO12", 590), ("GPIO13", 620)]
    for n, y in right:
        s.pin(1140, y, n, "right")

    # GPS und SD
    s.box(1200, 350, 100, 135, "GPS", "#e8f5e9", ["G10A-F30"])
    for n, y in [("V", 405), ("T", 430), ("R", 455), ("G", 478)]:
        s.pin(1200, y, n, "left")
    s.text(1268, 445, "P, E", 10, "middle", color="#455a64")
    s.text(1268, 458, "offen", 10, "middle", color="#455a64")
    s.box(1200, 490, 100, 200, "microSD", "#e8eaf6")
    for n, y in [("CS", 530), ("MOSI", 560), ("CLK", 590), ("MISO", 620), ("VCC", 650), ("GND", 675)]:
        s.pin(1200, y, n, "left")

    # USB-PD
    s.box(230, 600, 230, 110, "SW3518S (Ausbau)", "#f3e5f5", ["12 V → USB-C PD, USB-A", "Buchsen durch die Rückwand"])
    s.pin(230, 640, "IN+", "left")
    s.pin(230, 680, "IN−", "left")

    # Leistung
    s.wire([(170, 170), (230, 170)], C["plus"], 3)
    s.wire([(330, 170), (400, 170)], C["plus"], 3)
    # D5 TSF20H150C für das PD-Modul, abgezweigt nach S1
    s.dot(360, 170, C["plus"])
    s.wire([(360, 170), (360, 540)], C["plus"], 2.5)
    s.add('<polygon points="350,540 370,540 360,558" fill="#455a64"/>')
    s.add('<line x1="348" y1="559" x2="372" y2="559" stroke="#455a64" stroke-width="3"/>')
    s.text(378, 554, "D5 TSF20H150C (nur mit SW3518S)", 10, color="#455a64")
    s.wire([(360, 559), (360, 580), (200, 580), (200, 640), (230, 640)], C["usb"], 2.5)
    s.wire([(170, 350), (190, 350), (190, 380)], C["gnd"], 2.5)
    s.ground(190, 380, "Masse-Stern")
    s.wire([(400, 220), (385, 220), (385, 240)], C["gnd"], 2)
    s.ground(385, 240)
    s.wire([(230, 680), (215, 680), (215, 720)], C["gnd"], 2)
    s.ground(215, 720)

    s.wire([(600, 170), (670, 170), (670, 130), (710, 130)], C["plus"], 3)
    s.wire([(880, 130), (960, 130)], C["plus"], 3)
    s.wire([(880, 165), (905, 165), (905, 130)], C["plus"], 1.5)
    s.dot(905, 130, C["plus"])
    s.wire([(960, 190), (945, 190), (945, 245)], C["gnd"], 2)
    s.ground(945, 245)
    s.wire([(1130, 190), (1150, 190), (1150, 205)], C["gnd"], 2)
    s.ground(1150, 205)
    s.wire([(1130, 130), (1180, 130), (1180, 330), (890, 330), (890, 440), (920, 440)], C["v5"], 2.5, "+5,1 V", 2, -6, dx=90)
    # D6 1N5817 zwischen LM2596 und ESP
    s.add('<polygon points="1010,320 1010,340 992,330" fill="#455a64"/>')
    s.add('<line x1="991" y1="319" x2="991" y2="341" stroke="#455a64" stroke-width="3"/>')
    s.text(1000, 312, "D6 1N5817 (Ring zum ESP)", 10, "middle", color="#455a64")
    # Elko
    s.dot(890, 380, C["v5"])
    s.wire([(890, 380), (860, 380)], C["v5"], 2)
    s.add('<line x1="852" y1="368" x2="852" y2="392" stroke="#455a64" stroke-width="3"/>')
    s.add('<path d="M842,368 Q836,380 842,392" fill="none" stroke="#455a64" stroke-width="3"/>')
    s.wire([(838, 380), (825, 380), (825, 395)], C["gnd"], 2)
    s.ground(825, 395)
    s.text(852, 360, "C5 470 µF (optional)", 10, "middle", color="#455a64")

    # ESP-Versorgung
    s.flag(920, 470, "GND", C["gnd"])
    s.flag(920, 500, "3V3", C["v33"])
    s.vflag(730, 230, "3V3", C["v33"])
    s.vflag(762, 230, "GND", C["gnd"])
    s.flag(1200, 405, "3V3", C["v33"])
    s.flag(1200, 478, "GND", C["gnd"])
    s.flag(1200, 650, "3V3", C["v33"])
    s.flag(1200, 675, "GND", C["gnd"])
    s.flag(920, 560, "RPM", C["sig"])
    s.flag(920, 590, "TEMP", C["sig"])

    # Signale
    s.wire([(794, 230), (794, 620), (920, 620)], C["sig"], 1.8, "SDA", 1, -4)
    s.wire([(826, 230), (826, 650), (920, 650)], C["sig"], 1.8, "SCL", 1, -4)
    s.wire([(858, 230), (858, 290), (870, 290), (870, 530), (920, 530)], C["sig"], 1.8, "ALERT", 3, -4)
    s.wire([(1140, 430), (1200, 430)], C["sig"], 1.8)
    s.wire([(1140, 455), (1200, 455)], C["sig"], 1.8)
    for y1, y2 in [(530, 530), (560, 560), (590, 590), (620, 620)]:
        s.wire([(1140, y1), (1200, y2)], C["sig"], 1.8)

    s.text(40, 760, "Hinweise:", 12, weight="bold")
    s.text(40, 780, "• Alle Massen sternförmig an einem Punkt zusammenführen (Masse-Stern an der Kabelverschraubung). USB-C des ESP nur bei abgezogenem Schlüssel anstecken.", 11)
    s.text(40, 798, "• I2C-Pullups sind auf dem INA226-Modul. GY-521 und Display hängen parallel an SDA/SCL.", 11)
    s.text(40, 816, "• Pinbelegung der INA226-Schraubklemme und GPS-Pin E vor dem Anschliessen am Aufdruck prüfen.", 11)

    s.legend(990, 710, [(C["plus"], "12 V (VBAT)"), (C["v5"], "5,1 V"), (C["v33"], "3,3 V"),
                        (C["usb"], "USB-Plus (nach D5)"), (C["sig"], "Signal"), (C["gnd"], "Masse")])
    ausbau(s)
    s.save("verkabelung_blackbox.svg")


# ---------- Verteilerplatine 20 x 50 mm ----------
# (Name, Reihe, erste Spalte, Netze). Ansicht von oben (Bestückungsseite), Reihe 1 = vorne (Nasen)
XH = [
    ("J1 INA226", 1, 1, ["3V3", "GND", "SDA", "SCL"]),
    ("J2 GY-521", 1, 6, ["3V3", "GND", "SDA", "SCL"]),
    ("J3 OLED", 1, 11, ["3V3", "GND", "SDA", "SCL"]),
    ("J4 LM2596", 1, 16, ["GND", "5V_BUCK"]),
    ("J5 DS18B20", 5, 1, ["GND", "3V3", "TEMP"]),
    ("J6 GPS", 5, 5, ["GND", "3V3", "T", "R", "leer"]),
    ("J7 ESP32", 5, 11, ["TEMP", "SCL", "SDA", "3V3", "GND", "5V"]),
]
# Verbindungen auf der Unterseite: (Netz, blank/isoliert, Punkte als (Spalte, Reihe))
LINKS = [
    ("GND", True, [(1, 2), (17, 2)]), ("3V3", True, [(1, 4), (17, 4)]),
    *[("GND", True, [(c, 1), (c, 2)]) for c in (2, 7, 12, 16)],
    *[("3V3", False, [(c, 1), (c, 4)]) for c in (1, 6, 11)],
    *[("3V3", True, [(c, 5), (c, 4)]) for c in (2, 6, 14)],
    *[("GND", False, [(c, 5), (c, 2)]) for c in (1, 5, 15)],
    ("SDA", False, [(3, 1), (8, 1)]), ("SDA", False, [(8, 1), (13, 1)]), ("SDA", False, [(13, 1), (13, 5)]),
    ("SCL", False, [(4, 1), (9, 1)]), ("SCL", False, [(9, 1), (14, 1)]), ("SCL", False, [(14, 1), (12, 5)]),
    ("TEMP", False, [(3, 5), (11, 5)]),
    ("5V_BUCK", False, [(17, 1), (18, 3)]), ("5V", False, [(14, 3), (16, 5)]),
    ("GND", True, [(3, 3), (3, 2)]), ("3V3", True, [(4, 3), (4, 4)]),
    ("T", False, [(7, 5), (7, 3)]), ("R", False, [(8, 5), (8, 3)]),
    ("5V", True, [(16, 5), (17, 5)]), ("GND", False, [(18, 5), (17, 2)]),   # C5
]
PARTS = [("D6 1N5817", (18, 3), (14, 3), "5V_BUCK", "5V")]
# Lötpunkte für einzelne Adern von oben: (Punkt, Netz, Beschriftung)
PADS = [((3, 3), "GND", "SD GND"), ((4, 3), "3V3", "SD VCC"), ((7, 3), "T", "IO5"), ((8, 3), "R", "IO6"),
        ((17, 5), "5V", "C5 +"), ((18, 5), "GND", "C5 −")]
NETCOL = {"3V3": C["v33"], "GND": C["gnd"], "SDA": "#1565c0", "SCL": "#7b1fa2", "TEMP": "#ef6c00",
          "5V": C["v5"], "5V_BUCK": "#8d6e63", "leer": "#bdbdbd", "T": "#0288d1", "R": "#388e3c"}


def lochraster_pruefen():
    """Jeder Punkt gehört zu genau einem Netz, jedes Netz ist zusammenhängend."""
    pin = {}
    def setze(pt, net):
        assert pin.setdefault(pt, net) == net, f"Kurzschluss an {pt}: {pin[pt]} / {net}"
    parent = {}
    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for _, r, c0, nets in XH:
        for i, n in enumerate(nets):
            if n != "leer":
                setze((c0 + i, r), n)
                find((c0 + i, r))
    for _, a, b, na, nb in PARTS:
        setze(a, na), setze(b, nb)
        find(a), find(b)
    for pt, net, _ in PADS:
        setze(pt, net)
        find(pt)
    for net, blank, pts in LINKS:
        (c1, r1), (c2, r2) = pts
        if blank:   # blanker Draht berührt alle Löcher dazwischen
            pts = [(c, r) for c in range(min(c1, c2), max(c1, c2) + 1) for r in range(min(r1, r2), max(r1, r2) + 1)]
        for pt in pts:
            setze(pt, net)
            parent[find(pt)] = find(pts[0])
    for net in set(pin.values()):
        assert len({find(p) for p, n in pin.items() if n == net}) == 1, f"Netz {net} nicht verbunden"


def lochraster():
    lochraster_pruefen()
    s = Svg(1120, 1010, "Verteilerplatine 20 × 50 mm mit JST-XH")
    g = 48
    def xy(c, r, oy):
        return 110 + (c - 1) * g, oy + (6 - r) * g      # Reihe 1 unten = vorne
    def raster(oy, titel):
        s.text(20, oy - 62, titel, 15, weight="bold")
        s.add(f'<rect x="62" y="{oy - 40}" width="{17 * g + 96}" height="{5 * g + 80}" rx="6" fill="#fff8e1" stroke="#a1887f" stroke-width="2"/>')
        for c in range(1, 19):
            for r in range(1, 7):
                x, y = xy(c, r, oy)
                s.add(f'<circle cx="{x}" cy="{y}" r="4" fill="#ffffff" stroke="#a1887f"/>')
            s.text(xy(c, 1, oy)[0], oy + 5 * g + 58, str(c), 11, "middle", color="#455a64")
        for r in range(1, 7):
            s.text(48, xy(1, r, oy)[1] + 4, f"R{r}", 11, "end", color="#455a64")
    oy = 135
    raster(oy, "Bestückung (Ansicht von oben, R1 = vorne bei den Nasen, Spalten von links)")
    for name, r, c0, nets in XH:
        x0, y = xy(c0, r, oy)
        w = (len(nets) - 1) * g + 88
        top = y - 64 if r == 1 else y - 44
        s.add(f'<rect x="{x0 - 44}" y="{top}" width="{w}" height="108" rx="4" fill="#eceff1" fill-opacity="0.95" stroke="#455a64" stroke-width="2"/>')
        s.text(x0 - 44 + w / 2, top + (18 if r == 1 else 98), name, 12, "middle", "bold")
        for i, n in enumerate(nets):
            x = x0 + i * g
            s.add(f'<circle cx="{x}" cy="{y}" r="7" fill="{NETCOL[n]}"/>')
            s.text(x, y - 14 if r == 1 else y + 24, "5V BK" if n == "5V_BUCK" else n, 11, "middle", "bold", NETCOL[n] if n != "leer" else "#757575")
    for name, a, b, na, nb in PARTS:
        (x1, y1), (x2, y2) = xy(*a, oy), xy(*b, oy)
        s.wire([(x1, y1), (x2, y2)], "#455a64", 2)
        xm = (x1 + x2) / 2
        s.add(f'<rect x="{xm - 50}" y="{y1 - 13}" width="100" height="26" rx="4" fill="#ffffff" stroke="#455a64" stroke-width="2"/>')
        if name.startswith("D6"):
            s.add(f'<rect x="{xm - 44}" y="{y1 - 13}" width="7" height="26" fill="#455a64"/>')
        s.text(xm + 3, y1 + 4, name, 11, "middle")
    for pt, n, txt in PADS:
        x, y = xy(*pt, oy)
        s.add(f'<rect x="{x - 7}" y="{y - 7}" width="14" height="14" fill="{NETCOL[n]}"/>')
        if pt[1] == 5:
            s.text(x + (2 if pt[0] == 17 else 6), y - 14, txt, 11, "middle", "bold", NETCOL[n])
            continue
        s.text(x + (-12 if pt[0] in (3, 7) else 12), y + 4, txt, 11, "end" if pt[0] in (3, 7) else "start", "bold", NETCOL[n])
    oy = 610
    raster(oy, "Verdrahtung der Unterseite, von OBEN durchgesehen (dick = blanker Draht, gestrichelt = isoliert)")
    for net, blank, pts in LINKS:
        p = [xy(c, r, oy) for c, r in pts]
        (x1, y1), (x2, y2) = p
        if y1 == y2 and not blank:          # Bogen, damit sich SDA, SCL und TEMP nicht verdecken
            d = {"SDA": 20, "SCL": 32, "TEMP": -26}[net]
            p = [(x1, y1), (x1 + 8, y1 + d), (x2 - 8, y2 + d), (x2, y2)]
        s.wire(p, NETCOL[net], 5 if blank else 2.5, dash=None if blank else "7 4")
    for _, r, c0, nets in XH:
        for i, n in enumerate(nets):
            x, y = xy(c0 + i, r, oy)
            s.add(f'<circle cx="{x}" cy="{y}" r="7" fill="{NETCOL[n]}"/>')
    for _, a, b, na, nb in PARTS:
        for pt, n in ((a, na), (b, nb), *((q[0], q[1]) for q in PADS)):
            x, y = xy(*pt, oy)
            s.add(f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" fill="{NETCOL[n]}"/>')
    x = 70
    for n in ("3V3", "GND", "SDA", "SCL", "TEMP", "T", "R", "5V", "5V_BUCK"):
        s.add(f'<circle cx="{x}" cy="965" r="7" fill="{NETCOL[n]}"/>')
        s.text(x + 12, 969, n, 12)
        x += 105
    s.text(70, 995, "Kreise = Steckerpins, Quadrate = D6 und Lötpunkte für einzelne Adern. Isolierte Drähte dürfen die blanken Schienen kreuzen.", 11)
    s.save("lochraster.svg")


def lochraster_loeten():
    """Lötseite gespiegelt, wie sie beim Löten vor einem liegt, mit nummerierten Drähten."""
    lochraster_pruefen()
    s = Svg(1120, 1010, "Verteilerplatine: Lötseite (Blick auf die UNTERSEITE)")
    g, ox, oy = 52, 90, 150
    def xy(c, r):
        return ox + (18 - c) * g, oy + (6 - r) * g
    s.text(20, 62, "Platine von oben nach links/rechts umgedreht: Spalte 18 liegt links, Spalte 1 rechts. R1 bleibt unten (Seite mit den Nasen).", 13, color="#c62828", weight="bold")
    s.add(f'<rect x="{ox - 45}" y="{oy - 42}" width="{17 * g + 90}" height="{5 * g + 100}" rx="6" fill="#fff8e1" stroke="#a1887f" stroke-width="2"/>')
    for c in range(1, 19):
        for r in range(1, 7):
            x, y = xy(c, r)
            s.add(f'<circle cx="{x}" cy="{y}" r="4" fill="#ffffff" stroke="#a1887f"/>')
        s.text(xy(c, 6)[0], oy - 50, str(c), 12, "middle", "bold", "#455a64")
        s.text(xy(c, 1)[0], oy + 5 * g + 76, str(c), 12, "middle", "bold", "#455a64")
    for r in range(1, 7):
        s.text(36, xy(1, r)[1] + 4, f"R{r}", 12, "end", "bold", "#455a64")
    nr, liste, marken = 0, [], []
    for net, blank, pts in LINKS:
        a, b = xy(*pts[0]), xy(*pts[1])
        if blank:
            s.wire([a, b], NETCOL[net], 6)
            continue
        nr += 1
        liste.append((nr, net, pts))
        if a[1] == b[1]:
            d = {"SDA": 22, "SCL": 42, "TEMP": -26}[net]
            weg = [a, (a[0] - 10, a[1] + d), (b[0] + 10, b[1] + d), b]
            m = ((a[0] + b[0]) / 2, a[1] + d)
        elif a[0] == b[0]:
            d = {"GND": 15, "3V3": -15}.get(net, 0)
            weg = [a, (a[0] + d, a[1] + (12 if b[1] > a[1] else -12)), (b[0] + d, b[1] - (12 if b[1] > a[1] else -12)), b]
            f = {"GND": 0.5, "3V3": 0.5, "SDA": 0.13}.get(net, 0.27 if net in ("T", "R") else 0.5)
            m = (a[0] + d, a[1] + (b[1] - a[1]) * f)
        else:
            weg, m = [a, b], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        s.wire(weg, NETCOL[net], 2.5, dash="7 4")
        marken.append((m, nr, net))
    for _, r, c0, nets in XH:
        for i, n in enumerate(nets):
            x, y = xy(c0 + i, r)
            s.add(f'<circle cx="{x}" cy="{y}" r="8" fill="{NETCOL[n]}"/>')
    einzel = [(q[0], q[1]) for q in PADS] + [(PARTS[0][1], PARTS[0][3]), (PARTS[0][2], PARTS[0][4])]
    for pt, n in einzel:
        x, y = xy(*pt)
        s.add(f'<rect x="{x - 7}" y="{y - 7}" width="14" height="14" fill="{NETCOL[n]}"/>')
    x, y = xy(*PARTS[0][2])
    s.text(x - 12, y + 4, "D6 Ring", 10, "end", "bold", C["v5"])
    for (x, y), n, net in marken:
        s.add(f'<circle cx="{x}" cy="{y}" r="9" fill="#ffffff" stroke="{NETCOL[net]}" stroke-width="2"/>')
        s.text(x, y + 4, str(n), 10, "middle", "bold", NETCOL[net])
    y0 = 545
    s.text(20, y0, "1. Blanker Draht (dick)", 14, weight="bold")
    for i, t in enumerate(["GND-Schiene: R2, Spalte 1 bis 17", "GND kurz: R1–R2 in Spalte 2, 7, 12, 16 und R3–R2 in Spalte 3",
                           "3V3-Schiene: R4, Spalte 1 bis 17", "3V3 kurz: R5–R4 in Spalte 2, 6, 14 und R3–R4 in Spalte 4", "5V kurz: R5, Spalte 16–17 (für C5)"]):
        s.text(30, y0 + 24 + i * 20, t, 12, color=NETCOL["GND" if i < 2 else "3V3" if i < 4 else "5V"])
    s.text(20, y0 + 125, "2. Isolierter Draht (gestrichelt), Spalte / Reihe", 14, weight="bold")
    for i, (n, net, ((c1, r1), (c2, r2))) in enumerate(liste):
        s.text(30 + (i // 6) * 340, y0 + 150 + (i % 6) * 22, f"{n}:  {net}   {c1}/R{r1}  →  {c2}/R{r2}", 13, color=NETCOL[net], weight="bold")
    s.text(20, y0 + 305, "3. Von oben einlöten", 14, weight="bold")
    for i, t in enumerate(["D6: Ring in 14/R3, andere Seite in 18/R3.   C5 (470 µF / 10 V): Plus in 17/R5, Minus (Streifen) in 18/R5",
                           "Adern: 3/R3 = SD GND,  4/R3 = SD VCC,  7/R3 = ESP IO5,  8/R3 = ESP IO6"]):
        s.text(30, y0 + 329 + i * 20, t, 12)
    s.text(20, y0 + 385, "Vor dem Anstecken: kein Durchgang zwischen GND, 3V3, 5V (16/R5) und 5V_BUCK (17/R1).", 13, weight="bold", color="#c62828")
    s.save("lochraster_loeten.svg")


# Wirkliche Aderfarben und geschätzte Längen (aus den Modulpositionen in enclosure/gehaeuse.scad)
ADER = {"3V3": "#d32f2f", "GND": "#212121", "SDA": "#1565c0", "SCL": "#fdd835", "TEMP": "#43a047", "T": "#1565c0", "R": "#43a047",
        "5V": "#d32f2f", "5V_BUCK": "#d32f2f", "leer": "#bdbdbd"}
LAENGE = {"J1": "13 cm", "J2": "18 cm", "J3": "später", "J4": "14 cm", "J5": "20 cm", "J6": "Originalkabel", "J7": "10 cm"}
ZUSCHNITT = [("Rot", "#d32f2f", [20, 18, 14, 13, 10, 10, 8, 3]), ("Schwarz", "#212121", [20, 18, 14, 13, 10, 8, 3]),
             ("Blau", "#1565c0", [18, 13, 10, 8, 7]), ("Gelb", "#fdd835", [18, 13, 10, 7]),
             ("Grün", "#43a047", [20, 10, 8, 7]), ("Weiss", "#ffffff", [11, 7])]


def anschluesse(echt=False):
    """Alle Kabel von der Verteilerplatine zu den Modulen (Belegung kommt aus XH und PADS).

    echt=True: Kabelplan mit den wirklichen Aderfarben, Längen und Zuschnitt.
    """
    nc = ADER if echt else NETCOL
    tx = (lambda n: "#212121") if echt else (lambda n: NETCOL[n])

    def draht(pts, farbe, breite):
        if echt:        # dunkler Rand, damit Weiss und Gelb sichtbar sind
            s.wire(pts, "#424242", 7)
            breite = 4.5
        s.wire(pts, farbe, breite)

    def schild(x, y, t):
        b = len(t) * 8 + 14
        s.add(f'<rect x="{x - b / 2}" y="{y - 12}" width="{b}" height="24" rx="5" fill="#ffffff" stroke="#212121" stroke-width="1.5"/>')
        s.text(x, y + 5, t, 13, "middle", "bold")

    s = Svg(1420, 1330, "Kabelplan: Farben und Längen (Verteilerplatine von oben gesehen)" if echt
            else "Alle Anschlüsse der Blackbox (Verteilerplatine von oben gesehen)")
    g, x0 = 60, 250
    col = lambda c: x0 + (c - 1) * g
    module = {      # Stecker: (Titel, Zusatz, Aufdruck am Modul je Netz)
        "J1": ("INA226", ["Strom und Spannung"], {"3V3": "VCC"}),
        "J2": ("GY-521", ["Lagesensor"], {"3V3": "VCC"}),
        "J3": ("OLED 1,3 Zoll", ["Modul: GND VDD SCK SDA"], {"3V3": "VDD", "SCL": "SCK"}),
        "J4": ("LM2596", ["auf 5,1 V stellen"], {"GND": "OUT−", "5V_BUCK": "OUT+"}),
        "J5": ("DS18B20", ["Klemmenplatine"], {"3V3": "VCC", "TEMP": "DAT"}),
        "J6": ("GPS G10A-F30", ["P und E bleiben offen"], {"GND": "G", "3V3": "V"}),
        "J7": ("ESP32-S3 Super Mini", [], {"TEMP": "IO7", "SCL": "IO9", "SDA": "IO8"}),
    }
    s.add('<rect x="205" y="455" width="1110" height="270" rx="8" fill="#fff8e1" stroke="#a1887f" stroke-width="2"/>')
    # Module und Stecker
    for name, r, c0, nets in XH:
        j = name.split()[0]
        titel, sub, druck = module[j]
        xl, w = col(c0) - 27, (len(nets) - 1) * g + 54
        oben = r == 5
        jy, my, mh = (470, 200, 100) if oben else (650, 830, 100)
        if j == "J7":
            my, mh = 80, 220
        s.box(xl, my, w, mh, titel, "#eceff1", sub)
        s.add(f'<rect x="{xl}" y="{jy}" width="{w}" height="60" rx="4" fill="#ffffff" stroke="#455a64" stroke-width="2"/>')
        s.text(xl + w / 2, jy + (52 if oben else 16), f"{j} ({len(nets)}-polig)", 12, "middle", "bold")
        for i, n in enumerate(nets):
            x = col(c0 + i)
            py = jy + 14 if oben else jy + 46
            s.text(x, py + (20 if oben else -13), f"Sp. {c0 + i}", 10, "middle", color="#455a64")
            s.add(f'<circle cx="{x}" cy="{py}" r="6" fill="{nc[n]}"/>')
            if n == "leer":
                continue
            m = my + mh if oben else my
            draht([(x, py), (x, m)], nc[n], 3)
            s.add(f'<circle cx="{x}" cy="{m}" r="5" fill="{nc[n]}"/>')
            s.text(x, m + (-10 if oben else 62), druck.get(n, n), 12, "middle", "bold", tx(n))
    # microSD: Versorgung von der Platine, SPI direkt vom ESP
    s.box(20, 540, 165, 120, "", "#e8eaf6")
    s.text(35, 600, "microSD", 14, weight="bold")
    for pt, net, y, txt in ((PADS[0][0], "GND", 577, "GND"), (PADS[1][0], "3V3", 612, "VCC")):
        draht([(col(pt[0]), y), (185, y)], nc[net], 3)
        s.add(f'<circle cx="185" cy="{y}" r="5" fill="{nc[net]}"/>')
        s.text(175, y + 4, txt, 12, "end", "bold", tx(net))
        s.add(f'<rect x="{col(pt[0]) - 7}" y="{y - 7}" width="14" height="14" fill="{nc[net]}"/>')
        s.text(col(pt[0]) + 12, y + 4, f"{pt[0]}/R3", 11, weight="bold", color=tx(net))
    esp_l, esp_r = col(11) - 27, col(16) + 27
    spi = "#6d4c41"
    spi_ader = ["#ffffff", C["sig"], "#fdd835", "#43a047"]
    for i, (io, n) in enumerate((("IO10", "CS"), ("IO11", "MOSI"), ("IO12", "CLK"), ("IO13", "MISO"))):
        y, x = 115 + i * 22, 42 + i * 40
        draht([(esp_l, y), (x, y), (x, 540)], spi_ader[i] if echt else spi, 2.5)
        s.text(esp_l + 8, y + 4, io, 12, weight="bold", color="#212121" if echt else spi)
        s.text(x, 556, n, 10, "middle", "bold", "#212121" if echt else spi)
    s.text(480, 106, "4 Drähte direkt vom ESP zum SD-Leser" + (", je 7 cm" if echt else ""), 12, "middle", "bold", "#212121" if echt else spi)
    # GPS-Daten: von der Platine einzeln zum ESP
    for (pt, net, io), y, xr, ye in ((PADS[2], 577, 1365, 190), (PADS[3], 612, 1340, 220)):
        draht([(col(pt[0]), y), (xr, y), (xr, ye), (esp_r, ye)], nc[net], 2.5)
        s.add(f'<rect x="{col(pt[0]) - 7}" y="{y - 7}" width="14" height="14" fill="{nc[net]}"/>')
        s.text(col(pt[0]) - 12, y + 4, f"{pt[0]}/R3", 11, "end", "bold", tx(net))
        s.text(esp_r - 8, ye + 4, io, 12, "end", "bold", tx(net))
        s.text(760, y - 6, f"GPS {net} an ESP {io}, {'8 cm' if echt else 'einzelner Draht'}", 11, color=tx(net), weight="bold")
    # ALERT
    al = "#212121" if echt else "#ad1457"
    draht([(col(2) + 30, 930), (col(2) + 30, 965), (1390, 965), (1390, 130), (esp_r, 130)], "#ffffff" if echt else al, 2.5)
    s.text(col(2) + 40, 925, "ALER", 12, weight="bold", color=al)
    s.text(esp_r - 8, 134, "IO1", 12, "end", "bold", al)
    s.text(760, 958, "INA226 ALER direkt an ESP IO1" + (", 11 cm" if echt else ""), 12, "middle", "bold", al)
    # C5
    s.box(col(17) - 12, 330, 84, 58, "C5", "#ffffff", ["470 µF / 10 V"])
    for c, n, t in ((17, "5V", "+"), (18, "GND", "−")):
        draht([(col(c), 484), (col(c), 388)], nc[n], 3)
        s.add(f'<rect x="{col(c) - 7}" y="477" width="14" height="14" fill="{nc[n]}"/>')
        s.text(col(c) + 8, 404, t, 15, weight="bold", color=tx(n))
        s.text(col(c), 508, f"{c}/R5", 11, "middle", "bold", tx(n))
    if echt:
        for name, r, c0, nets in XH:
            j = name.split()[0]
            schild(col(c0) + (len(nets) - 1) * g / 2, 385 if r == 5 else 775, LAENGE[j])
        for x, t in ((225, "je 8 cm"),):
            schild(x, 594, t)
        schild(col(17) + 30, 430, "3 cm")
        x5 = col(16)    # Markierung der 5-V-Ader
        for y in (330, 440):
            s.add(f'<rect x="{x5 - 6}" y="{y}" width="12" height="16" fill="#ffffff" stroke="#c62828" stroke-width="2"/>')
        s.text(x5 - 12, 343, "5 V markieren!", 11, "end", "bold", "#c62828")
        s.text(40, 1010, "Zuschnitt", 18, weight="bold")
        for i, (t, farbe, cm) in enumerate(ZUSCHNITT):
            y = 1045 + i * 34
            s.add(f'<rect x="40" y="{y - 14}" width="60" height="20" rx="4" fill="{farbe}" stroke="#424242" stroke-width="1.5"/>')
            s.text(115, y + 1, t, 14, weight="bold")
            s.text(220, y + 1, " + ".join(str(c) for c in cm) + " cm", 14)
            s.text(600, y + 1, f"= {sum(cm)} cm", 14, weight="bold")
        for i, t in enumerate((
                "J7 hat zwei rote Adern: 5 V an beiden Enden weiss markieren.",
                "J6: Originalkabel des GPS behalten, Farben können abweichen.",
                "J3 kommt später: Display am Cockpit, Länge noch offen.",
                "Immer nach dem Aufdruck am Modul anschliessen.",
                "Längen sind geschätzt: erstes Kabel im Gehäuse prüfen.",
                "Litze 0,14–0,25 mm².")):
            s.text(760, 1046 + i * 34, "• " + t, 14)
        s.save("kabelplan.svg")
        return
    x = 40
    for n, t in (("3V3", "3,3 V"), ("GND", "Masse"), ("SDA", "SDA"), ("SCL", "SCL"), ("TEMP", "Temperatur"), ("T", "GPS T"), ("R", "GPS R"),
                 ("5V", "5 V zum ESP"), ("5V_BUCK", "5,1 V vom LM2596")):
        s.add(f'<circle cx="{x}" cy="1005" r="7" fill="{nc[n]}"/>')
        s.text(x + 13, 1009, t, 12)
        x += 135
    for i, t in enumerate((
            "Immer nach dem Aufdruck am Modul anschliessen: Die Reihenfolge der Pins am Modul kann anders sein als hier gezeichnet.",
            "J1, J2 und J3 sind gleich belegt und dürfen vertauscht werden. D6 sitzt auf der Platine zwischen J4 und J7.",
            "Sp. = Spalte auf der Platine. Quadrate = Drähte, die direkt in die Platine gelötet sind (Spalte/Reihe).")):
        s.text(40, 1045 + i * 22, t, 12)
    # 12-V-Seite
    s.text(40, 1135, "12-V-Seite (nicht über die Verteilerplatine, erst nach dem USB-Test anschliessen)", 14, weight="bold", color=C["plus"])
    kette = [(40, 130, "12 V Plus", []), (230, 110, "S1", ["Schalter"]), (400, 170, "D1 1N4007", ["Ring zum INA226"]),
             (720, 180, "INA226", ["IN+  →  IN−"]), (980, 180, "LM2596", ["IN+"])]
    for (xa, wa, _, _), (xb, _, _, _) in zip(kette, kette[1:]):
        s.wire([(xa + wa, 1185), (xb, 1185)], C["plus"], 3)
    for x, w, t, sub in kette:
        s.box(x, 1155, w, 60, t, "#ffebee", sub)
    s.dot(640, 1185, C["plus"])
    s.wire([(640, 1185), (640, 1222)], C["plus"], 3)
    s.box(585, 1222, 110, 40, "C6", "#ffffff", ["0,22 µF"])
    s.wire([(640, 1262), (640, 1290)], C["gnd"], 3)
    s.wire([(105, 1290), (1070, 1290), (1070, 1215)], C["gnd"], 3)
    s.dot(640, 1290, C["gnd"])
    s.text(1080, 1235, "IN−", 12, weight="bold")
    s.text(100, 1294, "12 V Minus", 12, "end", "bold")
    s.text(360, 1282, "Masse-Stern", 12, "middle", "bold")
    s.text(810, 1240, "VBUS mit IN− verbinden, falls getrennt", 11, "middle", color="#455a64")
    s.save("anschluesse.svg")


def masseweg():
    """Versorgung von 12 V bis zum ESP: wo C6 und C5 sitzen und wie sie an Masse kommen."""
    s = Svg(1500, 700, "Versorgung und Masse: C6 am Eingang, C5 auf der Verteilerplatine")
    p, v5, gnd, oben, unten = C["plus"], "#8d6e63", C["gnd"], 200, 470

    def platine(x, w, titel):
        s.add(f'<rect x="{x}" y="90" width="{w}" height="440" rx="8" fill="#fff8e1" stroke="#a1887f" stroke-width="2"/>')
        s.text(x + w / 2, 112, titel, 13, "middle", "bold", "#6d4c41")

    def elko(x, name, wert, farbe, plus=False):
        s.wire([(x, oben), (x, 310)], farbe, 4)
        s.wire([(x, 325), (x, unten)], gnd, 4)
        for y, c in ((310, farbe), (325, gnd)):
            s.add(f'<line x1="{x - 24}" y1="{y}" x2="{x + 24}" y2="{y}" stroke="{c}" stroke-width="5"/>')
        s.dot(x, oben, farbe)
        s.dot(x, unten, gnd)
        s.text(x + 32, 314, name, 15, weight="bold")
        s.text(x + 32, 332, wert, 12)
        if plus:
            s.text(x - 14, 302, "+", 17, "middle", "bold", farbe)
            s.text(x - 14, 346, "−", 17, "middle", "bold")

    def diode(x, name):
        s.add(f'<polygon points="{x - 14},{oben - 14} {x - 14},{oben + 14} {x + 10},{oben}" fill="#455a64"/>')
        s.add(f'<line x1="{x + 12}" y1="{oben - 15}" x2="{x + 12}" y2="{oben + 15}" stroke="#212121" stroke-width="4"/>')
        s.text(x, oben - 38, name, 12, "middle", "bold")
        s.text(x, oben - 23, "Strich = Ring", 10, "middle", color="#455a64")

    platine(240, 270, "Eingangsplatine 20 × 30 mm")
    platine(945, 335, "Verteilerplatine 20 × 50 mm")
    # Plus
    s.wire([(110, oben), (560, oben)], p, 4)
    s.wire([(660, oben), (740, oben)], p, 4)
    s.wire([(880, oben), (1060, oben)], v5, 4)
    s.wire([(1060, oben), (1330, oben)], C["v5"], 4)
    # Masse
    s.wire([(110, unten), (760, unten), (760, 340)], gnd, 4)
    s.wire([(860, 340), (860, unten), (1330, unten)], gnd, 4)
    # Bauteile
    s.box(20, 165, 90, 70, "12 V +", "#ffebee", ["5 A Sicherung"])
    s.box(20, 435, 90, 70, "12 V −", "#eceff1", ["Masse"])
    s.box(140, 170, 80, 60, "S1", "#ffebee", ["Schalter"])
    diode(300, "D1 1N4007")
    elko(380, "C6", "0,22 µF", p)
    s.text(380, 180, "nach D1", 11, "middle", color=p)
    s.text(380, unten + 30, "Masse-Stern", 13, "middle", "bold")
    s.text(380, unten + 46, "12 V −, C6 und LM2596 IN−", 11, "middle")
    s.box(560, 165, 100, 70, "INA226", "#eceff1", ["IN+ → IN−"])
    s.box(740, 165, 140, 175, "LM2596", "#eceff1")
    for x, y, t, a in ((750, 204, "IN+", "start"), (870, 204, "OUT+", "end"), (750, 328, "IN−", "start"), (870, 328, "OUT−", "end")):
        s.text(x, y, t, 12, a, "bold")
    for y, t in ((oben, "J4 Sp. 17"), (unten, "J4 Sp. 16")):
        s.dot(960, y, v5 if y == oben else gnd)
        s.text(955, y + 22, t, 11, weight="bold")
    diode(1060, "D6 1N5817")
    elko(1150, "C5", "470 µF / 10 V", C["v5"], True)
    s.text(1142, oben + 42, "17/R5", 12, "end", "bold", C["v5"])
    s.text(1142, 395, "18/R5", 12, "end", "bold")
    s.add(f'<rect x="1143" y="384" width="14" height="14" fill="{gnd}"/>')
    s.add(f'<rect x="1143" y="{oben + 31}" width="14" height="14" fill="{C["v5"]}"/>')
    s.text(1162, 430, "Draht 18", 12, weight="bold")
    s.text(1162, 490, "17/R2", 12, weight="bold")
    s.text(1110, unten + 42, "GND-Schiene = Reihe R2", 13, "middle", "bold")
    for y, t in ((oben, "J7 Sp. 16"), (unten, "J7 Sp. 15")):
        s.dot(1265, y, C["v5"] if y == oben else gnd)
        s.text(1272, y + 22, t, 11, "end", "bold")
    s.box(1330, 165, 140, 340, "ESP32-S3", "#eceff1")
    s.text(1340, 204, "5V", 12, weight="bold")
    s.text(1340, 474, "GND", 12, weight="bold")
    for i, t in enumerate((
            "C5: Der Streifen am Gehäuse ist Minus und kommt in 18/R5. Draht 18 verbindet 18/R5 auf der Unterseite mit der GND-Schiene (17/R2).",
            "C6: Ein Bein an den Ring von D1, das andere an den Masse-Stern. Folienkondensator, keine Polung.",
            "C5 verträgt nur 10 V: nie an die 12-V-Seite. Der LM2596 verbindet IN− und OUT− intern, darum haben beide Platinen dieselbe Masse.",
            "12-V-Weg 0,75 mm². Masse vom Masse-Stern zum LM2596 mindestens 0,5 mm².")):
        s.text(20, 585 + i * 26, "• " + t, 13)
    s.save("masseweg.svg")


def c5_lochraster():
    """Ausschnitt der Verteilerplatine (Spalte 13 bis 18) mit C5, von oben und von der Lötseite."""
    lochraster_pruefen()
    s = Svg(1340, 960, "C5 (470 µF / 10 V) auf der Verteilerplatine, Spalte 13 bis 18")
    g, oy = 84, 330
    rot, gnd = C["v5"], C["gnd"]

    def platte(x0, titel, xc):
        s.text(x0 - 40, 75, titel, 16, weight="bold")
        s.add(f'<rect x="{x0 - 42}" y="{oy - 42}" width="{5 * g + 84}" height="{5 * g + 84}" rx="6" fill="#fff8e1" stroke="#a1887f" stroke-width="2"/>')
        for c in range(13, 19):
            s.text(xc(c), oy + 5 * g + 64, str(c), 14, "middle", "bold", "#455a64")
            for r in range(1, 7):
                s.add(f'<circle cx="{xc(c)}" cy="{oy + (6 - r) * g}" r="6" fill="#ffffff" stroke="#a1887f"/>')
        for r in range(1, 7):
            s.text(x0 - 52, oy + (6 - r) * g + 5, f"R{r}", 14, "end", "bold", "#455a64")

    def pins(xc):
        for _, r, c0, nets in XH:
            for i, n in enumerate(nets):
                if c0 + i >= 13:
                    s.add(f'<circle cx="{xc(c0 + i)}" cy="{oy + (6 - r) * g}" r="11" fill="{NETCOL[n]}"/>')

    def loch(x, y, farbe, zeichen):
        s.add(f'<rect x="{x - 15}" y="{y - 15}" width="30" height="30" fill="{farbe}" stroke="#ffb300" stroke-width="4"/>')
        s.text(x, y + 7, zeichen, 20, "middle", "bold", "#ffffff")

    # Von oben
    xo = lambda c: 110 + (c - 13) * g
    platte(110, "Von OBEN (Bauteilseite)", xo)
    y5 = oy + g
    s.add(f'<rect x="{xo(13) - 32}" y="{y5 - 32}" width="{3 * g + 64}" height="{g + 54}" rx="4" fill="#eceff1" stroke="#455a64" stroke-width="2"/>')
    s.text(xo(14) + g / 2, y5 + 92, "J7 ESP32 (Spalte 11 bis 16)", 14, "middle", "bold")
    s.add(f'<rect x="{xo(13) - 32}" y="{oy + 5 * g - 62}" width="{g + 64}" height="92" rx="4" fill="#eceff1" stroke="#455a64" stroke-width="2"/>')
    s.text(xo(13) + g / 2, oy + 5 * g - 42, "J3 OLED", 14, "middle", "bold")
    s.add(f'<rect x="{xo(16) - 32}" y="{oy + 5 * g - 62}" width="{g + 64}" height="92" rx="4" fill="#eceff1" stroke="#455a64" stroke-width="2"/>')
    s.text(xo(16) + g / 2, oy + 5 * g - 42, "J4 LM2596", 14, "middle", "bold")
    pins(xo)
    for c, t in ((13, "SDA"), (14, "3V3"), (15, "GND"), (16, "5V")):
        s.text(xo(c), y5 + 32, t, 13, "middle", "bold")
    y3 = oy + 3 * g
    s.wire([(xo(14), y3), (xo(18), y3)], "#455a64", 3)
    s.add(f'<rect x="{xo(16) - 75}" y="{y3 - 19}" width="150" height="38" rx="5" fill="#ffffff" stroke="#455a64" stroke-width="2"/>')
    s.add(f'<rect x="{xo(16) - 65}" y="{y3 - 19}" width="10" height="38" fill="#455a64"/>')
    s.text(xo(16) + 6, y3 + 5, "D6 1N5817", 14, "middle", "bold")
    xm = xo(17) + g / 2         # C5 hinter der Platine
    s.wire([(xo(17), 220), (xo(17), y5)], rot, 5)
    s.wire([(xo(18), 220), (xo(18), y5)], gnd, 5)
    s.add(f'<rect x="{xm - 70}" y="110" width="140" height="112" rx="10" fill="#37474f"/>')
    s.add(f'<rect x="{xm + 36}" y="110" width="26" height="112" fill="#cfd8dc"/>')
    s.text(xm + 49, 172, "−", 22, "middle", "bold")
    s.text(xm - 16, 155, "C5", 18, "middle", "bold", "#ffffff")
    s.text(xm - 16, 177, "470 µF", 13, "middle", color="#ffffff")
    s.text(xm - 16, 195, "10 V", 13, "middle", color="#ffffff")
    s.text(xm - 84, 150, "langes Bein = Plus", 13, "end", "bold", rot)
    s.text(xm - 84, 172, "heller Streifen = Minus", 13, "end", "bold")
    s.text(xm - 84, 194, "liegt hinter der Platine", 13, "end")
    loch(xo(17), y5, rot, "+")
    loch(xo(18), y5, gnd, "−")

    # Lötseite, gespiegelt
    xu = lambda c: 800 + (18 - c) * g
    platte(800, "Von UNTEN (Lötseite, gespiegelt)", xu)
    for net, blank, pts in LINKS:
        (c1, r1), (c2, r2) = pts
        if max(c1, c2) < 13:
            continue
        if min(c1, c2) < 13:
            if not blank:
                continue                    # SDA, SCL und TEMP sind für C5 unwichtig
            c1 = max(c1, 12.5)
        a, b = (xu(c1), oy + (6 - r1) * g), (xu(c2), oy + (6 - r2) * g)
        c5 = 18 in (c1, c2) and net == "GND" or net == "5V" and blank
        if blank:
            s.wire([a, b], NETCOL[net], 9)
        elif c1 == c2:
            d = 20 if net == "GND" else -20
            s.wire([a, (a[0] + d, a[1] + (20 if b[1] > a[1] else -20)), (b[0] + d, b[1] - (20 if b[1] > a[1] else -20)), b], NETCOL[net], 3, dash="8 5")
        else:
            s.wire([a, b], NETCOL[net], 5 if c5 else 3, dash="8 5")
    pins(xu)
    s.add(f'<rect x="{xu(14) - 10}" y="{y3 - 10}" width="20" height="20" fill="{rot}"/>')
    s.add(f'<rect x="{xu(18) - 10}" y="{y3 - 10}" width="20" height="20" fill="{NETCOL["5V_BUCK"]}"/>')
    loch(xu(17), y5, rot, "+")
    loch(xu(18), y5, gnd, "−")
    mx, my = xu(17.5), oy + 2.5 * g
    s.add(f'<circle cx="{mx}" cy="{my}" r="15" fill="#ffffff" stroke="{gnd}" stroke-width="3"/>')
    s.text(mx, my + 5, "18", 14, "middle", "bold")
    s.text(xu(17) + 6, oy + 2 * g + 24, "3,3-V-Schiene R4", 14, weight="bold", color=C["v33"])
    s.text(xu(15) + 26, oy + 4 * g - 12, "GND-Schiene R2", 14, weight="bold")
    s.text(xu(18) - 14, 230, "Plus: blanker Draht 17/R5 – 16/R5 (5 V)", 14, weight="bold", color=rot)
    s.text(xu(18) - 14, 254, "Minus: Draht 18 isoliert, 18/R5 – 17/R2 (GND)", 14, weight="bold")
    s.add(f'<ellipse cx="{xu(17)}" cy="{oy + 1.5 * g}" rx="26" ry="20" fill="none" stroke="#ffb300" stroke-width="4"/>')
    s.text(68, 880, "Gelbes Oval: 17/R5 (5 V) und die 3,3-V-Schiene in 17/R4 liegen direkt übereinander. Hier darf keine Lötbrücke entstehen.", 15, weight="bold", color="#c62828")
    s.text(68, 908, "Messen ohne Strom: 17/R5 gegen R4 kein Durchgang, 18/R5 gegen R2 Durchgang, 17/R5 gegen 16/R5 Durchgang.", 14)
    s.save("c5_lochraster.svg")


if __name__ == "__main__":
    fahrzeug()
    blackbox()
    lochraster()
    lochraster_loeten()
    anschluesse()
    anschluesse(echt=True)
    masseweg()
    c5_lochraster()
