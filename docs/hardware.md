# Hardware

## Fahrzeug: Condor A350

- Einzylinder, Bordnetz auf 12 V umgerüstet, elektronische Zündung nachgerüstet.
- **Umrüstsatz:** Electrex World STK-164 (Lichtmaschine 120 W, Regler RR163, CDI CD1630), Details in [verkabelung.md](verkabelung.md#bestand-bordnetz-ist-zustand).
- **Leistungsbilanz (geschätzt, Lampen wie im Original):** Scheinwerfer 35 W, Rück-, Stand- und Tacholicht ca. 15 W, Boardcomputer 4 W, Handyladen ca. 30 W, zusammen etwa 85 W. Mit Bremslicht kurz gut 100 W. Das passt zu 120 W, aber nur bei Drehzahl. Im Leerlauf liefert die Lichtmaschine deutlich weniger, dann hilft die Batterie mit.
- **Batterie:** 8 Ah. Der Boardcomputer hängt deshalb am Zündschloss („Schlüssel steckt“) und zieht mit abgezogenem Schlüssel keinen Strom. Im Winter hängt das Motorrad am Ladegerät.
- **Bordnetz:** Der Sicherungskasten ist der Verteiler des ganzen Motorrads (Zündung, Licht, Hupe). Das Zündschloss sitzt im Scheinwerfer: Schlüssel steckt = Hupe und Bremslicht, links + Standlicht, rechts + Scheinwerfer.
- **Vibration:** Ein Einzylinder rüttelt stark. Gehäuse elastisch lagern, Steckverbindungen sichern, SD-Karte mit Kapton-Band gegen Herausrutschen sichern, Module verlöten statt stecken.
- **Störungen durch die Zündung:** Elektronische Zündungen erzeugen starke Störspitzen.
  - Zündkerzenstecker und Zündkerze mit Entstörwiderstand (5 kΩ bzw. „R“-Kerze) verwenden.
  - Boardcomputer und GPS-Leitung weit weg von Zündspule und Zündkabel verlegen.
  - Versorgung als verdrillte Leitung führen, Ferrit auf die Versorgungsleitung am Gehäuse.
- **Abgriff für die Blackbox:** am Ausgang „Schlüssel steckt“ des Zündschlosses, nicht an Zündspule oder Zündmodul.

### Offen

- Batterietyp (Blei, AGM oder LiFePO4), Kapazität 8 Ah.
- Einbauort des Gehäuses.

## Stückliste

Stand 21.12.2026. „zu kaufen“ ist die Einkaufsliste.

### Elektronik

| Ref | Bauteil | Wert / Typ | Status | Hinweis |
|---|---|---|---|---|
| U1 | Mikrocontroller | ESP32-S3 Super Mini | vorhanden | |
| U2 | DC-DC-Wandler | LM2596HVS (Modul V249) | vorhanden | auf 5,1 V einstellen |
| U3 | microSD-Leser | 3,3 V, SPI | vorhanden (Ersatz) | das erste Modul ist defekt, Ersatz getestet, funktioniert |
| — | microSD-Karte | High Endurance | vorhanden | FAT32 |
| U4 | GPS | Quescan G10A-F30 (u-blox UBX-M10050) | vorhanden | 38400 Baud ab Werk |
| U5 | Strom-/Spannungsmesser | INA226-Modul, Shunt 10 mΩ | vorhanden | |
| D1 | Diode | 1N4007 (1 A, 1000 V) | vorhanden | Verpolschutz, Ring (Kathode) Richtung INA226 |
| C5 | Elko | 470 µF / 10 V | optional | nur wenn der ESP beim WLAN-Senden neu startet |
| C6 | Folienkondensator | 0,22 µF | vorhanden, eingelötet | zwischen +12V_PROT (nach D1) und GND, gegen kurze Spannungsspitzen |
| — | Lochrasterplatine 1 | 20 × 30 mm | vorhanden | D1, C6 und Masse-Stern |
| — | Lochrasterplatine 2 | 20 × 50 mm (aus 20 × 80 mm geschnitten) | vorhanden | Verteiler für Versorgung und Masse |
| S1 | Wippschalter | KCD11-101 (Snap-in 10 × 15 mm) | vorhanden | Hauptschalter Blackbox |
| — | Spritzschutzkappe | für KCD1 | je nach Einbauort | nur bei Spritzwasser |
| U6 | USB-Lademodul | SW3518S, Eingang 6–32 V, USB-C PD/PPS/QC und USB-A, an 12 V ca. 27 W | vorhanden (E1) | nur zum Handyladen, nach S1 und D5, siehe [erweiterungen.md](erweiterungen.md) |
| D5 | Doppel-Schottky | TSF20H150C (2 × 10 A, 150 V) | vorhanden | Verpolschutz PD-Modul, nur wenn das PD-Modul eingebaut wird |
| D6 | Schottky-Diode | 1N5817 (1 A, 20 V) | vorhanden | zwischen LM2596 OUT+ und ESP 5V, Ring zum ESP |
| U7 | IMU | GY-521 (MPU6050) | vorhanden (E2) | I2C 0x68 |
| U8 | Display | 1,3" OLED 128 × 64, I2C, 4 Pins (GND, VDD, SCK, SDA) | vorhanden (E6) | Controller SH1106 und Adresse 0x3C prüfen |
| U9 | Optokoppler | PC817B | vorhanden (E3) | Drehzahl, Signalquelle offen |
| R1, R2 | Widerstände | R1 nach Messung (Richtwert 4,7 kΩ / 1 W), 10 kΩ | vorhanden, Werte prüfen | zu U9 |
| D7 | Diode | 1N914 | vorhanden | antiparallel zum Eingang von U9 |
| J1–J7 | Stiftleisten JST-XH | 3 × 4-polig, je 1 × 2-, 3-, 5- und 6-polig | vorhanden | Verteilerplatine, siehe [verkabelung.md](verkabelung.md#verteilerplatine-20--50-mm-mit-jst-xh) |
| — | Klemmenplatine DS18B20 | 21 × 24 mm, G/V/D | vorhanden (E4) | |
| — | Temperaturfühler | DS18B20 Edelstahl, 1 m | **prüfen** | |

### Bordnetz

| Ref | Bauteil | Wert / Typ | Status | Hinweis |
|---|---|---|---|---|
| — | Sicherungskasten | 6-fach, 120 × 50 mm, Plus-Bolzen + Masseschiene | vorhanden | Verteiler des Motorrads (Bestand), nur Masse der Blackbox |
| F_BB | Inline-Sicherung | vorhandener Inline-Halter (ex 20 A) mit Flachsicherung 5 A | vorhanden | Abgriff am Zündschloss für die Blackbox |
| F_BAT | Sicherung Zuleitung | Flachsicherung 15 A | vorhanden | in der Plusleitung von der Batterie zum Sicherungskasten, nah an der Batterie |
| F_XT | Flachsicherung | 15 A, Steckplatz im Sicherungskasten | vorhanden | XT60-Ladeport |
| — | XT60E-F / XT60H-M | Amass, vorkonfektioniert 12 AWG | vorhanden | |
| — | Schutzkappe XT60 | | vorhanden | |
| — | Ferritkern | zum Aufklipsen | bei Bedarf | nur bei Neustarts oder GPS-Aussetzern während der Fahrt |
| — | Kerzenstecker / Zündkerze | Stecker 5 kΩ, NGK BP6ET | vorhanden | laut Unterlagen, entstört über den Stecker |
| — | Kabel | FLRY 2,5 mm², FLRY 0,75 mm², 4 × 0,75 mm², Litze 0,14–0,25 mm² | vorhanden | |
| — | Ringkabelschuhe, Schrumpfschlauch | | vorhanden | |

### Mechanik

| Bauteil | Status | Hinweis |
|---|---|---|
| Blackbox, Montageplatte, XT60-Halter | offen | 3D-Druck, siehe [enclosure/](../enclosure/README.md) |
| Filament PETG oder ASA | vorhanden | |
| Schrauben, Gewindeeinsätze, Muttern | vorhanden | Liste in [enclosure/README.md](../enclosure/README.md) |
| Kabelverschraubung M12, Druckausgleich M12 | vorhanden | |
| Dichtschnur 2 mm, Schaumstoffmatte 5 mm | vorhanden | |
| Silentblöcke M6 bzw. Schlauchschellen | vorhanden | |

Werkzeug und Testhilfe: CH224K-Trigger (USB-C PD auf 9/12/20 V) als Labornetzteil für Tests am Schreibtisch.

## Hinweise zu den Bauteilen

### ESP32-S3 Super Mini
- BLE 5 und WLAN 2,4 GHz.
- ADC nur auf ADC1 (GPIO1–10) verwenden. ADC2 ist blockiert, solange WLAN aktiv ist.
- Strapping-Pins 0, 3, 45 und 46 frei lassen.
- Am 5V-Pin ist meist keine Schutzdiode. USB-C nur bei abgezogenem Zündschlüssel anstecken. Im Betrieb wird über BLE konfiguriert und per WLAN (OTA) aktualisiert.

### LM2596HVS (V249)
- Eingang bis 60 V. Lastspitzen im 12V-Bordnetz hält er damit aus.
- **Vor dem ersten Anschluss** mit dem Poti auf 5,1 V einstellen und mit dem Multimeter prüfen.
- Ohne Kühlkörper dauerhaft etwa 2 A. Der Boardcomputer braucht unter 0,6 A.
- Versorgt nur den Boardcomputer. Das Handy lädt über das separate USB-C-PD-Modul (nach S1 und D5).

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
- Sitzt zwischen Eingangsschutz und LM2596 und misst damit Spannung und Verbrauch des Boardcomputers.

### microSD-Leser
- 3,3V-Variante ohne Pegelwandler, direkt an `+3V3`.
- Karte: High-Endurance (vibrations- und schreibfest), FAT32.

### Spannungsspitzen
- Keine TVS-Diode vorgesehen: moderner Regler im Umrüstsatz, die Batterie puffert, LM2596HVS bis 60 V.
- Empfindlichstes Teil ist der INA226 (bis 36 V). **Empfohlen: 1.5KE24A nachrüsten.** Die CDI läuft auch ohne Batterie weiter. Löst sich bei laufendem Motor ein Batteriekabel, fehlt der Puffer und die Spannung kann stark ansteigen.
- Die vorhandene 1.5KE180CA taugt weder als Schutz (bricht erst bei etwa 180 V durch) noch als Verpolschutz (bidirektional).

### CH224K
- Der CH224K ist ein PD-**Trigger** (Verbraucher). Er liefert dem Handy kein Schnellladen.
- Verwendung nur als Testnetzteil: 12 V am Schreibtisch, 20 V für Überspannungstests.
- Nicht an den XT60-Ladeport anschließen. 12 V laden die Batterie nicht, 20 V ohne Laderegler beschädigen sie.

### XT60-Ladeport
- Getestet am 27.12.2026, abgesichert mit 15 A im Sicherungskasten.
- Steckverbinder: 30 A dauerhaft. Ladegeräte liefern meist 1–5 A.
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

An 12 V sind das etwa 0,1–0,3 A. Bei Zündung aus ist der Boardcomputer stromlos.
