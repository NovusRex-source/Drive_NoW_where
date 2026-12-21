# Schaltplan

Der Schaltplan ist in Teilschaltungen aufgeteilt. Die Netznamen (z. B. `+12V_PROT`) verbinden die Teile untereinander. Eine vollständige Netzliste steht am Ende.

## 1. Blockschaltbild

```mermaid
flowchart TB
    subgraph BORDNETZ["Bordnetz"]
        BAT["Batterie +12 V"]
        IGN["Zündungsplus"]
        GND0["Masse"]
    end

    subgraph POWER["Versorgung Boardcomputer"]
        F1["Inline-Sicherung 2 A"]
        TVS["TVS 1.5KE24A"]
        D1["Verpolschutz SS54"]
        LATCH["Power-Latch<br/>Q1 BC547, Q2 IRF9540N"]
        BUCK["LM2596HVS → 5,1 V"]
        C5["470 µF / 10 V"]
    end

    subgraph LOGIC["Logik"]
        ESP["ESP32-S3 Super Mini"]
        GPS["GPS G10A-F30"]
        SD["microSD 3,3 V"]
        DISP["Display I2C (optional)"]
        BTN["Taster"]
    end

    subgraph SENSE["Messung"]
        INA["INA226<br/>Spannung + Strom"]
        IDIV["Teiler 47k/10k<br/>IGN"]
    end

    BAT --> F1 --> TVS --> D1 -->|"+12V_PROT"| LATCH
    LATCH -->|"VBAT_SW"| INA -->|"VBAT_MEAS"| BUCK -->|"+5V"| ESP
    BUCK --- C5
    INA <-->|"I2C GPIO8/9, ALERT GPIO1"| ESP
    IGN --> IDIV -->|"GPIO2"| ESP
    IGN -->|"IGN_ON"| LATCH
    ESP -->|"GPIO7 PWR_HOLD"| LATCH
    ESP -->|"+3V3"| GPS
    ESP -->|"+3V3"| SD
    ESP <-->|"UART1 GPIO5/6"| GPS
    ESP <-->|"SPI GPIO10–13"| SD
    ESP <-->|"I2C GPIO8/9"| DISP
    ESP -->|"+3V3"| INA
    BTN -->|"GPIO4"| ESP
```

## 2. Eingangsschutz und Power-Latch

Die Zündung schaltet den Boardcomputer ein. Danach hält der ESP den Strom selbst über `PWR_HOLD` (GPIO7). Ist der Upload fertig (oder nach 10 min Timeout), setzt der ESP `PWR_HOLD` auf LOW und schaltet sich damit komplett ab. Im ausgeschalteten Zustand fließt nur der Leckstrom von TVS und MOSFET (wenige µA).

```
 Batterie +12V (Dauerplus)
     │
   [F1 2A]  Inline-Flachsicherung, nah an der Batterie
     │
   [S1]     Wippschalter KCD11 (Hauptschalter, im Gehäuse)
     │
     ├──────────────┐
     │              │
     │           ┌──┴──┐
     │           │ TVS │ 1.5KE24A, Kathode (Ring) nach oben
     │           └──┬──┘
     │              │
     │             GND
     │
    ─▼─  D1 SS54 (Anode oben, Kathode unten)
    ─┬─
     │
     ●────────────────────────────────── +12V_PROT
     │
     ├─────────────┬──────────┐
     │             │          │
   [R1 100k]    [ZD1 15V]     │ S
     │          (Kathode      │
     │           an S)     ┌──┴──┐
     ●─────────────┴───────┤G Q2 │ IRF9540N (P-MOSFET)
     │                     └──┬──┘
   [R2 10k]                   │ D
     │                        ●───────────────── VBAT_SW
     │ C                      │
   ┌─┴─┐                      ▼  zum LM2596 IN+ und zum Spannungsteiler
   │Q1 │ BC547 (NPN)
   └─┬─┘
     │ E        B
     │          │
    GND         ●───────────────────┬──────────────────┐
                │                   │                  │
             [R5 100k]          [R3 47k]           [R4 10k]
                │                   │                  │
               GND               ─┴─ D2 1N4148      ─┴─ D3 1N4148
                                 ─▲─                ─▲─
                                    │                  │
                                 IGN_ON             PWR_HOLD
                              (Zündungsplus)        (ESP GPIO7)
```

