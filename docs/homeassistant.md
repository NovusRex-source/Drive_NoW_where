# Home Assistant

Der Upload läuft über zwei Wege:

| Weg | Inhalt | Warum |
|---|---|---|
| MQTT (Add-on Mosquitto) | Fahrt-Zusammenfassung, aktueller Status | MQTT Discovery legt Sensoren automatisch an |
| InfluxDB (Add-on) | alle Trackpunkte mit Original-Zeitstempel | HA-Sensoren speichern nur die Upload-Zeit |

Auswertung der Trackpunkte mit Grafana (Add-on). Die Route wird zusätzlich als GPX unter `/config/www/trips/` abgelegt und kann in einer Karte angezeigt werden.

## Ablauf

Der Boardcomputer läuft nur bei Zündung an. Der Upload passiert deshalb während der Fahrt oder im Stand mit laufender Zündung.

1. Alle 60 s sucht der ESP nach bekanntem WLAN (Heim-WLAN, danach Handy-Hotspot).
2. Für jede abgeschlossene Fahrt in `/trips/`: CSV an InfluxDB, JSON an MQTT.
3. Nur bei Erfolg beider Uploads werden die Dateien nach `/uploaded/` verschoben.
4. Status an MQTT senden.

Ein abgebrochener Upload (Zündung aus, WLAN weg) wird beim nächsten Mal wiederholt.

## MQTT-Topics

Basis: `drivenowwhere/`

| Topic | Inhalt | Retain |
|---|---|---|
| `drivenowwhere/status` | `online` / `offline` (Last Will) | ja |
| `drivenowwhere/state` | JSON: `vbat`, `odometer_km`, `last_trip_end`, `pending_trips` | ja |
| `drivenowwhere/trip` | JSON-Zusammenfassung einer Fahrt (siehe [firmware.md](firmware.md)) | nein |

### Discovery (Beispiel Batteriespannung)

Topic: `homeassistant/sensor/drivenowwhere/vbat/config`

```json
{
  "name": "Motorrad Batterie",
  "unique_id": "drivenowwhere_vbat",
  "state_topic": "drivenowwhere/state",
  "value_template": "{{ value_json.vbat }}",
  "unit_of_measurement": "V",
  "device_class": "voltage",
  "state_class": "measurement",
  "availability_topic": "drivenowwhere/status",
  "device": {
    "identifiers": ["drivenowwhere"],
    "name": "Motorrad Boardcomputer",
    "manufacturer": "DIY",
    "model": "ESP32-S3 Super Mini"
  }
}
```

Gleich aufgebaut: `odometer_km` (`state_class: total_increasing`), `pending_trips`, `last_trip_end` (`device_class: timestamp`).

### Statistiken aus den Fahrten

Ein Trigger auf `drivenowwhere/trip` addiert Distanz und Fahrzeit in Helfer (`input_number`) oder in `utility_meter` für Woche, Monat und Jahr.

```yaml
automation:
  - alias: "Motorrad: Fahrt verbuchen"
    trigger:
      - platform: mqtt
        topic: drivenowwhere/trip
    action:
      - service: input_number.set_value
        target:
          entity_id: input_number.motorrad_km_gesamt
        data:
          value: >
            {{ states('input_number.motorrad_km_gesamt') | float(0)
               + trigger.payload_json.distance_km }}
```

## InfluxDB

- Bucket bzw. Datenbank: `motorrad`
- Measurement: `track`
- Tags: `trip` (Dateiname)
- Felder: `lat`, `lon`, `alt`, `speed_kmh`, `heading`, `sats`, `hdop`, `vbat`, `ibat`
- Zeitstempel: `ts` aus der CSV

Upload als Line Protocol per HTTP, in Blöcken zu 500 Zeilen.

## Zugangsdaten

Einen eigenen MQTT-Benutzer und einen eigenen InfluxDB-Benutzer nur für den Boardcomputer anlegen, mit Schreibrecht nur auf `drivenowwhere/#` bzw. `motorrad`.
