# Schaltplan

Der Boardcomputer läuft, solange der Zündschlüssel steckt. Er bekommt seinen Strom vom Ausgang „Schlüssel steckt“ des Zündschlosses, an dem auch Hupe und Bremslicht hängen. Schlüssel abgezogen heisst: Blackbox aus, kein Ruhestrom. Der Schlüssel ist der Unterbrecher, ein Relais gibt es nicht.

Die Netznamen (z. B. `+12V_PROT`) verbinden die Teilschaltungen. Eine vollständige Netzliste steht am Ende.

## 1. Blockschaltbild

```mermaid
flowchart TB
    subgraph BORDNETZ["Bordnetz"]
        BAT["Batterie +12 V"]
        FB["Sicherungskasten (Bestand)<br/>Zündung, Licht, Hupe"]
        KEY["Zündschloss<br/>Schlüssel steckt"]
    end

    subgraph POWER["Versorgung Blackbox"]
        S1["S1 KCD11"]
        F5["Inline 5 A"]
        D1["Verpolschutz 1N4007"]
        INA["INA226<br/>Spannung + Strom"]
        BUCK["LM2596HVS → 5,1 V"]
        C5["470 µF / 10 V (optional)"]
    end

    subgraph LOGIC["Logik"]
        ESP["ESP32-S3 Super Mini"]
        GPS["GPS G10A-F30"]
        SD["microSD 3,3 V"]
        DISP["Display I2C (optional)"]
    end

    PD["USB-C-PD-Modul (optional)"]

    BAT --- FB --- KEY
    KEY --> F5 --> S1 --> D1 -->|"+12V_PROT"| INA -->|"VBAT_MEAS"| BUCK -->|"+5V"| ESP
    BUCK --- C5
    S1 -->|"D5 TSF20H150C"| PD
    INA <-->|"I2C GPIO8/9, ALERT GPIO1"| ESP
    ESP -->|"+3V3"| GPS
    ESP -->|"+3V3"| SD
    ESP -->|"+3V3"| INA
    ESP <-->|"UART1 GPIO5/6"| GPS
    ESP <-->|"SPI GPIO10–13"| SD
    ESP <-->|"I2C GPIO8/9"| DISP
```

## 2. Verpolschutz

D1 und C6 sitzen auf einer kleinen Lochrasterplatine (20 × 30 mm), die auch als Masse-Stern dient. Eine zweite Lochrasterplatine (20 × 50 mm) verteilt Versorgung und Masse an die Module.

```
 Zündschloss „Schlüssel steckt“ ── Inline 5 A
     │
   [S1]     Wippschalter KCD11 (Hauptschalter, Rückwand Blackbox)
     │
    ─▼─  D1 1N4007 (Anode oben, Kathode/Ring unten)
    ─┬─
     │
     ●───────────────●────────────────── +12V_PROT  ──► INA226 IN+
                     │
                  [C6 0,22 µF]
                     │
                    GND
```

- **D1** sperrt bei Verpolung. Jede Gleichrichterdiode ab 1 A passt: SS54, 1N5819, 1N5822 oder 1N4007.
- **C6** (0,22 µF, Folie) liegt parallel zur Versorgung zwischen `+12V_PROT` und GND, nicht parallel zu D1. Er dämpft kurze, schnelle Spitzen. Langsame Schwankungen und Einbrüche beim Anlassen fängt er nicht ab, dafür ist er zu klein. Die puffern die Elkos auf dem LM2596-Modul (100 µF am Eingang, 220 µF am Ausgang).
- Eine TVS-Diode gegen Spannungsspitzen ist nicht vorgesehen. Die Lichtmaschine des Umrüstsatzes hat einen modernen Regler, und die Batterie puffert. Der LM2596HVS verträgt bis 60 V, der INA226 bis 36 V. Wird nachgerüstet: 1.5KE24A zwischen `+12V_S1` und GND, Ring an `+12V_S1`.

## 3. Spannungs- und Strommessung (INA226)

