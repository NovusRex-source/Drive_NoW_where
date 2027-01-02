# Firmware

**PlatformIO** mit dem Arduino-Framework (ESP32-S3) und FreeRTOS-Tasks. Der Code liegt in [`firmware/`](../firmware/).

## Erster Test: USB, ohne SD-Modul

Für den ersten Test wird der ESP nur über seinen USB-C versorgt. Die SD-Karte wird simuliert: Die Umgebung `test` legt die Fahrten in einem 64 KB grossen LittleFS-Bereich im Flash des ESP ab, statt auf der microSD. Das sind bei 1 Zeile pro Sekunde etwa 10 Minuten Aufzeichnung. Ist der Bereich voll, pausiert die Aufzeichnung mit einer Meldung.

```bash
cd firmware
pio run -e test -t upload   # bauen und flashen
pio device monitor          # Ausgabe ansehen, Befehle eingeben (HELP)
```

- Ohne 12 V misst der INA226 eine Busspannung unter 6 V oder ist gar nicht angeschlossen. Die Firmware erkennt das als 5-V-Betrieb (USB-C oder 5V-Pin) und gibt keine Batteriewarnungen aus.
- Eine Fahrt beginnt erst, wenn die Uhrzeit bekannt ist: entweder über das GPS (am Fenster) oder über NTP, sobald ein WLAN eingerichtet ist (`SET w1_ssid …`).
- `STATUS` zeigt „SD (simuliert, Flash): ok“, `LS` listet die Dateien. Auf dem Display steht bei SD „sim“.
- **Debug:** In der Umgebung `test` kommt alle 2 s eine Zeile `DBG …` mit GPS, INA226, SD, BLE und WLAN, über USB und über BLE. Über BLE erscheint sie als Notify der Befehls-Characteristic `45c34b0e-786d-4129-a802-825f777d6250`, aber erst nach der Kopplung mit PIN. `DEBUG 5` ändert den Abstand auf 5 s, `DEBUG 0` schaltet die Zeile aus.
- Mit funktionierendem SD-Modul wieder die normale Umgebung flashen: `pio run -e supermini -t upload`.

**Achtung:** Beim Test über USB keine 12 V und keinen LM2596 am 5V-Pin anschliessen. Der Super Mini hat am 5V-Pin keine Diode, die beiden Quellen würden gegeneinander arbeiten.

## Betrieb am 5V-Pin (ohne USB)

Die Firmware braucht keinen USB-Host: Sie startet auch, wenn der ESP nur über den 5V-Pin versorgt wird.

1. Über USB-C flashen, ohne Quelle am 5V-Pin: `pio run -e test -t upload` (ohne SD-Modul) oder `pio run -e supermini -t upload` (mit SD-Modul).
2. USB-C abziehen.
3. LM2596 ohne Last auf 5,1 V einstellen und prüfen, Spannung ausschalten.
4. OUT+ an den 5V-Pin und OUT− an GND anschliessen, dann einschalten.
5. Über BLE prüfen: `STATUS` senden. In der Umgebung `test` kommt zusätzlich alle 2 s die Debug-Zeile.

Liegt der INA226 an der 5-V-Leitung statt an 12 V, zeigt `STATUS` „5-V-Betrieb“ mit der gemessenen Spannung. Liegt er an 12 V, arbeitet die Batterieüberwachung normal.

## Tasks

| Task | Takt | Aufgabe |
|---|---|---|
| `gps` | 5 Hz | UBX-NAV-PVT lesen, Datenmodell aktualisieren |
| `logger` | 1 Hz | Datenpunkt auf SD schreiben, alle 5 s `flush()` |
| `ble` | 1 Hz | Live-Paket per Notify senden, Befehle beantworten |
| `power` | 10 Hz | INA226 lesen, 5-V-Betrieb erkennen (Bus < 6 V) |
| `summary` | alle 30 s | Fahrt-Zusammenfassung (JSON) auf SD aktualisieren |
| `uploader` | alle 60 s | bekanntes WLAN suchen, offene Fahrten hochladen |
| `display` | 5 Hz, Seite Lage bis ca. 10 Hz | optional, sendet nur geänderte Zeilen |
| `buttons` | 66 Hz | Tasten am Display, nur mit Display |

Alle Tasks teilen sich ein zentrales Datenmodell (`struct`, per Mutex geschützt). Ein neuer Sensor bekommt dort ein neues Feld. Logger, BLE und Upload übernehmen es.