`IGN_ON` kommt vom geschalteten Ausgang des Zündschlosses, nicht von Zündspule oder Zündmodul.

Funktion:
- Zündung an: Strom über D2 und R3 in die Basis von Q1. Q1 zieht das Gate von Q2 über R2 nach unten, und Q2 leitet.
- Der ESP startet und setzt GPIO7 auf HIGH. Jetzt hält der ESP Q1 über D3 und R4 selbst an.
- Zündung aus: Q2 bleibt an, solange GPIO7 HIGH ist.
- GPIO7 LOW: Q1 sperrt, R1 zieht das Gate auf Source, Q2 sperrt und alles ist aus.
- ZD1 begrenzt die Gate-Source-Spannung von Q2 auf 15 V (Vgs max. ±20 V).
- R5 hält Q1 sicher aus, solange GPIO7 beim Booten noch offen ist.

## 3. Spannungs- und Strommessung (INA226)

Das INA226-Modul (rot, Shunt 10 mΩ „R010“, Schraubklemme) misst die Spannung an `VBAT_SW` und den Strom des Boardcomputers. Es ersetzt den ADC-Spannungsteiler. Es sitzt hinter dem Latch und ist im ausgeschalteten Zustand stromlos.

```
 VBAT_SW ──► Klemme IN+ ──[Shunt 10 mΩ]── Klemme IN− ──► VBAT_MEAS ──► LM2596 IN+
                                              │
                                     Klemme VBUS (an IN− gebrückt, falls getrennt)
 GND ──────► Klemme GND

 Stiftleiste:  VCC ── +3V3     GND ── GND
               SDA ── GPIO8    SCL ── GPIO9    ALER ── GPIO1
```

- Die Belegung der Schraubklemme steht auf der Platinenunterseite oder neben der Klemme. Vor dem Anschluss prüfen.
- I2C-Adresse 0x40 (A0 und A1 offen bzw. GND). Pullups (10k) sind auf dem Modul.
- Messbereich: Bus bis 36 V, Strom bis 8,2 A (81,92 mV am 10-mΩ-Shunt), Auflösung 0,25 mA.
- Der Wert liegt um den Spannungsfall von D1 (ca. 0,3–0,5 V) unter der Batteriespannung und wird in der Firmware korrigiert.
- `ALER` meldet Unterspannung per Interrupt an GPIO1 (Open Drain, interner Pullup).

## 3a. Zündungserkennung

47k/10k teilt durch 5,7: 16 V ergeben 2,8 V am Pin.

```
 IGN_ON (Zündungsplus)
     │
  [R8 47k]
     │
     ●──────────── GPIO2
     │      │      │
  [R9 10k] [C2   [ZD3 3V3]
     │     100n]   │
    GND     │     GND
           GND
```

## 4. ESP32-S3 Super Mini: Anschlüsse

| ESP-Pin | Netz | Gegenstelle | Hinweis |
|---|---|---|---|
| 5V | `+5V` | LM2596 OUT+ | 470 µF / 10 V direkt am Pin |
| GND | `GND` | LM2596 OUT−, alle Module | |
| 3V3 | `+3V3` | GPS VCC, SD VCC, INA226 VCC | Bordregler des Super Mini |
| GPIO1 | `INA_ALERT` | INA226 ALER | Interrupt, interner Pullup |
| GPIO2 | `IGN_SENSE` | Teiler R8/R9 | HIGH = Zündung an |
| GPIO4 | `BTN` | Taster gegen GND | interner Pullup |
| GPIO5 | `GPS_TX` | GPS TX | UART1 RX |
| GPIO6 | `GPS_RX` | GPS RX | UART1 TX |
| GPIO7 | `PWR_HOLD` | D3/R4 zum Latch | HIGH = an bleiben |
| GPIO8 | `I2C_SDA` | INA226, Display, Sensoren | Pullup auf INA226-Modul |
| GPIO9 | `I2C_SCL` | INA226, Display, Sensoren | Pullup auf INA226-Modul |
| GPIO10 | `SD_CS` | SD CS | |
| GPIO11 | `SD_MOSI` | SD MOSI | |
| GPIO12 | `SD_SCK` | SD SCK | |
| GPIO13 | `SD_MISO` | SD MISO | |

