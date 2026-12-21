# Hardware

## Fahrzeug: Condor A350

- Einzylinder, Bordnetz auf 12 V umgerüstet, elektronische Zündung nachgerüstet.
- **Lichtmaschine:** Die Leistung ist begrenzt und im Leerlauf gering. Den USB-C-Port deshalb auf etwa 18–20 W begrenzen, bis die Leistung des Umrüstsatzes bekannt ist. Die Summe aller Verbraucher muss unter der Dauerleistung der Lichtmaschine liegen.
- **Batterie:** vermutlich klein. Ruhestrom des Boardcomputers im ausgeschalteten Zustand unter 50 µA halten.
- **Vibration:** Ein Einzylinder rüttelt stark. Gehäuse elastisch lagern, Steckverbindungen sichern, SD-Karte mit Kapton-Band gegen Herausrutschen sichern, Module verlöten statt stecken.
- **Störungen durch die Zündung:** Elektronische Zündungen erzeugen starke Störspitzen.
  - Zündkerzenstecker und Zündkerze mit Entstörwiderstand (5 kΩ bzw. „R“-Kerze) verwenden.
  - Boardcomputer und GPS-Leitung weit weg von Zündspule und Zündkabel verlegen.
  - Versorgung als verdrillte Leitung führen, Ferrit auf die Versorgungsleitung am Gehäuse.
- **Zündungssignal `IGN_ON`:** vom geschalteten Ausgang des Zündschlosses abgreifen, nicht von Zündspule oder Zündmodul.

### Offen

- Welcher Zündungs- und Lichtmaschinen-Umrüstsatz ist verbaut? Davon hängen Ladeleistung, Reglerspannung und das Drehzahlsignal ab.
- Batterietyp und Kapazität (Blei, AGM oder LiFePO4).
- Einbauort des Gehäuses.

## Stückliste

| Ref | Bauteil | Wert / Typ | Status | Hinweis |
|---|---|---|---|---|
| U1 | Mikrocontroller | ESP32-S3 Super Mini | vorhanden | |
| U2 | DC-DC-Wandler | LM2596HVS (Modul V249) | vorhanden | auf 5,1 V einstellen |
| U3 | microSD-Leser | 3,3 V, SPI | vorhanden | High-Endurance-Karte, FAT32 |
| U4 | GPS | Quescan G10A-F30 (u-blox UBX-M10050) | vorhanden | 38400 Baud ab Werk |
| U5 | Strom-/Spannungsmesser | INA226-Modul, Shunt 10 mΩ, Schraubklemme | vorhanden | ersetzt den ADC-Spannungsteiler |
| — | Sicherungskasten | 6-fach, Flachsicherungen 5–20 A, Plus-Bolzen + Masseschiene | vorhanden | hinter Zündungsrelais |
| — | Relais | 12 V, 30 A (Kfz, 4-polig) | zu kaufen | schaltet den Sicherungskasten |
| — | Hauptsicherung | 20 A, Inline | zu kaufen | nah an der Batterie |
| F1 | Inline-Sicherung | 2 A | zu kaufen | Dauerplus Boardcomputer |
| F_XT | Inline-Sicherung | 10 A | zu kaufen | XT60-Ladeport |
| TVS1 | TVS-Diode | 1.5KE24A | zu kaufen | die vorhandene 1.5KE800CA ist ungeeignet |
| D1 | Schottky-Diode | SS54 | zu kaufen | Verpolschutz |
| D2, D3 | Diode | 1N4148 | zu kaufen | |
| Q1 | NPN-Transistor | BC547 | zu kaufen | |
| Q2 | P-MOSFET | IRF9540N | zu kaufen | |
| ZD1 | Zener | 15 V, 0,5 W | zu kaufen | Gate-Schutz Q2 |
| ZD3 | Zener | BZX55C3V3 | zu kaufen | Schutz GPIO2 |
| R1, R5 | Widerstand | 100 kΩ | zu kaufen | |
| R2, R4, R9 | Widerstand | 10 kΩ | zu kaufen | |
| R3, R8 | Widerstand | 47 kΩ | zu kaufen | |
| C2 | Kondensator | 100 nF | zu kaufen | |
| C5 | Elko | 470 µF / 10 V | zu kaufen | am 5V-Pin des ESP |
| — | USB-C-PD-Modul | 12 V → USB-C PD (z. B. SW3518S, IP6538), ca. 20 W | zu kaufen | in der Blackbox, versorgt über F2 |
| — | XT60E-F / XT60H-M | Amass, vorkonfektioniert 12 AWG | vorhanden | Buchse am Motorrad, Stecker am Ladekabel |
| S1 | Wippschalter | KCD11-101 (Snap-in 10 × 15 mm) | vorhanden | Hauptschalter Dauerplus, für < 1 A ausreichend |
| — | Taster | Schließer, wasserdicht | zu kaufen | |
| — | Blackbox, Montageplatte, XT60-Halter | 3D-Druck, siehe [enclosure/](../enclosure/README.md) | offen | PETG oder ASA |
| — | Lochrasterplatine | ca. 40 × 30 mm | zu kaufen | Eingangsschutz und Latch |
| — | Kabel | FLRY 0,75 mm² / 1,5 mm² | zu kaufen | 1,5 mm² für XT60 |
| — | Stecker | Superseal oder Deutsch DT | zu kaufen | |
| — | Display (optional) | 1,3" OLED SH1106, I2C | offen | |

