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

Stand 30.12.2026. Diese Liste beschreibt, was heute am Motorrad verbaut ist. Quellen sind der Ordner zum Motorrad (Original-Schaltschema A 350, Anleitung und Schema des Umrüstsatzes mit Handnotizen, Rechnung von 2014) und eigene Fotos. Einträge aus dem Ordner sind noch nicht nachgemessen.

![Heck mit Verteiler und Regler](img/fortschritt/bestand_heck.jpg)

| Bauteil | Was verbaut ist | Laut Unterlagen | Noch messen |
|---|---|---|---|
| Umrüstsatz | Electrex World STK-164 („wide case“), 2014 gekauft | Lichtmaschine 120 W und selbstversorgende CDI-Zündung | – |
| Regler/Gleichrichter | RR163 | Rot an Batterie +, Grün an Batterie −, 2 × Gelb vom Stator. Blaue Schlaufe durchtrennt = 12 V (Notiz „Cut“). Braun (Ladekontrolle) laut Notiz an Rot zum Zündschloss | Schlaufe ansehen; Ladespannung bei 3000/min (Soll 14,0–14,5 V) |
| Stator | ST161-Bauart, 12 Spulen | 2 × Gelb = Ladewicklung (niedrige Spannung). Rot/Grün = **Hochspannung** für die CDI. Statorplatte an Masse | Wechselspannung an Gelb für die Drehzahl |
| Zündbox | CD1630 (Digital-CDI) | läuft ohne Batterie. Schwarz/Weiss = Stopp: offen läuft, an Masse steht der Motor. Abgestellt wird mit einem Stoppknopf | Knopf gedrückt: Schwarz/Weiss hat Durchgang zur Masse |
| Impulsgeber | HRS-160 mit Rotor HRO-160 (2 Magnete) | Braun, Blau, Schwarz zur Zündbox | – |
| Zündspule | HT55 | Orange = Primärseite (**Hochspannung**), Grün = Masse | – |
| Kerze | NGK BP6ET (Notiz) | Kerzenstecker mit 5 kΩ, also entstört | – |
| Verteiler | Klemmenleiste „FJ6/JHD 接线盒“ | alle Verbraucher laufen darüber; Grün/Weiss kommt vom Zündschloss | Klemmenbelegung, Sitz der Sicherungen |
| Zündschloss | im Scheinwerfer | siehe nächste Tabelle | Klemme 15/54 in allen Stellungen |

### Klemmen am Zündschloss (Original-Schaltschema A 350, 6 V)

| Klemme | Farbe | Funktion |
|---|---|---|
| 30/51 | Rot | Dauerplus von Batterie/Regler, eigene Sicherung 15 A |
| 15/54 | Grün/Weiss | geschaltet. Über eine zweite Sicherung 15 A gehen Hupe (Blau) und Bremslicht (Schwarz/Weiss) ab |
| 58 | Schwarz | Standlicht und Rücklicht |
| 56 | – | zum Abblendschalter, von dort 56a und 56b zum Scheinwerfer |
| HO | Blau | Hupe zum Hupenknopf |
| 31, 2 | Gelb | Masse |

- **Abgriff der Blackbox:** Klemme 15/54, am besten hinter deren 15-A-Sicherung, dort wo Schwarz/Weiss zum Bremslicht abgeht. Mit eigener Inline-Sicherung 5 A.
- **Notiz im Ordner:** „Grün/Weiss darf nur von Zündschlüssel auf Batterie +“. Im Original ging Grün/Weiss auch an Regler und Zündspule, beide sind ersetzt. Vor dem Abgriff messen, ob Grün/Weiss mit abgezogenem Schlüssel wirklich stromlos ist.
- **Motor ohne Schlüssel:** Die CDI versorgt sich selbst, abgestellt wird mit dem Stoppknopf. Der Motor läuft ohne Schlüssel weiter und lässt sich auch ohne Schlüssel starten (bestätigt). Die Blackbox ist dann aus und zeichnet die Fahrt nicht auf. Reihenfolge beim Abstellen: zuerst Stoppknopf, dann Schlüssel abziehen.
- **Batterie nie bei laufendem Motor abklemmen** (Warnung im Original-Schema).

