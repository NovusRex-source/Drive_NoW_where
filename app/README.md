# Android-App

Begleit-App zur Blackbox, verbunden über Bluetooth LE. Kein Internet, kein Konto.

| Live | Lage | Fahrten | Einstellungen |
|---|---|---|---|
| ![Live](../docs/img/app/live.png) | ![Lage](../docs/img/app/lage.png) | ![Fahrten](../docs/img/app/fahrten.png) | ![Einstellungen](../docs/img/app/einstellungen.png) |

Die Bilder zeigen Beispieldaten.

- **Live:** Geschwindigkeit, Batterie, Fahrt, Reichweite, Temperatur, Warnungen und Zustand aller Module.
- **Lage:** künstlicher Horizont, Nullpunkt setzen, Sensorachse wählen.
- **Fahrten:** Liste der SD-Karte, Zusammenfassung, Route als GPX oder Messwerte als CSV teilen.
- **Einstellungen:** Display-Seiten, Motorrad, WLAN, Home Assistant, PIN, Neustart, SD-Karte löschen, freie Befehle.

## Installieren

Voraussetzung: Android 12 oder neuer und die aktuelle Firmware auf der Blackbox.

1. Bauen: `./gradlew assembleDebug` in diesem Ordner. Einmalig in `local.properties` den Pfad zum Android-SDK eintragen (`sdk.dir=…`).
2. Die Datei `app/build/outputs/apk/debug/app-debug.apk` auf das Handy kopieren und öffnen, oder mit USB-Debugging `adb install -r app/build/outputs/apk/debug/app-debug.apk`.
3. App öffnen, „Geräte in der Nähe“ erlauben, PIN der Blackbox eingeben (USB-Ausgabe beim Start oder Befehl `PIN`).

Die App ist nur verbunden, solange sie offen ist. Wird die Kopplung abgelehnt, die Blackbox in den Bluetooth-Einstellungen von Android entfernen und neu koppeln.

## Aufbau

| Datei | Inhalt |
|---|---|
| `Protocol.kt` | Antworten lesen, CSV auswerten, GPX schreiben (mit Unit-Tests) |
| `Blackbox.kt` | Bluetooth: suchen, koppeln, Befehl senden |
| `AppModel.kt` | Zustand, Abfrage, Aktionen |
| `Ui.kt` | Oberfläche (Jetpack Compose) |

Tests: `./gradlew testDebugUnitTest`. Sie zeichnen auch alle Seiten nach `app/build/bilder/`.
