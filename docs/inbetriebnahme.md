# Aufbau und Inbetriebnahme

## 1. Breadboard (Strom vom PC über USB-C)

1. ESP32-S3 flashen, Blink-Test.
2. GPS an UART1 (GPIO5/6), Versorgung 3V3. NMEA mit 38400 Baud im Seriellen Monitor prüfen.
3. GPS-Konfiguration aus [firmware.md](firmware.md) testen. Fix im Freien abwarten (Kaltstart ca. 23 s).
4. SD-Leser an SPI (GPIO10–13), Testdatei schreiben.
5. CSV-Logging einer Testfahrt (Laptop oder Powerbank).

## 2. BLE

1. GATT-Service anlegen.
2. Mit nRF Connect verbinden und das Live-Paket prüfen.

## 3. Stromversorgung (Labornetzteil oder CH224K auf 12 V)

**Den LM2596 zuerst ohne Last auf 5,4 V einstellen.** Erst danach den ESP anschließen. Ab Werk liegt am Ausgang oft fast die volle Eingangsspannung an.

1. Eingangsschutz aufbauen: S1, TVS, D1. Verpolung mit Strombegrenzung testen: Es darf kein Strom zum LM2596 fliessen.
2. INA226 und LM2596 anschliessen. Am LM2596-Ausgang 5,4 V prüfen, nach D4 ca. 5,1 V.
3. ESP mit D4 und C5 anschliessen. Spannung an, ESP startet.
4. USB-C am ESP zusätzlich anstecken: Es darf kein Strom vom Bordnetz in den PC fliessen (USB-Spannung am PC-Ende messen).
5. Harte Abschaltung testen: Während des Loggens Spannung wegnehmen. Nach dem Neustart muss die Fahrt vollständig bis auf die letzten Sekunden in der CSV stehen.
6. INA226 prüfen. Spannung bei 11, 12, 13, 14 und 15 V mit dem Multimeter vergleichen. `U_D1` in der Firmware eintragen. Strom mit einem Multimeter in Reihe gegenprüfen.
7. Mit 20 V (CH224K) Überspannung testen. Die Messung muss sauber bleiben, der ESP darf nicht neu starten.

## 4. Upload

1. Mosquitto-, InfluxDB- und Grafana-Add-on in Home Assistant einrichten.
2. Eigene Benutzer für den Boardcomputer anlegen.
3. Upload einer Test-Fahrt von der SD-Karte. Prüfen, dass die Dateien nach `/uploaded/` verschoben werden.
4. Abbruch testen: WLAN während des Uploads trennen. Die Dateien müssen in `/trips/` bleiben.

## 5. Einbau am Motorrad

**Vor allen Arbeiten den Minuspol der Batterie abklemmen.**

1. Hauptsicherung 20 A und Relais für den Sicherungskasten setzen. Relais-Spule an den Ausgang des Zündschlosses.
2. Blackbox an F1 (5 A) des Sicherungskastens.
3. XT60E-F-Ladeport mit Inline-Sicherung 10 A direkt an der Batterie, 1,5 mm².
4. Montageplatte mit Blackbox, Sicherungskasten und XT60-Halter montieren. Verkabelung nach [verkabelung.md](verkabelung.md).
   USB-Plus für das PD-Modul kommt von F2.
5. Gehäuse fern von Motor und Auspuff montieren. Platine mit Schaumstoff gegen Vibration lagern.
6. GPS-Antenne mit freier Sicht nach oben, kein Metall darüber.
7. Masse direkt an der Batterie oder einem sauberen Massepunkt.
8. Stecker zusätzlich sichern, Platine mit Schutzlack überziehen, XT60 mit Schutzkappe und Kontaktfett.
9. Minuspol wieder anklemmen, Ruhestrom an der Batterie messen.
10. Störtest bei laufendem Motor: Der ESP darf nicht neu starten, das GPS muss den Fix halten, die Spannungsmessung muss ruhig bleiben. Sonst Entstörstecker, Ferrit und Leitungsführung prüfen.
11. Ladebilanz prüfen: Spannung bei Fahrt mit Licht und USB-Last messen. Sie muss über 13,2 V bleiben.

## 6. Erweiterungen

- Display 1,3" OLED an I2C (GPIO8/9)
- IMU für Schräglage (z. B. ICM-42688 oder MPU6050) an I2C
- Temperatur und Luftfeuchte (BME280) an I2C
- Drehzahl über das Geber-Signal der elektronischen Zündung (Optokoppler an einen freien GPIO). Nicht an der Primärseite der Zündspule abgreifen: Dort treten Spitzen von mehreren hundert Volt auf.