```
 +12V_PROT ──► Klemme IN+ ──[Shunt 10 mΩ]── Klemme IN− ──► VBAT_MEAS ──► LM2596 IN+
                                              │
                                     Klemme VBUS (an IN− gebrückt, falls getrennt)
 GND ──────► Klemme GND

 Stiftleiste:  VCC ── +3V3     GND ── GND
               SDA ── GPIO8    SCL ── GPIO9    ALER ── GPIO1
```

- Die Belegung der Schraubklemme steht auf der Platinenunterseite oder neben der Klemme. Vor dem Anschluss prüfen.
- I2C-Adresse 0x40 (A0 und A1 offen bzw. GND). Pullups (10k) sind auf dem Modul.
- Messbereich: Bus bis 36 V, Strom bis 8,2 A, Auflösung 0,25 mA.
- Der Wert liegt um den Spannungsfall von D1 (1N4007: ca. 0,7–0,9 V) unter der Batteriespannung und wird in der Firmware korrigiert.
- `ALER` meldet Unterspannung per Interrupt an GPIO1.

## 4. 5V-Versorgung des ESP

```
 LM2596 OUT+ (5,1 V) ──────────●── ESP 5V-Pin
                               │
                            [C5 470 µF]  optional
                               │
 LM2596 OUT− ──────────────────●── ESP GND
```

- **LM2596 auf 5,1 V einstellen**, bevor der ESP angeschlossen wird.
- C5 nur einbauen, wenn der ESP beim Senden über WLAN neu startet. Der LM2596 hat schon 220 µF am Ausgang.
- Konfiguration über BLE, Firmware-Updates per WLAN (OTA). **Den USB-C des ESP nur bei abgezogenem Zündschlüssel anstecken.** Sonst arbeiten LM2596 und USB gegeneinander, weil der Super Mini am 5V-Pin keine Diode hat.

## 5. ESP32-S3 Super Mini: Anschlüsse

| ESP-Pin | Netz | Gegenstelle | Hinweis |
|---|---|---|---|
| 5V | `+5V` | LM2596 OUT+, C5 | |
| GND | `GND` | LM2596 OUT−, alle Module | |
| 3V3 | `+3V3` | GPS VCC, SD VCC, INA226 VCC | Bordregler des Super Mini |
| GPIO1 | `INA_ALERT` | INA226 ALER | Interrupt, interner Pullup |
| GPIO5 | `GPS_TX` | GPS TX | UART1 RX |
| GPIO6 | `GPS_RX` | GPS RX | UART1 TX |
| GPIO8 | `I2C_SDA` | INA226, Display, Sensoren | Pullup auf INA226-Modul |
| GPIO9 | `I2C_SCL` | INA226, Display, Sensoren | Pullup auf INA226-Modul |
| GPIO10 | `SD_CS` | SD CS | |
| GPIO11 | `SD_MOSI` | SD MOSI | |
| GPIO12 | `SD_SCK` | SD SCK | |
| GPIO13 | `SD_MISO` | SD MISO | |

Frei für später: GPIO2, GPIO4, GPIO7 (z. B. Taster, Drehzahl). Frei lassen: GPIO0, GPIO3, GPIO45, GPIO46 (Strapping-Pins) und GPIO48 (RGB-LED).

### GPS G10A-F30, 6-pol. JST 1,25 mm

Aufdruck auf der Platine (Pin 1 mit Pfeil): `P V T R G E`.

| Pin | Aufdruck | Bedeutung | Anschluss |
|---|---|---|---|
| 1 | P | PPS (Sekundenimpuls) | offen (später für genaue Zeit) |
| 2 | V | VCC 3,3–5 V | `+3V3` |
| 3 | T | TX des Moduls | GPIO5 |
| 4 | R | RX des Moduls | GPIO6 |
| 5 | G | GND | GND |
| 6 | E | vermutlich Enable | offen, vor Verwendung durchmessen |

Die Platine hat zwei LEDs: „Power“ und „PPS“ (blinkt bei Fix).

## 6. Bordnetz, USB-C und XT60