Frei lassen: GPIO0, GPIO3, GPIO45, GPIO46 (Strapping-Pins) und GPIO48 (RGB-LED).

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

## 5. Laden: USB-C und XT60

```
 Batterie +12V ──[Hauptsicherung 20A]──► Relais 30/87 ──► Sicherungskasten (Eingang)
                                          │                    │
 Zündungsplus ──────────────────────────► Relais 86            ├─ F2 5A ──► USB-C-PD-Modul (Blackbox)
 GND ───────────────────────────────────► Relais 85            └─ F3–F6 frei

 Batterie +12V ──[Inline 10A]── 12 AWG ───► XT60E-F (Buchse am Motorrad) +
 Batterie  GND ──────────────── 12 AWG ───► XT60E-F                       −
```

- Der Sicherungskasten hat einen gemeinsamen Plus-Eingang (Gewindebolzen +), sechs abgesicherte Ausgänge und eine Masseschiene mit sechs Anschlüssen (Gewindebolzen −). Die Masse der Verbraucher kommt an die Masseschiene, der Bolzen − mit 2,5 mm² an Batterie −.
- Der Sicherungskasten hängt hinter dem Zündungsrelais. Der Boardcomputer bekommt deshalb **eigenen Dauerplus** mit Inline-Sicherung 2 A. Sonst könnte er nach Zündung aus nicht mehr hochladen.
- Der XT60-Ladeport geht direkt an die Batterie, mit eigener 10A-Sicherung und nicht über das Relais.
- Am Motorrad sitzt die **Buchse (XT60E-F)**, das Ladekabel hat den Stecker (XT60E-M).
- Die Buchse sitzt im XT60-Halter auf der Montageplatte. Die Leitung geht direkt zur Batterie und ist elektrisch nicht mit dem Boardcomputer verbunden.
- Leitungsfarben und Querschnitte: siehe [verkabelung.md](verkabelung.md).

## 6. Netzliste

| Netz | Verbindet |
|---|---|
| `+12V_BAT` | Batterie +, F1, Hauptsicherung, Relais 30, XT60-Sicherung |
| `+12V_F1` | F1, S1 |
| `+12V_S1` | S1, TVS Kathode, D1 Anode |
| `+12V_PROT` | D1 Kathode, Q2 Source, R1, ZD1 Kathode |
| `Q2_GATE` | Q2 Gate, R1, R2, ZD1 Anode |
| `Q1_C` | Q1 Collector, R2 |
| `Q1_B` | Q1 Basis, R3, R4, R5 |
| `IGN_ON` | Zündungsplus, D2 Anode, R8, Relais 86 |
| `PWR_HOLD` | ESP GPIO7, D3 Anode |
| `VBAT_SW` | Q2 Drain, INA226 IN+ |
| `VBAT_MEAS` | INA226 IN−/VBUS, LM2596 IN+ |
| `INA_ALERT` | INA226 ALER, ESP GPIO1 |
| `I2C_SDA` / `I2C_SCL` | INA226, ESP GPIO8 / GPIO9 |
| `IGN_SENSE` | R8, R9, C2, ZD3, ESP GPIO2 |
| `+5V` | LM2596 OUT+, ESP 5V, C5 |
| `+3V3` | ESP 3V3, GPS VCC, SD VCC, INA226 VCC |
| `GND` | Batterie −, TVS Anode, Q1 Emitter, R5, R9, C2, ZD3, INA226 GND, LM2596 IN−/OUT−, alle Module |

## 7. Später

Für eine Platine wird der Schaltplan nach KiCad übertragen (`hardware/kicad/`). Bis dahin ist dieses Dokument die Referenz.
