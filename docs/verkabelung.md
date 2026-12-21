# Verkabelung

Die Skizzen zeigen die echten Leitungen mit Farbe und Querschnitt. Die Bauteilwerte und die Funktion der Schaltung stehen in [schaltplan.md](schaltplan.md).

Die Skizzen werden mit [`img/verkabelung.py`](img/verkabelung.py) erzeugt: `python3 docs/img/verkabelung.py`

## Fahrzeug

![Verkabelung Fahrzeug](img/verkabelung_fahrzeug.svg)

| Leitung | Von | Nach | Querschnitt | Sicherung |
|---|---|---|---|---|
| Hauptleitung | Batterie + | Relais 30 | 2,5 mm² | 20 A, nah an der Batterie |
| Geschaltet | Relais 87 | Sicherungskasten + Bolzen | 2,5 mm² | – |
| Relais-Steuerung | Zündschloss (Ausgang) | Relais 86 | 0,75 mm² | bestehend |
| Relais-Masse | Relais 85 | Masse | 0,75 mm² | – |
| Masse Sicherungskasten | − Bolzen | Batterie − | 2,5 mm² | – |
| Dauerplus Blackbox | Batterie + | Blackbox | 0,75 mm² | Inline 2 A |
| Zündung Blackbox | Zündschloss (Ausgang) | Blackbox | 0,75 mm² | bestehend |
| USB-Plus | Sicherungskasten F2 | Blackbox (PD-Modul) | 1,0 mm² | F2 5 A |
| Masse Blackbox | Blackbox | Masseschiene Sicherungskasten | 0,75 mm² | – |
| XT60 + | Batterie + | XT60E-F + | 12 AWG | Inline 10 A |
| XT60 − | Batterie − | XT60E-F − | 12 AWG | – |

Die vier Leitungen zur Blackbox laufen als ein 4-adriges Kabel (z. B. 4 × 0,75 mm², Aussendurchmesser 5–6,5 mm) durch die M12-Kabelverschraubung. Der USB-Plus führt bis 2 A bei 12 V (ca. 20 W). Dafür reichen 0,75 mm² im Mehraderkabel.

## Blackbox innen

![Verkabelung Blackbox](img/verkabelung_blackbox.svg)

| Von | Nach | Leitung |
|---|---|---|
| Verschraubung Dauerplus | S1 | 0,75 mm² rot |
| S1 | Lochraster +12V_S1 | 0,75 mm² rot |
| Verschraubung Zündung | Lochraster IGN_ON | 0,25 mm² grün |
| Lochraster VBAT_SW | INA226 IN+ | 0,75 mm² rot |
| INA226 IN− | LM2596 IN+ | 0,75 mm² rot |
| INA226 VBUS | INA226 IN− | Brücke, falls getrennt |
| LM2596 OUT+ | ESP 5V (+ C5 470 µF) | 0,5 mm² rot |
| ESP 3V3 | GPS V, SD VCC, INA226 VCC | 0,25 mm² |
| Verschraubung USB-Plus | PD-Modul IN+ | 0,75 mm² violett |
| alle GND | Masse-Stern an der Verschraubung | 0,5 mm² schwarz |
| Signale (GPIO) | siehe Skizze | 0,14–0,25 mm² Litze |

Litze statt Draht verwenden. Lötstellen mit Schrumpfschlauch sichern und Leitungen mit Kabelbindern an den Taschen fixieren, damit nichts an Lötstellen schwingt.
