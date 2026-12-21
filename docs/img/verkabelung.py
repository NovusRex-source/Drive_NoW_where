#!/usr/bin/env python3
"""Erzeugt die Verkabelungsskizzen als SVG.

Aufruf: python3 docs/img/verkabelung.py
Ausgabe: docs/img/verkabelung_fahrzeug.svg, docs/img/verkabelung_blackbox.svg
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

    # Hauptsicherung und Relais
    s.box(300, 85, 160, 50, "Hauptsicherung 20 A", "#ffebee")
    s.pin(300, 110, "")
    s.pin(460, 110, "")
    s.box(490, 60, 150, 150, "Relais 12 V / 30 A", "#e3f2fd", ["Kfz, 4-polig"])
    s.pin(490, 110, "30", "left")
    s.pin(640, 110, "87", "right")
    s.pin(490, 180, "86", "left")
    s.pin(640, 180, "85", "right")

    # Zündschloss
    s.box(300, 225, 130, 70, "Zündschloss", "#e8f5e9", ["(vorhanden)"])
    s.pin(300, 260, "")
    s.pin(430, 260, "")

    # Inline-Sicherungen
    s.box(300, 470, 120, 46, "Inline 2 A", "#ffebee")
    s.pin(300, 493, "")
    s.pin(420, 493, "")
    s.box(300, 620, 120, 46, "Inline 10 A", "#ffebee")
    s.pin(300, 643, "")
    s.pin(420, 643, "")

    # Sicherungskasten
    s.box(720, 50, 340, 230, "Sicherungskasten 6-fach", "#eceff1", ["Plus-Bolzen, 6 Ausgänge, Masseschiene"])
    s.pin(720, 110, "+ Bolzen", "left")
    for i, (name, txt) in enumerate([("F1", "frei"), ("F2", "5 A  USB-C-PD"), ("F3", "frei"),
                                     ("F4", "frei"), ("F5", "frei"), ("F6", "frei")]):
        s.pin(1060, 110 + i * 24, f"{name}  {txt}", "right")
    s.pin(720, 250, "− Bolzen / Masseschiene", "left")

    # Blackbox
    s.box(900, 390, 330, 250, "Blackbox", "#ede7f6",
          ["4-adriges Kabel durch M12-Verschraubung", "innen: siehe Verkabelung Blackbox"])
    s.pin(900, 470, "Dauerplus", "left")
    s.pin(900, 510, "Zündung", "left")
    s.pin(900, 550, "USB-Plus (F2)", "left")
    s.pin(900, 590, "Masse", "left")

    # XT60
    s.box(720, 640, 160, 90, "XT60E-F Ladeport", "#fffde7", ["auf XT60-Halter"])
    s.pin(720, 680, "+", "left", 14)
    s.pin(720, 715, "−", "left", 14)

    # Leitungen
    s.wire([(190, 330), (250, 330), (250, 110), (300, 110)], C["plus"], 4, "rot 2,5 mm²", 0, 18)
    s.wire([(460, 110), (490, 110)], C["plus"], 4)
    s.wire([(640, 110), (720, 110)], C["sw"], 4, "orange 2,5", 0, 18)
    s.dot(250, 260, C["plus"])
    s.wire([(250, 260), (300, 260)], C["plus"], 2, "bestehend", 0, -8)
    s.wire([(430, 260), (460, 260), (460, 180), (490, 180)], C["ign"], 2, "grün 0,75", 1, 0)
    s.wire([(640, 180), (670, 180), (670, 200)], C["gnd"], 2)
    s.ground(670, 200)
    s.dot(460, 260, C["ign"])
    s.wire([(460, 260), (460, 510), (900, 510)], C["ign"], 2, "grün 0,75 mm² – Zündung", 1)
    s.wire([(250, 330), (250, 643), (300, 643)], C["plus"], 3)
    s.dot(250, 493, C["plus"])
    s.wire([(250, 493), (300, 493)], C["plus"], 2)
    s.wire([(420, 493), (860, 493), (860, 470), (900, 470)], C["plus"], 2, "rot 0,75 mm² – Dauerplus", 0)
    s.wire([(1060, 134), (1100, 134), (1100, 330), (880, 330), (880, 550), (900, 550)], C["usb"], 2.5,
           "violett 1,0 mm² – USB-Plus", 2)
    s.wire([(900, 590), (840, 590), (840, 300), (700, 300)], C["gnd"], 2, "schwarz 0,75 mm²", 2, -8)
    s.dot(700, 300, C["gnd"])
    s.wire([(720, 250), (700, 250)], C["gnd"], 4)
    s.wire([(700, 250), (700, 440), (220, 440), (220, 410), (190, 410)], C["gnd"], 4, "schwarz 2,5 mm²", 1)
    s.wire([(420, 643), (600, 643), (600, 680), (720, 680)], C["plus"], 5, "rot 12 AWG", 0)
    s.dot(220, 440, C["gnd"])
    s.wire([(220, 440), (220, 715), (720, 715)], C["gnd"], 5, "schwarz 12 AWG", 1, 16)

    s.text(40, 490, "Alle Sicherungen", 11, color="#455a64")
    s.text(40, 506, "nah an der Batterie", 11, color="#455a64")
    s.text(40, 540, "Wippschalter S1 sitzt", 11, color="#455a64")
    s.text(40, 556, "in der Blackbox", 11, color="#455a64")

    s.legend(960, 660, [(C["plus"], "Dauerplus (abgesichert)"), (C["sw"], "über Relais geschaltet"),
                        (C["ign"], "Zündung"), (C["usb"], "USB-Plus von F2"), (C["gnd"], "Masse")])
    s.save("verkabelung_fahrzeug.svg")


def blackbox():
    s = Svg(1320, 880, "Verkabelung in der Blackbox")

    # Kabelverschraubung
    s.box(40, 60, 130, 320, "Kabel-", "#eceff1", ["verschraubung", "M12 (Rückwand)"])
    s.pin(170, 170, "Dauerplus", "right")
    s.pin(170, 230, "Zündung", "right")
    s.pin(170, 290, "USB-Plus", "right")
    s.pin(170, 350, "Masse", "right")

    # Schalter
    s.box(230, 140, 100, 60, "S1 KCD11", "#fff3e0", ["Rückwand"])
    s.pin(230, 170, "")
    s.pin(330, 170, "")

    # Lochraster
    s.box(400, 60, 240, 330, "Lochraster", "#fff8e1",
          ["TVS 1.5KE24A, D1 SS54", "Q1 BC547, Q2 IRF9540N", "R1–R5, ZD1 (Latch)", "R8/R9, C2, ZD3 (Zündung)"])
    s.pin(400, 170, "+12V_S1", "left")
    s.pin(400, 230, "IGN_ON", "left")
    s.pin(400, 350, "GND", "left")
    s.pin(640, 170, "VBAT_SW", "right")
    s.pin(640, 270, "IGN_SENSE", "right")
    s.pin(640, 310, "PWR_HOLD", "right")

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
    left = [("5V", 440), ("GND", 470), ("3V3", 500), ("GPIO1", 530), ("GPIO2", 560), ("GPIO7", 590),
            ("GPIO8", 620), ("GPIO9", 650)]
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
    s.box(230, 600, 230, 110, "USB-C-PD-Modul", "#f3e5f5", ["12 V → USB-C PD", "Buchse durch die Rückwand"])
    s.pin(230, 640, "IN+", "left")
    s.pin(230, 680, "IN−", "left")

    # Leistung
    s.wire([(170, 170), (230, 170)], C["plus"], 3)
    s.wire([(330, 170), (400, 170)], C["plus"], 3)
    s.wire([(170, 230), (400, 230)], C["ign"], 2)
    s.wire([(170, 290), (200, 290), (200, 640), (230, 640)], C["usb"], 2.5)
    s.wire([(170, 350), (190, 350), (190, 380)], C["gnd"], 2.5)
    s.ground(190, 380, "Masse-Stern")
    s.wire([(400, 350), (370, 350), (370, 370)], C["gnd"], 2)
    s.ground(370, 370)
    s.wire([(230, 680), (215, 680), (215, 720)], C["gnd"], 2)
    s.ground(215, 720)

    s.wire([(640, 170), (670, 170), (670, 130), (710, 130)], C["plus"], 3, "VBAT_SW", 1, 0)
    s.wire([(880, 130), (960, 130)], C["plus"], 3)
    s.wire([(880, 165), (905, 165), (905, 130)], C["plus"], 1.5)
    s.dot(905, 130, C["plus"])
    s.wire([(960, 190), (945, 190), (945, 245)], C["gnd"], 2)
    s.ground(945, 245)
    s.wire([(1130, 190), (1150, 190), (1150, 205)], C["gnd"], 2)
    s.ground(1150, 205)
    s.wire([(1130, 130), (1180, 130), (1180, 330), (890, 330), (890, 440), (920, 440)], C["v5"], 2.5, "+5,1 V", 2, -6)
    # Elko
    s.dot(890, 380, C["v5"])
    s.wire([(890, 380), (860, 380)], C["v5"], 2)
    s.add('<line x1="852" y1="368" x2="852" y2="392" stroke="#455a64" stroke-width="3"/>')
    s.add('<path d="M842,368 Q836,380 842,392" fill="none" stroke="#455a64" stroke-width="3"/>')
    s.wire([(838, 380), (825, 380), (825, 395)], C["gnd"], 2)
    s.ground(825, 395)
    s.text(852, 360, "C5 470 µF", 10, "middle", color="#455a64")

    # ESP-Versorgung
    s.flag(920, 470, "GND", C["gnd"])
    s.flag(920, 500, "3V3", C["v33"])
    s.vflag(730, 230, "3V3", C["v33"])
    s.vflag(762, 230, "GND", C["gnd"])
    s.flag(1200, 405, "3V3", C["v33"])
    s.flag(1200, 478, "GND", C["gnd"])
    s.flag(1200, 650, "3V3", C["v33"])
    s.flag(1200, 675, "GND", C["gnd"])

    # Signale
    s.wire([(794, 230), (794, 620), (920, 620)], C["sig"], 1.8, "SDA", 1, -4)
    s.wire([(826, 230), (826, 650), (920, 650)], C["sig"], 1.8, "SCL", 1, -4)
    s.wire([(858, 230), (858, 290), (870, 290), (870, 530), (920, 530)], C["sig"], 1.8, "ALERT", 3, -4)
    s.wire([(640, 270), (690, 270), (690, 560), (920, 560)], C["ign"], 1.8, "IGN_SENSE", 1, 0, dx=-6, anchor="end")
    s.wire([(640, 310), (670, 310), (670, 590), (920, 590)], C["sig"], 1.8, "PWR_HOLD", 1, 40, dx=-6, anchor="end")
    s.wire([(1140, 430), (1200, 430)], C["sig"], 1.8)
    s.wire([(1140, 455), (1200, 455)], C["sig"], 1.8)
    for y1, y2 in [(530, 530), (560, 560), (590, 590), (620, 620)]:
        s.wire([(1140, y1), (1200, y2)], C["sig"], 1.8)

    s.text(40, 760, "Hinweise:", 12, weight="bold")
    s.text(40, 780, "• Alle Massen sternförmig an einem Punkt zusammenführen (Masse-Stern an der Kabelverschraubung).", 11)
    s.text(40, 798, "• I2C-Pullups sind auf dem INA226-Modul. Display oder weitere Sensoren kommen parallel an SDA/SCL.", 11)
    s.text(40, 816, "• Pinbelegung der INA226-Schraubklemme und GPS-Pin E vor dem Anschliessen am Aufdruck prüfen.", 11)

    s.legend(990, 710, [(C["plus"], "12 V (VBAT)"), (C["v5"], "5,1 V"), (C["v33"], "3,3 V"),
                        (C["usb"], "USB-Plus von F2"), (C["sig"], "Signal"), (C["gnd"], "Masse")])
    s.save("verkabelung_blackbox.svg")


if __name__ == "__main__":
    fahrzeug()
    blackbox()