![Verteiler FJ6/JHD](img/fortschritt/bestand_verteiler.jpg)

![Regler RR163](img/fortschritt/bestand_regler_rr163.jpg)

### Messliste (offen, Stand 30.12.2026)

Nr. 1–5 gehen mit ausgebauter Batterie und stehendem Motor, Nr. 6–7 nur mit eingebauter Batterie und laufendem Motor.

| Nr. | Einstellung | Messspitzen an | Soll | Wert |
|---|---|---|---|---|
| 1 | Durchgang | rotes Batteriekabel und Grün/Weiss am Zündschloss | Schlüssel ab: nichts, steckt: Durchgang | |
| 2 | Ohm | schwarzes Batteriekabel und Motormetall | unter 0,5 Ω | |
| 3 | Ohm | Gelb und Gelb, Stecker zum Regler getrennt | wenige Ohm oder weniger | |
| 4 | Ohm | jede gelbe Ader und Motormetall, Stecker getrennt | vermutlich offen | |
| 5 | mV DC | Gelb und Gelb, Stecker getrennt, Motor von Hand drehen | Plus-Minus-Wechsel pro Kurbelwellenumdrehung = `rpm_ppr` | |
| 6 | V DC | Batterie + und − bei 3000/min | 14,0–14,5 V | |
| 7 | V AC, Bereich 200 V | Gelb und Gelb, Stecker verbunden, Leerlauf und 3000/min | bestimmt R1 | |

- Für Nr. 5 Schwarz/Weiss mit Masse verbinden, Kerze herausschrauben und im Stecker an Motormetall legen, hohen Gang einlegen und am Hinterrad drehen.
- Drehzahl ohne Drehzahlmesser: Frequenz an Gelb in Hz × 60 / Wert aus Nr. 5.
- **Nicht messen:** Orange, Rot/Grün an der Zündbox und Schwarz/Weiss bei laufendem Motor (Hochspannung).
- Motor nie ohne Batterie laufen lassen.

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
| LM2596 OUT+ (5,1 V) | D6 1N5817 (Ring zum ESP) → ESP 5V (C5 optional) | 0,5 mm² rot |
| ESP 3V3 | GPS V, SD VCC, INA226 VCC | 0,25 mm² |
| S1 (Ausgang) | D5 TSF20H150C Anode → Kathode an SW3518S IN+ (Ausbau) | 0,75 mm² violett |
| alle GND | Masse-Stern an der Verschraubung | 0,5 mm² schwarz |
| Signale (GPIO) | siehe Skizze | 0,14–0,25 mm² Litze |

Zusätzlich im Ausbau Stufe 1:

| Von | Nach | Leitung |
|---|---|---|
| ESP 3V3, GND, GPIO8, GPIO9 | GY-521 VCC, GND, SDA, SCL | 0,14–0,25 mm² |
| ESP 3V3, GND, GPIO8, GPIO9 | Display VCC, GND, SDA, SCL (2. Verschraubung) | 4-adriges Kabel, höchstens ca. 1 m |
| ESP 3V3, GND, GPIO7 | Klemmenplatine DS18B20 V, G, D | 0,14–0,25 mm² |
| Klemmenplatine DS18B20 | Fühler (2. Verschraubung) | 3-adriges Fühlerkabel |
| PC817 Pin 4 | ESP GPIO4, R2 10 kΩ nach 3V3 | 0,14–0,25 mm² |
| PC817 Pin 3 | GND | 0,14–0,25 mm² |
| Gelbe Statoradern (geplant) | R1 → PC817 Pin 1, Rückleitung an Pin 2 (2. Verschraubung) | 2-adrig verdrillt |

### Verteilerplatine 20 × 50 mm mit JST-XH

![Verteilerplatine](img/lochraster.svg)

Zum Löten, Blick auf die Unterseite (gespiegelt):

![Lötseite](img/lochraster_loeten.svg)

Kabel von der Platine zu den Modulen:

![Anschlüsse](img/anschluesse.svg)

Aderfarben, geschätzte Längen und Zuschnitt:

![Kabelplan](img/kabelplan.svg)