Werkzeug und Testhilfe: CH224K-Trigger (USB-C PD auf 9/12/20 V) als Labornetzteil für Tests am Schreibtisch.

## Hinweise zu den Bauteilen

### ESP32-S3 Super Mini
- BLE 5 und WLAN 2,4 GHz.
- ADC nur auf ADC1 (GPIO1–10) verwenden. ADC2 ist blockiert, solange WLAN aktiv ist.
- Strapping-Pins 0, 3, 45 und 46 frei lassen.
- Am 5V-Pin ist meist keine Schutzdiode. Beim Flashen über USB-C die externe Versorgung trennen.

### LM2596HVS (V249)
- Eingang bis 60 V. Lastspitzen im 12V-Bordnetz hält er damit aus.
- **Vor dem ersten Anschluss** mit dem Poti auf 5,1 V einstellen und mit dem Multimeter prüfen.
- Ohne Kühlkörper dauerhaft etwa 2 A. Der Boardcomputer braucht unter 0,6 A.
- Versorgt nur den Boardcomputer. Das Handy lädt über das separate USB-C-PD-Modul an F2.

### GPS Quescan G10A-F30
- Chip u-blox UBX-M10050, Firmware SPG 5.10, TCXO, eigener Flash.
- GPS, Galileo, BeiDou, QZSS und SBAS. Genauigkeit 1,5 m CEP, Kaltstart etwa 23 s.
- Versorgung 3,3–5 V. Hier mit 3,3 V betrieben, damit der TX-Pegel sicher bei 3,3 V liegt.
- Stecker-Aufdruck `P V T R G E`: PPS, VCC, TX, RX, GND, vermutlich Enable. Belegung siehe [schaltplan.md](schaltplan.md).
- Ab Werk: NMEA mit 38400 Baud. Die Firmware stellt um (siehe [firmware.md](firmware.md)).
- Keramikantenne nach oben, kein Metall darüber.
- Quelle (Händlerangaben, kein offizielles Datenblatt): <https://rcdrone.top/products/quescan-ubx-m10050-m10-gnss-module>

### INA226
- Misst Busspannung (bis 36 V) und Strom über den 10-mΩ-Shunt (bis 8,2 A).
- I2C an GPIO8/9, Adresse 0x40, Pullups auf dem Modul.
- Sitzt in `VBAT_SW` vor dem LM2596 und misst damit Spannung und Verbrauch des Boardcomputers.

### microSD-Leser
- 3,3V-Variante ohne Pegelwandler, direkt an `+3V3`.
- Karte: High-Endurance (vibrations- und schreibfest), FAT32.

### TVS-Diode
- **1.5KE24A**: Sperrspannung 20,5 V, klemmt bei etwa 33 V.
- Die 1.5KE800CA bricht erst bei etwa 800 V durch und schützt im 12V-Bordnetz nichts.
- Die unidirektionale Ausführung leitet bei Verpolung, dann löst F1 aus.

### CH224K
- Der CH224K ist ein PD-**Trigger** (Verbraucher). Er liefert dem Handy kein Schnellladen.
- Verwendung nur als Testnetzteil: 12 V am Schreibtisch, 20 V für Überspannungstests.
- Nicht an den XT60-Ladeport anschließen. 12 V laden die Batterie nicht, 20 V ohne Laderegler beschädigen sie.

### XT60-Ladeport
- 30 A dauerhaft. Ladegeräte liefern meist 1–5 A.
- Nicht wasserdicht: geschützt montieren, Schutzkappe, Kontaktfett.
- Bei einer LiFePO4-Batterie nur ein passendes Ladegerät verwenden.

## Strombedarf (Schätzung)

| Verbraucher | typisch | Spitze |
|---|---|---|
| ESP32-S3 mit WLAN | 100 mA | 350 mA |
| GPS | 30 mA | 40 mA |
| microSD | 20 mA | 100 mA |
| Display (optional) | 20 mA | 30 mA |
| **Summe an 5 V** | **ca. 170 mA** | **ca. 520 mA** |

An 12 V sind das etwa 0,1–0,3 A. Ausgeschaltet zieht der Boardcomputer nur wenige µA.