```
 Batterie +12V ──[15A]── Bordnetz (Bestand: Sicherungskasten) ─────────── Zündschloss
                                                                              │
                                     Schlüssel steckt (Hupe, Bremslicht) ◄────┤
                                              │                               ├─ links:  + Standlicht, Rücklicht
                                              │                               └─ rechts: + Scheinwerfer, Rücklicht
                                              └──[Inline 5A]── Ader 1 ──► Blackbox Plus ── S1 ─┬─ D1 ──► Boardcomputer
                                                                                               └─ D5 ──► USB-C-PD-Modul (optional)
 Blackbox Masse ── Ader 2 ──► Masseschiene Sicherungskasten

 Batterie +12V ──[15A]── Sicherungskasten ──[15A]── 12 AWG ───► XT60E-F +
 Batterie  GND ──────────────────────────────────── 12 AWG ───► XT60E-F −
```

- Das Zündschloss sitzt im Scheinwerfer. Ab „Schlüssel steckt“ haben Hupe und Bremslicht Strom, in den Stellungen links und rechts kommt das Licht dazu. Die Blackbox hängt an „Schlüssel steckt“ und läuft deshalb in allen drei Stellungen.
- Der Sicherungskasten ist der bestehende Verteiler des Motorrads (Zündung, Licht, Hupe). Die Blackbox hängt nicht an ihm, nur ihre Masse geht an seine Masseschiene.
- **Abgriff:** an der Leitung „Schlüssel steckt“ des Zündschlosses (oder an der Hupen-/Bremslicht-Zuleitung davor), mit eigener Inline-Sicherung 5 A direkt am Abgriff.
- **Belastung des Zündschlosses:** Blackbox ca. 0,3 A, mit Handyladen ca. 2,8 A zusätzlich zu Hupe und Bremslicht. Werden die alten Kontakte warm, das PD-Modul über ein kleines Relais schalten.
- **D5 TSF20H150C** (Doppel-Schottky, eine Anode + gemeinsame Kathode in der Mitte) schützt das PD-Modul bei Verpolung. D1 (1N4007, 1 A) wäre für den Ladestrom zu schwach.
- In der Plusleitung von der Batterie zum Sicherungskasten sitzt eine 15A-Sicherung, nah an der Batterie. Sie trägt alle Verbraucher zusammen.
- Der XT60-Ladeport hängt am Sicherungskasten, mit eigenem 15A-Steckplatz. Beide Sicherungen liegen in Reihe und sind gleich gross: Bei einem Kurzschluss am XT60 kann auch die in der Zuleitung auslösen, dann ist das ganze Bordnetz stromlos. Die Buchse sitzt im XT60-Halter auf der Montageplatte.
- Leitungsfarben und Querschnitte: siehe [verkabelung.md](verkabelung.md).

## 7. Netzliste

| Netz | Verbindet |
|---|---|
| `+12V_BAT` | Batterie +, Sicherung 15 A (Zuleitung) |
| `+12V_FB` | Sicherung 15 A (Zuleitung), Sicherungskasten, Bordnetz (Bestand), XT60-Sicherung 15 A |
| `KEY` | Zündschloss „Schlüssel steckt“, Hupe, Bremslicht, Inline 5 A |
| `+12V_IN` | Inline 5 A, Ader 1, S1 |
| `+12V_S1` | S1, D1 Anode, D5 Anode |
| `+12V_PROT` | D1 Kathode, INA226 IN+ |
| `VBAT_MEAS` | INA226 IN−/VBUS, LM2596 IN+ |
| `+5V` | LM2596 OUT+, C5, ESP 5V |
| `+3V3` | ESP 3V3, GPS VCC, SD VCC, INA226 VCC |
| `INA_ALERT` | INA226 ALER, ESP GPIO1 |
| `I2C_SDA` / `I2C_SCL` | INA226, ESP GPIO8 / GPIO9 |
| `+12V_USB` | D5 Kathode, USB-C-PD-Modul IN+ |
| `GND` | Batterie −, Masseschiene, Ader 2, INA226 GND, LM2596 IN−/OUT−, C5, alle Module |

## 8. Später

Für eine Platine wird der Schaltplan nach KiCad übertragen (`hardware/kicad/`). Bis dahin ist dieses Dokument die Referenz.
