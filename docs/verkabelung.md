# Verkabelung

Die Skizzen zeigen die echten Leitungen mit Farbe und Querschnitt. Die Bauteilwerte und die Funktion der Schaltung stehen in [schaltplan.md](schaltplan.md).

Die Skizzen werden mit [`img/verkabelung.py`](img/verkabelung.py) erzeugt: `python3 docs/img/verkabelung.py`

## Fahrzeug

![Verkabelung Fahrzeug](img/verkabelung_fahrzeug.svg)

| Leitung | Von | Nach | Querschnitt | Sicherung |
|---|---|---|---|---|
| Abgriff | Zündschloss „Schlüssel steckt“ (Hupe/Bremslicht) | Inline-Sicherung | 0,75 mm² | – |
| Blackbox Plus (Ader 1) | Inline-Sicherung | Blackbox | 0,75 mm² | Inline 5 A, direkt am Abgriff |
| Blackbox Masse (Ader 2) | Blackbox | Masseschiene Sicherungskasten | 0,75 mm² | – |
| Zuleitung | Batterie + | Sicherungskasten Plus-Bolzen | mind. 2,5 mm² | 15 A, nah an der Batterie |
| XT60 + | Sicherungskasten | XT60E-F + | 12 AWG | 15 A im Sicherungskasten |
| XT60 − | Batterie − | XT60E-F − | 12 AWG | – |

Das bestehende Bordnetz (Sicherungskasten mit Zündung, Licht und Hupe, Zündschloss) bleibt unverändert. Zur Blackbox läuft ein 4-adriges Kabel (4 × 0,75 mm²) durch die M12-Kabelverschraubung: Plus, Masse und zwei Reserveadern. Mit abgezogenem Schlüssel ist die Blackbox stromlos.

## Bestand Bordnetz (Ist-Zustand)

Stand 22.12.2026. Diese Liste beschreibt, was heute am Motorrad verbaut ist. Für die Condor A350 nach dem 12-V-Umbau gibt es keinen fertigen Schaltplan. Die Einträge werden deshalb nach und nach durchgemessen und hier nachgetragen. Das Durchmessen folgt, sobald ein funktionierendes Multimeter da ist.

![Heck mit Verteiler und Regler](img/fortschritt/bestand_heck.jpg)

| Bauteil | Was verbaut ist | Bekannt | Offen |
|---|---|---|---|
| Grundlage | Condor A350, Ducati-350-Einzylinder, von 6 V auf 12 V umgebaut | – | Original-Schaltplan aus der Armee-Dokumentation besorgen |
| Regler/Gleichrichter | Electrex World RR163 („6 Volt / 12 Volt Regulator Rectifier“) | Blaues Kabel ganz = 6 V, blaues Kabel durchtrennt = 12 V, braunes Kabel = optionale Ladekontrolllampe | Prüfen, ob das blaue Kabel durchtrennt ist; Ladespannung bei 3000/min messen (Soll 14,0–14,5 V) |
| Lichtmaschine | Kabel gelb zum Regler | – | Zwei oder drei gelbe Adern? |
| Zündung | elektronische Zündung, nachgerüstet | vermutlich ein Electrex-World-Kit für Ducati-Einzylinder (nicht bestätigt) | Typ und Anleitung der Zündbox, Anschlüsse |
| Verteiler | Klemmenleiste „FJ6/JHD 接线盒“ (Anschlussdose), zwei Reihen Schraubklemmen | No-Name-Teil, keine Unterlagen | Welche Klemme hat welches Kabel? Wo sitzen die Sicherungen? |
| Zündschloss | Stellungen siehe oben (Abgriff „Schlüssel steckt“) | – | Kabelfarben hinter dem Schloss |

![Verteiler FJ6/JHD](img/fortschritt/bestand_verteiler.jpg)

![Regler RR163](img/fortschritt/bestand_regler_rr163.jpg)

**Vorgehen:** Klemme für Klemme die Kabelfarbe, die Gegenstelle und die Spannung bei Zündung aus, Zündung ein und laufendem Motor messen. Die Ergebnisse kommen in eine Tabelle. Daraus entsteht eine Skizze des gesamten Bordnetzes, wie oben für die Blackbox.

## Blackbox innen

![Verkabelung Blackbox](img/verkabelung_blackbox.svg)

| Von | Nach | Leitung |
|---|---|---|
| Verschraubung Plus | S1 | 0,75 mm² rot |
| S1 | Lochraster +12V_S1 | 0,75 mm² rot |
| Lochraster +12V_PROT (nach D1) | INA226 IN+ | 0,75 mm² rot |
| C6 0,22 µF | zwischen +12V_PROT und GND | auf der Lochrasterplatine |
| INA226 IN− | LM2596 IN+ | 0,75 mm² rot |
| INA226 VBUS | INA226 IN− | Brücke, falls getrennt |
| LM2596 OUT+ (5,1 V) | ESP 5V (C5 optional) | 0,5 mm² rot |
| ESP 3V3 | GPS V, SD VCC, INA226 VCC | 0,25 mm² |
| S1 (Ausgang) | D5 TSF20H150C Anode → Kathode an PD-Modul IN+ (optional) | 0,75 mm² violett |
| alle GND | Masse-Stern an der Verschraubung | 0,5 mm² schwarz |
| Signale (GPIO) | siehe Skizze | 0,14–0,25 mm² Litze |

Litze statt Draht verwenden. Lötstellen mit Schrumpfschlauch sichern und Leitungen mit Kabelbindern an den Taschen fixieren, damit nichts an Lötstellen schwingt.
