#!/usr/bin/env python3
"""Erzeugt die Verkabelungsskizzen als SVG.

Aufruf: python3 docs/img/verkabelung.py
Ausgabe: docs/img/verkabelung_fahrzeug.svg, docs/img/verkabelung_blackbox.svg,
         docs/img/lochraster.svg, docs/img/lochraster_loeten.svg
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
    s.text(1165, 1128, "ab Werk SPI: zuerst auf I2C umlöten", 10, "middle", color="#c62828")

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
    for n, y in [("CS", 530), ("MOSI", 560), ("SCK", 590), ("MISO", 620), ("VCC", 650), ("GND", 675)]:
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
]
PARTS = [("D6 1N5817", (18, 3), (14, 3), "5V_BUCK", "5V")]
# Lötpunkte für einzelne Adern von oben: (Punkt, Netz, Beschriftung)
PADS = [((3, 3), "GND", "SD GND"), ((4, 3), "3V3", "SD VCC"), ((7, 3), "T", "IO5"), ((8, 3), "R", "IO6")]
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
                           "3V3-Schiene: R4, Spalte 1 bis 17", "3V3 kurz: R5–R4 in Spalte 2, 6, 14 und R3–R4 in Spalte 4"]):
        s.text(30, y0 + 24 + i * 20, t, 12, color=NETCOL["GND" if i < 2 else "3V3"])
    s.text(20, y0 + 125, "2. Isolierter Draht (gestrichelt), Spalte / Reihe", 14, weight="bold")
    for i, (n, net, ((c1, r1), (c2, r2))) in enumerate(liste):
        s.text(30 + (i // 6) * 340, y0 + 150 + (i % 6) * 22, f"{n}:  {net}   {c1}/R{r1}  →  {c2}/R{r2}", 13, color=NETCOL[net], weight="bold")
    s.text(20, y0 + 305, "3. Von oben einlöten", 14, weight="bold")
    for i, t in enumerate(["D6: Ring in 14/R3, andere Seite in 18/R3",
                           "Adern: 3/R3 = SD GND,  4/R3 = SD VCC,  7/R3 = ESP IO5,  8/R3 = ESP IO6"]):
        s.text(30, y0 + 329 + i * 20, t, 12)
    s.text(20, y0 + 385, "Vor dem Anstecken: kein Durchgang zwischen GND, 3V3, 5V (16/R5) und 5V_BUCK (17/R1).", 13, weight="bold", color="#c62828")
    s.save("lochraster_loeten.svg")


if __name__ == "__main__":
    fahrzeug()
    blackbox()
    lochraster()
    lochraster_loeten()
