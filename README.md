# Drive NoW where – Motorrad-Boardcomputer

Boardcomputer für eine **Condor A350** (umgerüstet auf 12 V mit elektronischer Zündung) auf Basis eines **ESP32-S3 Super Mini**. Er zeichnet Fahrten per GPS auf, speichert sie auf einer SD-Karte, sendet Live-Daten über BLE an das Handy und lädt die Fahrten automatisch zu **Home Assistant** hoch, sobald WLAN verfügbar ist. Dazu überwacht er die Batteriespannung und stellt Lademöglichkeiten bereit (USB-C für das Handy, XT60 für die Bordbatterie).

## Funktionen

| Funktion | Umsetzung |
|---|---|
| Fahrtencomputer | GPS (Quescan G10A-F30, u-blox M10): Geschwindigkeit, Route, Zeit, Distanz, Fahrzeit; Datenmodell erweiterbar |
| Backup | Jede Fahrt als CSV auf microSD (`/trips/`), hochgeladene Fahrten in `/uploaded/` |
| Upload | Bei laufender Zündung in Reichweite des WLANs: MQTT (Zusammenfassung) + InfluxDB (Trackpunkte) → Home Assistant |
| Live-Daten | BLE-GATT-Service mit Notify (1 Hz) |
| Batterieüberwachung | INA226 (Spannung und Strom, I2C), Warnschwellen, Abschaltung bei Unterspannung |
| USB-Laden | Erweiterung: SW3518S-Lademodul (USB-C PD) in der Blackbox, läuft, solange der Schlüssel steckt |
| Batterie laden | XT60-Ladeport am Sicherungskasten, eigener Steckplatz mit 15 A |

## Bauteile

![Bauteile](docs/img/bauteile.jpg)

Von oben links: microSD-Leser, INA226, ESP32-S3 Super Mini, GPS G10A-F30, LM2596HVS, CH224K (nur Testnetzteil), 1.5KE180CA (wird nicht verwendet).

## Übersicht

```mermaid
flowchart LR
    BAT["Batterie 12 V"] -->|"15 A"| FB["Sicherungskasten (Bestand)<br/>Zündung, Licht, Hupe"]
    FB --> KEY["Zündschloss"]
    KEY -->|"Schlüssel steckt, Inline 5 A"| S1["S1 in der Blackbox"]
    S1 -->|"D5"| USBC["USB-C-PD-Modul<br/>(in der Blackbox)"]
    S1 --> PROT["Verpolschutz D1"]
    PROT --> INA["INA226"] --> BUCK["LM2596HVS<br/>5,1 V"]
    BUCK --> ESP["ESP32-S3 Super Mini"]
    ESP <-->|"UART"| GPS["GPS G10A-F30"]
    ESP <-->|"SPI"| SD["microSD"]
    ESP -.->|"BLE"| PHONE["Handy"]
    ESP -.->|"WLAN"| HA["Home Assistant"]
    FB -->|"15 A"| XT60["XT60-Ladeport"]
```

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [docs/fortschritt.md](docs/fortschritt.md) | Projekttagebuch: Stand, Passproben, Entscheidungen mit Bildern |
| [docs/schaltplan.md](docs/schaltplan.md) | Schaltplan, Teilschaltungen, Pinbelegung, Netzliste |
| [docs/hardware.md](docs/hardware.md) | Stückliste, Hinweise zu den einzelnen Bauteilen |
| [docs/firmware.md](docs/firmware.md) | Software-Aufbau, Datenformat, GPS-Konfiguration, BLE |
| [docs/homeassistant.md](docs/homeassistant.md) | MQTT-Topics, InfluxDB, Dashboards |
| [docs/inbetriebnahme.md](docs/inbetriebnahme.md) | Aufbau- und Testreihenfolge, Einbau |
| [docs/verkabelung.md](docs/verkabelung.md) | Verkabelungsskizzen Fahrzeug und Blackbox, Leitungsliste |
| [docs/erweiterungen.md](docs/erweiterungen.md) | Ausbauplan: USB-C-Laden, Sturzerkennung, Drehzahl, Temperatur, Display, Handy-Hotspot, Tankinhalt, Reifendruck |
| [app/](app/README.md) | Android-App: Live-Werte, Lage, Fahrten, Einstellungen über Bluetooth |
| [enclosure/](enclosure/README.md) | 3D-Druck: Blackbox mit Service-Klappe, Montageplatte, XT60-Halter (OpenSCAD, STL) |

## Status

- [ ] Breadboard: ESP + GPS + SD, CSV-Logging
- [ ] BLE Live-Daten
- [ ] Stromversorgung: Verpolschutz, Spannungsmessung, 5 V (am Labornetzteil)
- [ ] Upload: WLAN, MQTT, InfluxDB, HA-Dashboard
- [ ] Einbau: Gehäuse, Kabelbaum, Sicherungskasten, Ladeports
- [ ] Erweiterungen ([Liste](docs/erweiterungen.md)): Stufe 1: USB-C-Laden, IMU (Sturz, Schräglage), Drehzahl, Temperatur, Display, Hotspot, Tankinhalt; später Reifendruck

## Sicherheit

- Den LM2596 **vor** dem Anschluss des ESP auf 5,1 V einstellen. Ab Werk liegt am Ausgang oft fast die Eingangsspannung an.
- Jede Leitung ab Batterie-Plus wird nah an der Batterie abgesichert.
- Den USB-C des ESP nur bei abgezogenem Zündschlüssel anstecken. Der Super Mini hat am 5V-Pin keine Diode.
- Arbeiten am Bordnetz nur mit abgeklemmtem Minuspol.
