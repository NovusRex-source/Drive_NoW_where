# Erweiterungen

Die Grundversion (GPS-Logging, SD, BLE, WLAN-Upload, Batterieüberwachung) läuft ohne Erweiterungen. Jede lässt sich einzeln nachrüsten. Pins, I2C-Adressen und Strombedarf sind so verteilt, dass alle gleichzeitig möglich sind, mit dem ESP32-S3 Super Mini.

## Ausbauplan

| Stufe | Inhalt | Gehäuse | Status |
|---|---|---|---|
| 0 Grundversion | GPS, SD, BLE, WLAN-Upload, Batterie | `variant="basis"` (innen 115 × 80 × 28) | im Bau, Testdruck PLA |
| 1 Ausbau | E1 Laden, E2 IMU, E3 Drehzahl, E4 Temperatur, E6 Display, E7 Wartung, E8 Handy-Hotspot, E9 Tankinhalt | `variant="ausbau"` (innen 170 × 80 × 28) | Teile da (ausser DS18B20-Fühler), Gehäuse modular konstruiert, Passprobe der Einsätze offen |
| später | E5 Reifendruck, E10 Wegfahrsperre | keine Änderung | offen |

- **Stufe 1** braucht die breitere Blackbox mit Tasche für das Lademodul, IMU und einer zweiten Kabelverschraubung für Display, Temperaturfühler und Drehzahl. Siehe [enclosure/README.md](../enclosure/README.md#variante-ausbau). Der PC817 kommt später auf eine eigene kleine Platine, der DS18B20 hat eine eigene Klemmenplatine. Die Module sind gemessen. Sie sitzen auf zwei Einsätzen, die vor der Schale gedruckt werden und als Passprobe dienen.
- **Mikrocontroller:** Der Super Mini reicht, weil das Modem durch den Handy-Hotspot entfällt. Nach Stufe 1 bleiben GPIO43 und GPIO44 frei. Erst wenn später mehr Pins nötig sind, auf den ESP32-S3-DevKitC-1 N16R8 wechseln (gleicher Chip, gleicher Code, ca. 30 freie GPIO).
- **Firmware:** Alle Pins stehen in einer Konfigurationsdatei. Jede Erweiterung ist ein eigener Task, der nur startet, wenn das Teil beim Booten gefunden wird.

## Pinplan (Super Mini)

| Pin | Funktion | Stufe |
|---|---|---|
| GPIO1 | INA226 ALERT | 0 |
| GPIO2 | E6 Tasten am Display (ADC). IMU INT wird nicht benutzt | 1 |
| GPIO4 | E3 Drehzahl (PC817) | 1 |
| GPIO5/6 | GPS UART1 | 0 |
| GPIO7 | E4 DS18B20 (1-Wire, 4,7 kΩ nach 3,3 V) | 1 |
| GPIO8/9 | I2C: INA226, E2 IMU, E6 Display | 0/1 |
| GPIO10–13 | SD (SPI) | 0 |
| GPIO43/44 | Reserve (z. B. Summer, CS für Motortemperatur) | – |

**I2C-Adressen:** INA226 0x40, MPU6050 0x68, OLED 0x3C. Keine Überschneidung.

**Strom aus `+5V` (LM2596):** Grundversion ca. 0,2 A, IMU, Display und DS18B20 zusammen unter 0,05 A. Das Lademodul hängt direkt an 12 V und belastet den LM2596 nicht.

## Bestellung Stufe 1

| Teil | Für | Hinweis |
|---|---|---|
| SW3518S-Modul 6–32 V | E1 | |
| GY-521 MPU6050 | E2 | für den Anfang gut, Adresse 0x68 |
| PC817 (DIP-4) | E3 | mit 1 kΩ Vorwiderstand am Eingang, 10 kΩ Pullup am Ausgang |
| DS18B20 Edelstahl, 1 m | E4 | 4,7 kΩ aus den vorhandenen Widerständen |
| 1,3" OLED SH1106 **4-Pin (I2C)** | E6 | Die 7-Pin-Version ist ab Werk SPI und braucht 5 Pins. Umlöten auf I2C geht, ist aber fummelig |

## E1: USB-C-Schnellladen (SW3518S)

**Modul:** SW3518S-Abwärtswandler, Eingang 6–30 V (Aufdruck „DC6-30V“), USB-C mit PD 3.0, PPS, QC4/QC3, SCP, AFC. Rote und schwarze Anschlussleitung schon angelötet.

- **Leistung:** An 12 V realistisch 9 V × 3 A ≈ 27 W, also ca. 2,5 A aus dem Bordnetz. Die angegebenen 50 W gibt es nur bei höherer Eingangsspannung.
- **Anschluss:** Rot an D5 (TSF20H150C, eine Anode an S1-Ausgang, Kathode in der Mitte), Schwarz an den Masse-Stern. Das Modul hängt damit hinter S1 und läuft nur, solange der Zündschlüssel steckt.
- **Sicherung:** Die Inline-Sicherung 5 A am Abgriff reicht für Blackbox (0,3 A) und Laden (2,5 A).
- **Zündschloss:** Werden dessen Kontakte beim Laden warm, das Modul über ein kleines Relais schalten (Spule an „Schlüssel steckt“).
- **Gehäuse:** Platine 18 × 48 × 1 mm, 3 mm Bauteile oben (USB-C), 8 mm unten (USB-A). Sie wird geklemmt, weil sie keine Löcher hat. Beide Buchsen gehen durch die Rückwand.
- **Wärme:** Das Modul sitzt in einem geschlossenen Kunststoffgehäuse. Vor dem Einbau 30 min unter Last testen und die Temperatur prüfen.

## E2: Sturzerkennung und Schräglage (IMU)

**Sensor:** GY-521 mit MPU6050 (bestellt). Später besser: LSM6DSO oder BMI270, weniger Rauschen. Messbereich ±16 g, Abtastung 100 Hz oder mehr.

- **Anschluss:** VCC an 3,3 V (das GY-521 hat einen eigenen Regler und läuft auch an 3,3 V), GND, SDA/SCL parallel zum INA226 (GPIO8/9), INT bleibt offen. AD0 offen lassen (Adresse 0x68).
- **Einbau:** fest mit dem Gehäuseboden verschraubt, nicht auf Schaumstoff, damit die Messung nicht nachschwingt. Achsen möglichst parallel zum Motorrad. Die Nulllage wird im Stand per BLE-Befehl kalibriert.
- **Schräglage:** Aus Beschleunigung und Gyro (Komplementärfilter) ergibt sich der Rollwinkel. Er kommt als Spalte `lean` in die CSV, das Maximum pro Fahrt in die Zusammenfassung.
- **Sturzerkennung:** Ein Sturz gilt erst, wenn alles zusammenkommt:
  1. Stoss über ca. 4 g, **und danach**
  2. Rollwinkel über 60° für mehr als 5 s, **und**
  3. GPS-Geschwindigkeit unter 5 km/h.

  Ein Schlagloch allein (kurzer Stoss) oder der Seitenständer (ca. 10–15°) lösen so nicht aus. Umfallen im Stand wird über Punkt 2 und 3 ohne Stoss als „umgefallen“ gemeldet.
- **Meldung:** Über den Handy-Hotspot (E8) direkt als MQTT-Ereignis an Home Assistant, von dort Push-Benachrichtigung an hinterlegte Kontakte. Zusätzlich BLE-Ereignis und Eintrag in der Fahrt. **Grenze:** Ohne Hotspot oder ohne Netz geht keine Meldung raus.

## E3: Drehzahl

- **Quelle:** Die Zündbox CD1630 hat laut Schema keinen Drehzahlausgang. Geplant sind deshalb die beiden **gelben Statoradern** zum Regler. Ihre Frequenz folgt der Drehzahl, und ein Fehler dort stört die Zündung nicht.
- **Anschluss:** beide gelben Adern über R1 an PC817 Pin 1 und 2, D7 (1N914) antiparallel, Ausgang mit 10 kΩ nach 3,3 V an GPIO4. Eigene kleine Sicherung (z. B. 100 mA) direkt am Abgriff.
- **R1 erst nach der Messung festlegen.** Je nach Reglerbauart liegen an Gelb nur gut 15 V oder deutlich mehr. 1 kΩ ist dafür zu klein, Richtwert 4,7 kΩ / 1 W.
- **Impulse pro Umdrehung:** gleich der Zahl der Polpaare im Schwungrad (bei 12 Polen 6). Einmal mit einem Drehzahlmesser abgleichen, dann `SET rpm_ppr=N`.
- **Firmware anpassen:** `rpmIsr()` verwirft Impulse unter 3 ms. Bei 6 Impulsen pro Umdrehung endet die Anzeige damit bei ca. 3300/min.
- **Nicht anzapfen:**
  - Orange (Zündspule) und Rot/Grün vom Stator zur Zündbox: mehrere hundert Volt.
  - Braun, Blau, Schwarz vom Impulsgeber: Der Optokoppler belastet das Signal und kann Zündaussetzer auslösen.
- Ergibt Drehzahl in der CSV und, zusammen mit der Geschwindigkeit, den eingelegten Gang.

## E4: Temperatur

- DS18B20 an GPIO7, 4,7 kΩ von DATA nach 3,3 V. Mehrere Fühler am selben Draht sind möglich.
- **Lufttemperatur:** Fühler im Fahrtwind, nicht in der Abwärme des Motors. Glättewarnung unter 3 °C auf dem Display.
- **Motortemperatur nicht mit dem DS18B20:** Er misst nur bis 125 °C, das PVC-Kabel hält etwa 80 °C, ein luftgekühlter Zylinderkopf wird 150–250 °C heiss. Dafür später ein K-Thermoelement als Zündkerzen-Unterlegring mit MAX6675 oder MAX31855 (SPI am SD-Bus, CS an GPIO43).

## E6: Display

- 1,3" OLED SH1106, 128 × 64, I2C (4-Pin), am Cockpit in eigenem kleinem Gehäuse.
- **Anzeige:** Geschwindigkeit gross, darunter Uhrzeit, Batteriespannung, Tageskilometer. Zweite Seite: Schräglage, Drehzahl, Lufttemperatur, Reichweite (E9). Dritte Seite: System. Vierte Seite: Lage live mit künstlichem Horizont, Neigung, Nickwinkel und Drehraten. Umschalten automatisch im Stand, per Taste oder per Handy ([firmware.md](firmware.md#display-und-tasten)).
- **Warnungen:** Batteriespannung, Glätte, Tankreserve, kein GPS-Fix.
- **Leitung:** eigenes 4-adriges Kabel (3,3 V, GND, SDA, SCL) durch die zweite Kabelverschraubung, höchstens ca. 1 m, verdrillt, I2C auf 100 kHz. Die Reserveadern im Versorgungskabel nicht nehmen, sie laufen neben der Plusleitung.
- **Tasten:** zwei Taster am Display-Gehäuse über eine einzige zusätzliche Ader. Das Kabel hat damit 5 Adern.
  - Taste 1 von `TASTE` nach GND, Taste 2 von `TASTE` über 10 kΩ nach GND (Widerstand im Display-Gehäuse).
  - `TASTE` an GPIO2. Am ESP zusätzlich 10 kΩ nach 3,3 V und 100 nF nach GND gegen Störungen der Zündung. Ohne Tasten bleibt der Pin offen.
- **Befestigung:** Magnetfuss für den Stahltank mit 3 gummierten Magneten und Sicherungsschnur, siehe [enclosure/README.md](../enclosure/README.md#display-gehäuse-mit-tasten-und-magnetfuss-für-den-tank).
- **Lesbarkeit:** OLED ist in praller Sonne schwach. Schräg montieren oder mit kleiner Blende abschatten.

## E7: Wartung

Nur Software. Gesamtkilometer aus dem GPS, Ölwechsel- und Kettenpflege-Erinnerung in Home Assistant.

## E8: Handy-Hotspot statt Modem

Der ESP32 verbindet sich unterwegs über WLAN mit dem Hotspot des Handys. Damit gibt es Live-Daten und Sturzmeldung ohne Modem und SIM.

- **Konfiguration per BLE:** WLAN-Liste (Heim-WLAN, Hotspot) mit Priorität. Das Heim-WLAN wird für den Upload der ganzen Fahrt bevorzugt, der Hotspot nur für Live-Daten und Ereignisse, damit das Datenvolumen klein bleibt.
- **2,4 GHz:** Der ESP32 kann kein 5 GHz. Beim iPhone „Kompatibilität maximieren“ einschalten, bei Android das 2,4-GHz-Band wählen.
- **Ziel in Home Assistant:** Von unterwegs ist HA nur über Nabu Casa oder einen Reverse Proxy erreichbar. Einfachster Weg: HTTPS-Webhook über die Nabu-Casa-URL. MQTT direkt braucht einen von aussen erreichbaren Broker (TLS, eigener Benutzer).
- **Datenvolumen:** Position alle 30 s sind ca. 100 Byte, also wenige MB im Monat.
- **Modem als Alternative:** Wenn das Handy nicht immer dabei ist, LTE-M-Modul SIM7080G an GPIO43/44. In der Schweiz sind 2G und 3G abgeschaltet, SIM800L-Module gehen nicht mehr.

## E9: Tankinhalt

Den Tank direkt zu messen ist am Motorrad aufwendig und riskant. Deshalb wird der Inhalt berechnet.

| Weg | Beurteilung |
|---|---|
| **Berechnung aus Kilometern und Verbrauch** | **Gewählt.** Nach dem Tanken per BLE „vollgetankt“ und die getankten Liter melden. Die Firmware lernt daraus den Verbrauch pro 100 km und zeigt Restinhalt und Reichweite. Mit Drehzahl (E3) wird die Schätzung genauer. |
| Hebelgeber im Tank | Braucht einen Flansch oder eine Bohrung im Tank. Nur mit einem Tank, der dafür vorbereitet ist |
| Kapazitiver Sensor aussen am Tank | Misst nicht durch einen Stahltank |
| Durchflussmesser in der Benzinleitung | Ungenau bei den kleinen Mengen eines Vergasers, bremst den Benzinfluss |
| Ultraschall oder Druck im Tank | Elektronik im Benzindampf: **nicht machen** |

**Sicherheit:** Keine Elektronik, Bohrungen oder Sensoren in oder an den Tank ohne dafür zugelassene Teile. Benzindampf ist explosiv.

**Reservehahn:** Die Condor hat einen Benzinhahn mit Reserve. Die Firmware warnt, wenn die berechnete Reichweite unter die Reserve fällt. Ein Schalter am Hahn, der „Reserve“ meldet, wäre als Ergänzung möglich.

## E5: Reifendruck (später)

Fertige BLE-Ventilkappen-Sensoren senden Druck und Temperatur als BLE-Advertising. Der ESP32 liest sie mit, ohne zusätzliche Hardware in der Blackbox. Vor dem Kauf prüfen, ob das Protokoll des Sensors bekannt ist.

## E10: Wegfahrsperre mit Relais (später, Idee)

Der Motor lässt sich ohne Schlüssel starten. Ein Relais legt deshalb die Stopp-Leitung Schwarz/Weiss der Zündbox parallel zum Stoppknopf an Masse. Entsperrt wird mit Schlüssel und gekoppeltem Handy (BLE).

- **Bistabiles Relais (zwei Spulen):** Es behält seine Stellung ohne Strom. Ein normales Relais ist ungeeignet: Entweder stirbt der Motor bei einem Stromausfall während der Fahrt ab, oder die Sperre ist ohne Strom offen.
- **Ansteuerung:** je Spule ein Transistor mit Freilaufdiode, Pulldown am Eingang. GPIO44 ist frei, GPIO2 ist inzwischen für die Tasten belegt. Für die zweite Spule braucht es also einen anderen Pin, z. B. GPIO4, falls die Drehzahl umzieht, oder einen Portexpander am I2C. GPIO43 nicht nehmen, er gibt beim Booten Daten aus und könnte das Relais schalten.
- **Sperren:** per Handy vor dem Abziehen des Schlüssels, danach ist die Blackbox stromlos. Die Firmware sperrt nur bei Drehzahl 0 und Stillstand, nie automatisch während der Fahrt.
- **Voraussetzungen:** E3 (Drehzahl) läuft zuverlässig. Spannung an Schwarz/Weiss bei laufendem Motor ist bekannt, sie kann bei CDI-Zündungen hoch sein. Danach richten sich Relaiskontakt und Messgerät.
- **Notentsperrung:** versteckter Schalter in Reihe mit dem Relaiskontakt, falls Handy oder Blackbox ausfallen.
- **Grenze:** Wer Schwarz/Weiss durchtrennt, umgeht die Sperre. Sie ergänzt ein mechanisches Schloss, ersetzt es aber nicht.