## Ablauf

Der Boardcomputer hängt an der Zündung. Zündung aus schaltet ihn hart ab, ohne Vorwarnung.

```mermaid
stateDiagram-v2
    [*] --> Boot: Zündung an
    Boot --> Aufraeumen: letzte Fahrt abschliessen (JSON aus CSV)
    Aufraeumen --> Fahrt: neue Fahrt-Datei anlegen
    Fahrt --> Upload: bekanntes WLAN in Reichweite
    Upload --> Fahrt: fertig oder WLAN weg
    Fahrt --> [*]: Zündung aus (Strom weg)
```

Damit beim harten Abschalten nichts verloren geht:
- Der Logger schreibt alle 5 s mit `flush()`. Es fehlen höchstens die letzten Sekunden.
- Die Zusammenfassung (JSON) wird alle 30 s neu geschrieben und beim nächsten Start aus der CSV fertig berechnet.
- Dateien werden erst nach bestätigtem Upload verschoben. Ein abgebrochener Upload wird beim nächsten Mal wiederholt.
- Die laufende Fahrt wird nicht hochgeladen, nur abgeschlossene.

Der Upload einer Fahrt dauert wenige Sekunden. Kommst du mit laufender Zündung nach Hause, ist er meist fertig, bevor du abstellst.

## Datenformat auf SD

Eine Datei pro Fahrt: `/trips/YYYY-MM-DD_HHMM.csv`

```
ts,lat,lon,alt,speed_kmh,heading,sats,hdop,vbat,ibat
2026-12-21T14:30:01Z,47.37690,8.54170,408.2,52.4,87.0,14,0.8,13.92,142
```

Zu jeder Fahrt gibt es eine Zusammenfassung: `/trips/YYYY-MM-DD_HHMM.json`

```json
{
  "start": "2026-12-21T14:30:01Z",
  "end": "2026-12-21T15:12:44Z",
  "distance_km": 38.4,
  "duration_s": 2563,
  "moving_s": 2210,
  "avg_kmh": 62.5,
  "max_kmh": 118.0,
  "vbat_min": 12.41,
  "vbat_max": 14.38,
  "vbat_crank_min": 10.9,
  "start_pos": [47.3769, 8.5417],
  "end_pos": [47.4980, 8.7241]
}
```

Nach einem bestätigten Upload werden beide Dateien nach `/uploaded/` verschoben. Was noch in `/trips/` liegt, ist noch nicht hochgeladen.

Etwa 200 KB pro Stunde, also Speicher für Jahre.

## GPS-Konfiguration (G10A-F30)

Mit der Bibliothek `SparkFun u-blox GNSS v3` bei jedem Start:

1. Mit 38400 Baud verbinden.
2. UART1 auf 115200 Baud stellen und neu verbinden.
3. Messrate auf 5 Hz stellen.
4. NMEA ausschalten, UBX-NAV-PVT einschalten.
5. Dynamikmodell auf „Bike“ (`dynModel 10`) stellen, falls die Firmware es anbietet. Sonst „Automotive“ (`4`).
6. Konfiguration im Flash speichern.

Die Uhrzeit kommt aus NAV-PVT (UTC). Ohne GPS-Fix wird sie über NTP gesetzt, sobald WLAN da ist.

## Batteriespannung

- INA226 über I2C (Adresse 0x40), Mittelung im Chip auf 16 Werte, Wandlungszeit 1,1 ms.
- `vbat = bus_V + U_D1`. Die Korrektur `U_D1` (1N4007: ca. 0,7–0,9 V) einmal mit dem Multimeter ermitteln.
- Strom des Boardcomputers wird mitgeloggt (`ibat` in mA).
- Alert-Grenze für Unterspannung auf 12,0 V, Interrupt an GPIO1.

| Zustand | Schwelle | Aktion |
|---|---|---|
| Zündung an, Motor aus | < 12,2 V | Warnung: Batterie schwach |
| Bus < 6 V | 5-V-Betrieb (USB-C oder 5V-Pin) | keine Spannungswarnungen |
| Motor an, > 30 km/h seit 60 s | < 13,2 V | Warnung: Ladung zu gering (im Leerlauf lädt die Lichtmaschine kaum, daher nur bei Fahrt) |
| Motor an | > 14,8 V | Warnung: Regler defekt |
| Anlassen | Minimum speichern | `vbat_crank_min` als Zustand der Batterie |

