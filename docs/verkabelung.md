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
| XT60 + | Batterie + | XT60E-F + | 12 AWG | Inline 10 A |
| XT60 − | Batterie − | XT60E-F − | 12 AWG | – |

Das bestehende Bordnetz (Hauptsicherung, Sicherungskasten mit Zündung, Licht und Hupe, Zündschloss) bleibt unverändert. Zur Blackbox läuft ein 4-adriges Kabel (4 × 0,75 mm²) durch die M12-Kabelverschraubung: Plus, Masse und zwei Reserveadern. Mit abgezogenem Schlüssel ist die Blackbox stromlos.

## Blackbox innen

![Verkabelung Blackbox](img/verkabelung_blackbox.svg)

| Von | Nach | Leitung |
|---|---|---|
| Verschraubung Plus | S1 | 0,75 mm² rot |
| S1 | Lochraster +12V_S1 | 0,75 mm² rot |
| Lochraster +12V_PROT (nach D1) | INA226 IN+ | 0,75 mm² rot |
| INA226 IN− | LM2596 IN+ | 0,75 mm² rot |
| INA226 VBUS | INA226 IN− | Brücke, falls getrennt |
| LM2596 OUT+ (5,1 V) | ESP 5V (C5 optional) | 0,5 mm² rot |
| ESP 3V3 | GPS V, SD VCC, INA226 VCC | 0,25 mm² |
| S1 (Ausgang) | D5 TSF20H150C Anode → Kathode an PD-Modul IN+ (optional) | 0,75 mm² violett |
| alle GND | Masse-Stern an der Verschraubung | 0,5 mm² schwarz |
| Signale (GPIO) | siehe Skizze | 0,14–0,25 mm² Litze |

Litze statt Draht verwenden. Lötstellen mit Schrumpfschlauch sichern und Leitungen mit Kabelbindern an den Taschen fixieren, damit nichts an Lötstellen schwingt.
