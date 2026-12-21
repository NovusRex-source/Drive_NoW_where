# Erweiterungen

Mögliche Erweiterungen. Die Grundversion (GPS-Logging, SD, BLE, Upload, Batterieüberwachung) läuft ohne sie. Jede lässt sich einzeln nachrüsten, ohne die anderen zu blockieren: Pins, Bus-Adressen und Strombedarf sind unten so verteilt, dass alle gleichzeitig möglich sind.

## Ausbauplan

| Stufe | Inhalt | Mikrocontroller | Gehäuse | Status |
|---|---|---|---|---|
| 0 Grundversion | GPS, SD, BLE, WLAN-Upload, Batterie | ESP32-S3 Super Mini | `variant="basis"` (117 × 80 × 28 innen) | im Bau |
| 1 Komfort | E2 IMU, E5 Reifendruck, E6 Display, E7 Wartung | Super Mini (reicht) | basis, IMU auf freiem Boden links hinten | möglich |
| 2 Vollausbau | zusätzlich E1 Laden, E3 Drehzahl, E4 Temperatur, E8 LTE-M | **ESP32-S3-DevKitC-1 N16R8** | `variant="ausbau"` (140 × 120 × 28 innen) | theoretisch |

- **Stufe 1** braucht keine neuen Druckteile. Die IMU kommt auf den freien Boden links hinten in der Basis-Blackbox (ca. x 10, y 60), festgeschraubt oder mit dünnem, hartem Klebeband. Display und Reifendruck brauchen nichts in der Box.
- **Stufe 2** braucht die grössere Blackbox und eine grössere Montageplatte (siehe [enclosure/README.md](../enclosure/README.md#variante-ausbau-theoretisch)). Die Masse von Modem, Lademodul, IMU und EXT-Platine sind geschätzt. Vor dem Druck alle Module messen und die Liste `modules_ausbau` in `gehaeuse.scad` anpassen.
- **E1 vorziehen:** Das SW3518S-Lademodul lässt sich eventuell schon in die Basis-Blackbox setzen. Das entscheidet sich nach dem Messen. Passt es nicht, kommt es mit Stufe 2.
- **Firmware:** Alle Pins stehen in einer Konfigurationsdatei. Der Wechsel vom Super Mini zum DevKitC-1 ist nur eine andere Pinliste, gleicher Chip, gleicher Code.

## Mikrocontroller

Der Super Mini hat wenige herausgeführte Pins. Mit Stufe 2 sind alle belegt, ohne Reserve. Optionen:

| Board | Freie GPIO | Grösse | Bemerkung |
|---|---|---|---|
| ESP32-S3 Super Mini (jetzt) | ca. 16 | 18 × 23 mm | reicht für Stufe 0 und 1 |
| **ESP32-S3-DevKitC-1 N16R8** | ca. 30 | 26 × 70 mm (mit Stiftleisten ca. 18 mm hoch) | **Empfehlung für Stufe 2.** Gleicher Chip, 16 MB Flash, 8 MB PSRAM (hilft bei TLS über LTE und Display-Puffer), USB-C für USB und UART |
| Waveshare ESP32-S3-Zero | ca. 18 | 18 × 24 mm | kaum mehr Pins als der Super Mini, kein Gewinn |
| LilyGO T-SIM7080G-S3 | wenige frei | ca. 70 × 30 mm | ESP32-S3 und SIM7080G auf einer Platine, spart das Modem-Modul. Pins und SD-Anschluss vor dem Kauf prüfen |
| I2C-Port-Expander (MCP23017) | +16 | klein | nur für langsame Signale (Taster, LEDs), nicht für Drehzahl oder UART |

**Pinplan DevKitC-1 N16R8 (Stufe 2):** Die Pins der Grundversion bleiben gleich, damit die Firmware nur ergänzt wird.

| Pin | Funktion |
|---|---|
| GPIO1, 2, 4–13 | wie Super Mini (INA ALERT, IMU INT, Drehzahl, GPS, DS18B20, I2C, SD) |
| GPIO17/18 | E8 Modem UART2 (GPIO43/44 sind am DevKit mit dem USB-UART-Wandler verbunden) |
| GPIO14 | E8 Modem PWRKEY |
| GPIO15 | E8 Modem Status |
| GPIO16 | Summer (Sturz- und Spannungswarnung) |
| GPIO21, 38–42, 47 | Reserve |
| meiden | GPIO0, 3, 45, 46 (Strapping), 19/20 (USB), 35–37 (PSRAM bei N16R8), 48 bzw. 38 je nach Board-Version (RGB-LED) |

## Pinplan Super Mini

| Pin | Grundversion | Erweiterung |
|---|---|---|
| GPIO1 | INA226 ALERT | – |
| GPIO2 | frei | E2 IMU INT1 |
| GPIO4 | frei | E3 Drehzahl (Optokoppler) |
| GPIO5/6 | GPS UART1 | – |
| GPIO7 | frei | E4 DS18B20 (1-Wire) |
| GPIO8/9 | I2C (INA226) | E2 IMU, E6 Display am selben Bus |
| GPIO10–13 | SD (SPI) | – |
| GPIO43/44 | frei (Konsole läuft über USB-CDC) | E8 Modem UART |

Damit sind alle herausgeführten freien Pins belegt. Für weitere Sensoren bleibt der I2C-Bus.

**I2C-Adressen:** INA226 0x40, IMU 0x6A (LSM6DSx) oder 0x68 (BMI270), Display 0x3C. Keine Überschneidung.

**Strom aus `+5V` (LM2596, max. ca. 2 A dauerhaft):** Grundversion ca. 0,2 A, IMU, Display und DS18B20 zusammen unter 0,05 A, Modem SIM7080G Spitzen ca. 0,5 A. Passt. Ein Cat-1-Modem (bis 2 A Spitze) braucht einen eigenen Wandler.

**Platz:** IMU und DS18B20-Anschluss passen noch in die Blackbox. Modem und SW3518S-Lademodul brauchen eine angepasste Tasche, das Modem eventuell ein höheres Gehäuse. Display und Temperaturfühler sitzen aussen und kommen über die Reserveadern bzw. eine zweite Kabelverschraubung.

## Übersicht

| Nr. | Erweiterung | Hardware | Pins | Status |
|---|---|---|---|---|
| E1 | USB-C-Schnellladen | SW3518S-Modul | – | möglich, Modul wird bestellt |
| E2 | Sturzerkennung und Schräglage | IMU (Beschleunigung + Gyro) | I2C, GPIO2 (INT) | möglich |
| E3 | Drehzahl | Optokoppler am Geber der Zündung | GPIO4 | möglich |
| E4 | Temperatur | DS18B20 (Luft, Motor) | GPIO7 (1-Wire) | möglich |
| E5 | Reifendruck | BLE-Reifendrucksensoren (Ventilkappen) | – (BLE) | möglich |
| E6 | Display | 1,3" OLED SH1106 | I2C | möglich |
| E7 | Wartung und Reichweite | nur Software | – | möglich |
| E8 | Mobilfunk (LTE-M) | SIM7080G-Modul + IoT-SIM | UART: GPIO43/44 | möglich |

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
- **Pins:** UART an GPIO43/44 (frei, weil der ESP über USB-CDC loggt). Kein PWRKEY-Pin: Das Modul startet über die Auto-Power-On-Brücke der Platine selbst, Neustart per AT-Befehl.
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