## BLE

Eigener GATT-Service:

| Element | UUID | Eigenschaften |
|---|---|---|
| Service | `84c3b60a-6344-449c-92c1-7f0421716c84` | |
| Live-Daten | `70fa2dab-9d03-4f2f-8fd7-25d43eef8963` | Read, Notify (1 Hz) |
| Befehle | `45c34b0e-786d-4129-a802-825f777d6250` | Write (nur gekoppelte Geräte) |

**App-Protokoll:** Die [Android-App](../app/README.md) schreibt Befehle mit vorangestelltem Byte `0x01` in die Befehls-Characteristic. Die Antwort kommt in Stücken per Notify zwischen `0x02` und `0x04`. Ohne `0x01` ist die Antwort reiner Text, so funktionieren auch BLE-Terminals. `JSON` liefert alle Live-Werte, `READ pfad offset` liefert ein Stück einer Fahrt-Datei (erste Zeile: Dateigrösse, danach höchstens 4000 Byte).

**Speicherplatz:** Der App-Slot ist fast voll. `check_size.py` bricht den Build ab, wenn `firmware.bin` nicht hineinpasst.

Live-Paket (little endian, 24 Byte):

| Offset | Typ | Feld | Einheit |
|---|---|---|---|
| 0 | `uint32` | Unix-Zeit | s |
| 4 | `int32` | Breite | 1e-7 ° |
| 8 | `int32` | Länge | 1e-7 ° |
| 12 | `uint16` | Geschwindigkeit | 0,1 km/h |
| 14 | `uint16` | Batteriespannung | mV |
| 16 | `uint32` | Fahrt-Distanz | m |
| 20 | `uint16` | Fahrzeit | s |
| 22 | `uint8` | Satelliten | |
| 23 | `uint8` | Status-Bits | Bit 0 Fix, Bit 1 5-V-Betrieb, Bit 2 Warnung |

Befehle (ASCII): `RESET_TRIP`, `WIFI <ssid> <pass>`, `UPLOAD_NOW`.

Zum Testen: nRF Connect. Später eine Web-Bluetooth-Seite oder eigene App.

## Display und Tasten

| Seite | Inhalt |
|---|---|
| 1 Fahrt | Geschwindigkeit, Uhrzeit, Spannung, Kilometer |
| 2 Sensoren | Schräglage, Drehzahl, Temperatur, Reichweite, Fahrzeit |
| 3 System | Gesamtkilometer, offene Fahrten, WLAN, SD, Firmware |
| 4 Lage | künstlicher Horizont, Neigung (R/L), Nickwinkel, Drehraten roll/nick/gier in °/s |

**Vom Handy** (BLE-Terminal, gekoppelt) oder über USB:

| Befehl | Wirkung |
|---|---|
| `PAGE 4` | Seite 4 fest anzeigen, bis zum Neustart. `PAGE 0` = automatisch |
| `SET pages=14` | im Stand nur Seite 1 und 4 abwechselnd zeigen, bleibt gespeichert |
| `SET page_ride=4` | Seite während der Fahrt, bleibt gespeichert |
| `IMU` | Neigung und Drehraten als Text |

**Tasten:**

| Taste | Kurz | Lang (1,2 s) |
|---|---|---|
| 1 | nächste Seite | automatisch |
| 2 | zeigt die Aktion der Seite | führt sie aus, nur im Stand: Seite 1 neue Fahrt, 2 vollgetankt, 3 hochladen, 4 Nullpunkt der Lage |

**SD-Karte:** Beim Start macht die Firmware einen Schreibtest. Ist die Karte voll oder schreibgeschützt, meldet sie einen Fehler und zeichnet nichts auf. `FORMAT_SD JA` löscht die ganze Karte, legt ein neues FAT-Dateisystem an und startet neu.

**Lage einrichten:** Motorrad aufrecht stellen und `CAL_IMU` senden (oder Taste 2 auf Seite 4 halten). Stimmen Neigung und Nick nicht mit dem Motorrad überein, mit `SET imu_fwd=…` (x, -x, y, -y, z, -z) die Achse des Sensors wählen, die nach vorne zeigt. Unter 10 km/h kommt die Neigung aus der Schwerkraft, darüber aus Gierrate und Geschwindigkeit.

## Zugangsdaten

WLAN, MQTT und InfluxDB-Token liegen im NVS des ESP, nicht im Code und nicht im Repository.
