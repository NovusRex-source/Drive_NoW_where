# Erweiterungen

Die Grundversion (GPS-Logging, SD, BLE, Upload, Batterieüberwachung) läuft ohne diese Erweiterungen. Jede Erweiterung lässt sich einzeln nachrüsten.

Freie Pins am ESP32-S3 Super Mini: **GPIO2, GPIO4, GPIO7**. Der I2C-Bus (GPIO8/9) ist für weitere Sensoren offen.

| Nr. | Erweiterung | Hardware | Pins | Status |
|---|---|---|---|---|
| E1 | USB-C-Schnellladen | SW3518S-Modul | – | geplant, Modul wird bestellt |
| E2 | Sturzerkennung und Schräglage | IMU (Beschleunigung + Gyro) | I2C, GPIO2 (INT) | Vorschlag |
| E3 | Drehzahl | Optokoppler am Geber der Zündung | GPIO4 | Idee |
| E4 | Temperatur | DS18B20 (Luft, Motor) | GPIO7 (1-Wire) | Idee |
| E5 | Reifendruck | BLE-Reifendrucksensoren (Ventilkappen) | – (BLE) | Idee |
| E6 | Display | 1,3" OLED SH1106 | I2C | Idee |
| E7 | Wartung und Reichweite | nur Software | – | Idee |
| E8 | Mobilfunk (LTE-M) | SIM7080G-Modul + IoT-SIM | UART: GPIO43/44, PWRKEY: GPIO4 | Vorschlag |

## E1: USB-C-Schnellladen (SW3518S)

**Modul:** SW3518S-Abwärtswandler, Eingang 6–30 V (Aufdruck „DC6-30V“), USB-C mit PD 3.0, PPS, QC4/QC3, SCP, AFC. Rote und schwarze Anschlussleitung schon angelötet.

- **Leistung:** An 12 V realistisch 9 V × 3 A ≈ 27 W, also ca. 2,5 A aus dem Bordnetz. Die angegebenen 50 W gibt es nur bei höherer Eingangsspannung.
- **Anschluss:** Rot an D5 (TSF20H150C, eine Anode an S1-Ausgang, Kathode in der Mitte), Schwarz an den Masse-Stern. Das Modul hängt damit hinter S1 und läuft nur, solange der Zündschlüssel steckt.
- **Sicherung:** Die Inline-Sicherung 5 A am Abgriff reicht für Blackbox (0,3 A) und Laden (2,5 A).
- **Zündschloss:** Werden dessen Kontakte beim Laden warm, das Modul über ein kleines Relais schalten (Spule an „Schlüssel steckt“).
- **Gehäuse:** Das Modul ist länger und höher als der bisherige Platzhalter `USB-PD` (32 × 22 × 8 mm), geschätzt 45–50 × 17 mm und 12–15 mm hoch wegen der Ringkernspule. Nach dem Eintreffen messen und Tasche (`modules` in `enclosure/gehaeuse.scad`) sowie den USB-C-Ausschnitt in der Rückwand (`usb_pd_x`, `usb_pd_z`, `usb_pd_cut`) anpassen:
  - Länge × Breite der Platine
  - höchste Stelle über der Platinen-Unterseite
  - Mitte der USB-C-Buchse über der Platinen-Unterseite

## E2: Sturzerkennung und Schräglage (IMU)

**Sensor:** 6-Achsen-IMU als I2C-Modul, z. B. LSM6DSO, LSM6DS3TR-C oder BMI270. Ein MPU6050 geht für den Anfang auch, ist aber abgekündigt und rauscht stärker. Messbereich ±16 g, Abtastung 100 Hz oder mehr.

- **Anschluss:** VCC 3,3 V, GND, SDA/SCL parallel zum INA226 (GPIO8/9), INT1 an GPIO2. I2C-Adresse prüfen, sie darf nicht 0x40 (INA226) sein. LSM6DSx: 0x6A/0x6B, BMI270: 0x68/0x69.
- **Einbau:** fest mit dem Gehäuseboden verschraubt, nicht auf Schaumstoff, damit die Messung nicht nachschwingt. Achsen möglichst parallel zum Motorrad. Die Nulllage wird im Stand per BLE-Befehl kalibriert.
- **Schräglage:** Aus Beschleunigung und Gyro (Komplementär- oder Madgwick-Filter) ergibt sich der Rollwinkel. Er kommt als Spalte `lean` in die CSV, das Maximum pro Fahrt in die Zusammenfassung.
- **Sturzerkennung:** Ein Sturz gilt erst, wenn alles zusammenkommt:
  1. Stoss über ca. 4 g, **und danach**
  2. Rollwinkel über 60° für mehr als 5 s, **und**
  3. GPS-Geschwindigkeit unter 5 km/h.

  Ein Schlagloch allein (kurzer Stoss) oder der Seitenständer (ca. 10–15°) lösen so nicht aus. Umfallen im Stand wird über Punkt 2 und 3 ohne Stoss als „umgefallen“ gemeldet.
