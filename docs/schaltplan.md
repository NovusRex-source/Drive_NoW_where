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
        DISP["Display OLED (Ausbau)"]
        IMU["GY-521 IMU (Ausbau)"]
        TEMP["DS18B20 (Ausbau)"]
        RPM["PC817 Drehzahl (Ausbau)"]
    end

    PD["Lademodul SW3518S (Ausbau)<br/>USB-C + USB-A"]

    BAT --- FB --- KEY
    KEY --> F5 --> S1 --> D1 -->|"+12V_PROT"| INA -->|"VBAT_MEAS"| BUCK -->|"+5V_BUCK"| D6["D6 1N5817"] -->|"+5V"| ESP
    D6 --- C5
    S1 -->|"D5 TSF20H150C"| PD
    INA <-->|"I2C GPIO8/9, ALERT GPIO1"| ESP
    ESP -->|"+3V3"| GPS
    ESP -->|"+3V3"| SD
    ESP -->|"+3V3"| INA
    ESP <-->|"UART1 GPIO5/6"| GPS
    ESP <-->|"SPI GPIO10–13"| SD
    ESP <-->|"I2C GPIO8/9"| DISP
    ESP <-->|"I2C GPIO8/9"| IMU
    TEMP -->|"1-Wire GPIO7"| ESP
    RPM -->|"GPIO4"| ESP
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
 LM2596 OUT+ (5,1 V) ──►|──────●── ESP 5V-Pin (ca. 4,7 V)
                        D6     │
                      1N5817   │
                            [C5 470 µF]  optional
                               │
 LM2596 OUT− ──────────────────●── ESP GND
```

- **LM2596 auf 5,1 V einstellen**, bevor der ESP angeschlossen wird.
- **D6** (1N5817, 1 A Schottky, Ring Richtung ESP) verhindert, dass USB rückwärts in den LM2596 speist. Er kostet ca. 0,3–0,45 V, der 3,3-V-Regler des ESP hat trotzdem genug Reserve. Als D1 passt die 1N5817 nicht, weil sie nur 20 V sperrt.
- C5 nur einbauen, wenn der ESP beim Senden über WLAN neu startet. Der LM2596 hat schon 220 µF am Ausgang.
- Konfiguration über BLE, Firmware-Updates per WLAN (OTA). **Den USB-C des ESP nur bei abgezogenem Zündschlüssel anstecken.** D6 schützt nur den LM2596. Ohne Diode auf dem Super Mini kann der LM2596 weiterhin in den USB-Port des Laptops speisen. Das ist noch nicht gemessen, die Regel bleibt deshalb.

## 5. ESP32-S3 Super Mini: Anschlüsse

| ESP-Pin | Netz | Gegenstelle | Hinweis |
|---|---|---|---|
| 5V | `+5V` | D6 Kathode, C5 | |
| GND | `GND` | LM2596 OUT−, alle Module | |
| 3V3 | `+3V3` | GPS, SD, INA226, GY-521, Display, DS18B20, R2 | Bordregler des Super Mini |
| GPIO1 | `INA_ALERT` | INA226 ALER | Interrupt, interner Pullup |
| GPIO4 | `RPM` | PC817 Pin 4, R2 | Ausbau E3, aktiv low |
| GPIO5 | `GPS_TX` | GPS TX | UART1 RX |
| GPIO6 | `GPS_RX` | GPS RX | UART1 TX |
| GPIO7 | `TEMP` | Klemme DS18B20 D | Ausbau E4, Pullup 5,1 kΩ auf der Klemmenplatine |
| GPIO8 | `I2C_SDA` | INA226, GY-521, Display | Pullup auf INA226-Modul |
| GPIO9 | `I2C_SCL` | INA226, GY-521, Display | Pullup auf INA226-Modul |
| GPIO10 | `SD_CS` | SD CS | |
| GPIO11 | `SD_MOSI` | SD MOSI | |
| GPIO12 | `SD_SCK` | SD CLK (= SCK) | |
| GPIO13 | `SD_MISO` | SD MISO | |

GPIO2 ist für die zwei Tasten am Display vorgesehen (Spannungsteiler, siehe [erweiterungen.md](erweiterungen.md#e6-display)). Frei für später: GPIO43 und GPIO44. Frei lassen: GPIO0, GPIO3, GPIO45, GPIO46 (Strapping-Pins) und GPIO48 (RGB-LED).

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

## 7. Ausbau Stufe 1

Beschreibung der Erweiterungen: [erweiterungen.md](erweiterungen.md). Bauteile und Adern: [verkabelung.md](verkabelung.md#blackbox-innen).

### Laden (SW3518S)

`+12V_S1` → D5 → SW3518S IN+, IN− an den Masse-Stern (siehe Abschnitt 6). Der Ladestrom läuft nicht über den INA226 und erscheint deshalb nicht in dessen Messwert.

### I2C: GY-521 und Display

```
 +3V3 ────●── GY-521 VCC ────●── OLED VCC
 GND  ────●── GY-521 GND ────●── OLED GND
 GPIO8 ───●── GY-521 SDA ────●── OLED SDA
 GPIO9 ───●── GY-521 SCL ────●── OLED SCL