Versorgung und Masse, mit dem Platz von C6 und C5:

![Versorgung und Masse](img/masseweg.svg)

C5 auf der Verteilerplatine, Ausschnitt. Im gebauten Gerät liegt C5 stattdessen direkt in der Leitung von J7 zum ESP32, parallel zu 5V und GND. Elektrisch ist das gleichwertig, Draht 18 und die Brücke 16/R5–17/R5 braucht es dann nicht:

![C5 auf der Lochrasterplatine](img/c5_lochraster.svg)

Braucht 6 Reihen und mindestens 18 Spalten. Vor dem Ablängen oder Löten nachzählen.

| Stecker | Pole | Pin 1 bis n (Spalten von links) | Geht zu |
|---|---|---|---|
| J1 | 4 | 3V3, GND, SDA, SCL | INA226 |
| J2 | 4 | 3V3, GND, SDA, SCL | GY-521 |
| J3 | 4 | 3V3, GND, SDA, SCL | Display |
| J4 | 2 | GND, 5V_BUCK | LM2596 OUT−, OUT+ |
| J5 | 3 | GND, 3V3, TEMP | Klemmenplatine DS18B20 |
| J6 | 5 | GND, 3V3, T, R, leer | GPS: G, V, T (blau), R (grün). P und E bleiben offen |
| J7 | 6 | TEMP, SCL, SDA, 3V3, GND, 5V | ESP32: GPIO7, GPIO9, GPIO8, 3V3, GND, 5V |

- **Verwechslungssicher:** Jede Polzahl kommt nur einmal vor. Ausnahme sind die drei 4-poligen I2C-Stecker, die gleich belegt und beliebig tauschbar sind.
- **Schienen:** GND in Reihe 2 und 3V3 in Reihe 4, beide über die ganze Länge.
- **Auf der Platine:** D6 (1N5817, Ring Richtung Spalte 14).
- **C5 (470 µF / 10 V, optional):** Plus in Spalte 17, Minus (Streifen) in Spalte 18, beide Reihe 5. Der Elko passt nicht zwischen die Stecker. Er liegt hinter der Platine zwischen den beiden Klemmen, mit isolierten Drähten angeschlossen und mit Kabelbinder oder Silikon fixiert.
- **Einzelne Adern in Reihe 3:** Spalte 3 GND und Spalte 4 3V3 zum SD-Leser, Spalte 7 (GPS T) an ESP GPIO5, Spalte 8 (GPS R) an ESP GPIO6.
- **DS18B20:** Der Pullup sitzt schon auf der Klemmenplatine (Aufdruck 512 = 5,1 kΩ bei DAT). Kein weiterer Widerstand nötig.
- **GPS-Kabel:** Die Adern nicht löten, sondern XH-Kontakte crimpen. Bei sehr dünner Litze das abisolierte Ende doppelt umlegen.
- **Direkt gelötet, nicht über die Platine:** SPI vom ESP zum SD-Leser (GPIO10–13), INA226 ALER an GPIO1.
- **Nicht auf diese Platine:** 12 V und die Drehzahlschaltung (PC817). An den gelben Statoradern kann deutlich mehr als 12 V liegen, deshalb kommt sie später auf eine eigene kleine Platine. Nur GPIO4 geht dann als einzelne Ader zum ESP.
- **Einbaulage:** Die schmalere Gehäuseseite der Stiftleisten zeigt nach aussen. Reihe 6 bleibt frei, dort drücken die Klemmen auf die Platine.
- **Kabel:** 0,14–0,25 mm². Für 0,5 mm² sind die XH-Kontakte zu klein.

**Zweite Kabelverschraubung:** Eine normale M12-Verschraubung dichtet nur ein Kabel. Für Display, Fühler und Drehzahl braucht es einen Mehrfach-Dichteinsatz oder ein gemeinsames 9-adriges Kabel. Beim gemeinsamen Kabel kann das Drehzahlsignal den I2C-Bus stören.

Litze statt Draht verwenden. Lötstellen mit Schrumpfschlauch sichern und Leitungen mit Kabelbindern an den Taschen fixieren, damit nichts an Lötstellen schwingt.