- **Meldung:** Status-Bit und eigenes BLE-Ereignis ans Handy, Eintrag in der Fahrt, MQTT-Ereignis beim nächsten WLAN. **Grenze:** Ohne Mobilfunk kann die Blackbox unterwegs selbst niemanden alarmieren. Dafür braucht es eine Handy-App, die das BLE-Ereignis weitergibt, oder später ein LTE-M-Modul (z. B. SIM7080G).

## E8: Mobilfunk (LTE-M)

Damit überträgt die Blackbox unterwegs selbst, ohne WLAN und ohne Handy: Live-Position, Fahrtende, Sturzmeldung (E2).

- **Netz:** In der Schweiz sind 2G und 3G abgeschaltet. SIM800L und ähnliche 2G-Module funktionieren nicht mehr. Nötig ist LTE-M (Cat-M1) oder LTE Cat-1. LTE-M gibt es bei Swisscom und Sunrise.
- **Modul:** SIM7080G (LTE-M/NB-IoT) als fertige Platine mit 5V-Eingang, z. B. von Waveshare. Alternative mit breiterer Netzabdeckung: A7670E (LTE Cat-1), braucht aber mehr Strom.
- **SIM:** IoT-SIM mit Datenvolumen, die LTE-M im Schweizer Netz unterstützt. Bedarf: Position alle 30 s während der Fahrt sind ca. 100 Byte, also wenige MB im Monat.
- **Versorgung:** aus `+5V` des LM2596. Sendespitzen ca. 0,5 A (SIM7080G) bzw. bis 2 A (Cat-1). Für Cat-1 einen eigenen Wandler vorsehen, sonst bricht die Spannung am ESP ein.
- **Pins:** UART an GPIO43/44 (frei, weil der ESP über USB-CDC loggt), PWRKEY an GPIO4. E3 (Drehzahl) weicht dann auf GPIO2 oder GPIO7 aus.
- **Antenne:** LTE-Antenne mit U.FL. Im Kunststoffgehäuse geht es, aussen montiert ist der Empfang besser. Abstand zur GPS-Antenne halten.
- **Ziel in Home Assistant:** HA ist von aussen meist nur über Nabu Casa oder einen Reverse Proxy erreichbar. Einfachster Weg: HTTPS-Webhook über die Nabu-Casa-URL. MQTT direkt braucht einen von aussen erreichbaren Broker (TLS, eigener Benutzer).
- **Firmware:** WLAN bleibt bevorzugt für den Upload der ganzen Fahrt. LTE überträgt nur Live-Daten und Ereignisse, damit das Datenvolumen klein bleibt.
- **Grenze:** Läuft nur, solange der Zündschlüssel steckt. Eine Diebstahlortung im Stand bräuchte Dauerplus mit Deep Sleep.

## E3–E7: Ideen

- **E3 Drehzahl:** Signal vom Geber (Pickup) der elektronischen Zündung über einen Optokoppler an GPIO4, Messung mit dem Pulszähler (PCNT). Nie an der Primärseite der Zündspule abgreifen, dort treten mehrere hundert Volt auf. Gibt Drehzahl in der CSV und, zusammen mit der Geschwindigkeit, den eingelegten Gang.
- **E4 Temperatur:** DS18B20 im Edelstahlröhrchen an GPIO7 (1-Wire, 4,7 kΩ nach 3,3 V). Lufttemperatur (Glätte-Warnung unter 3 °C) und Motortemperatur, z. B. am Zylinderkopf.
- **E5 Reifendruck:** Fertige BLE-Ventilkappen-Sensoren senden Druck und Temperatur als BLE-Advertising. Der ESP32 liest sie mit, ohne zusätzliche Hardware in der Blackbox.
- **E6 Display:** 1,3" OLED SH1106 am I2C-Bus für Geschwindigkeit, Spannung, Uhrzeit. Ausserhalb der Blackbox, eigenes Gehäuse am Cockpit.
- **E7 Wartung und Reichweite:** nur Software. Gesamtkilometer aus dem GPS, Ölwechsel- und Kettenpflege-Erinnerung in Home Assistant, Tankreichweite ab einem „vollgetankt“-Befehl per BLE.