```

- Adressen: INA226 0x40, GY-521 0x68 (AD0 offen), OLED 0x3C.
- Das OLED hat 4 Pins (I2C) in der Reihenfolge GND, VDD, SCK, SDA, es muss nichts umgelötet werden. Der Takt heisst am Modul SCK und gehört an SCL (GPIO9). An J3 ist die Reihenfolge VCC, GND, SDA, SCL: beide Paare im Kabel kreuzen. Der Controller muss ein SH1106 sein.

### Temperatur (DS18B20)

Klemmenplatine: G an GND, V an `+3V3`, D an GPIO7. Der Pullup zwischen D und V (5,1 kΩ, Aufdruck 512) sitzt schon auf der Platine.

### Drehzahl (PC817)

```
 Gelb 1 ──[R1]───────●── 1 ┌───────┐ 4 ──●── GPIO4
                     │     │ PC817 │     │
                 D7 ─┴─    │       │   [R2 10 kΩ]
              1N914  ▲     │       │     │
                     │     │       │    +3V3
 Gelb 2 ─────────────●── 2 └───────┘ 3 ───── GND
```

- **D7** liegt antiparallel zur LED (Kathode/Ring an Pin 1) und begrenzt negative Spannungen. Die LED verträgt nur 6 V in Sperrrichtung.
- **Signalquelle (geplant):** die beiden gelben Statoradern zwischen Lichtmaschine und Regler RR163. Begründung in [erweiterungen.md](erweiterungen.md#e3-drehzahl).
- **R1:** 1 kΩ gilt nur für ein 12-V-Signal. Für die gelben Adern zuerst die Wechselspannung messen, Richtwert 4,7 kΩ / 1 W.
- **Nie an Orange (Zündspule) oder Rot/Grün (Stator zur Zündbox)**, dort treten mehrere hundert Volt auf.
- Der Ausgang funktioniert ohne Signal gefahrlos, die Firmware wertet ihn erst mit `SET rpm_ppr=N` aus.

## 8. Netzliste

| Netz | Verbindet |
|---|---|
| `+12V_BAT` | Batterie +, Sicherung 15 A (Zuleitung) |
| `+12V_FB` | Sicherung 15 A (Zuleitung), Sicherungskasten, Bordnetz (Bestand), XT60-Sicherung 15 A |
| `KEY` | Zündschloss „Schlüssel steckt“, Hupe, Bremslicht, Inline 5 A |
| `+12V_IN` | Inline 5 A, Ader 1, S1 |
| `+12V_S1` | S1, D1 Anode, D5 Anode |
| `+12V_PROT` | D1 Kathode, INA226 IN+ |
| `VBAT_MEAS` | INA226 IN−/VBUS, LM2596 IN+ |
| `+5V_BUCK` | LM2596 OUT+, D6 Anode |
| `+5V` | D6 Kathode, C5, ESP 5V |
| `+3V3` | ESP 3V3, GPS VCC, SD VCC, INA226 VCC, GY-521 VCC, OLED VCC, DS18B20 V, R2 |
| `INA_ALERT` | INA226 ALER, ESP GPIO1 |
| `I2C_SDA` / `I2C_SCL` | INA226, GY-521, OLED, ESP GPIO8 / GPIO9 |
| `RPM` | PC817 Pin 4, R2, ESP GPIO4 |
| `RPM_IN` | R1, PC817 Pin 1, D7 Kathode |
| `RPM_GND` | zweite gelbe Statorader, PC817 Pin 2, D7 Anode |
| `TEMP` | Klemme DS18B20 D, ESP GPIO7 |
| `+12V_USB` | D5 Kathode, SW3518S IN+ |
| `GND` | Batterie −, Masseschiene, Ader 2, INA226 GND, LM2596 IN−/OUT−, C5, SW3518S IN−, PC817 Pin 3, alle Module |

## 9. Später

Für eine Platine wird der Schaltplan nach KiCad übertragen (`hardware/kicad/`). Bis dahin ist dieses Dokument die Referenz.
