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
        VDIV["Teiler 47k/10k<br/>VBAT_SW"]
        IDIV["Teiler 47k/10k<br/>IGN"]
    end

    BAT --> F1 --> TVS --> D1 -->|"+12V_PROT"| LATCH
    LATCH -->|"VBAT_SW"| BUCK -->|"+5V"| ESP
    BUCK --- C5
    LATCH --> VDIV -->|"GPIO1"| ESP
    IGN --> IDIV -->|"GPIO2"| ESP
    IGN -->|"IGN_ON"| LATCH
    ESP -->|"GPIO7 PWR_HOLD"| LATCH
    ESP -->|"+3V3"| GPS
    ESP -->|"+3V3"| SD
    ESP <-->|"UART1 GPIO5/6"| GPS
    ESP <-->|"SPI GPIO10–13"| SD
    ESP <-->|"I2C GPIO8/9"| DISP
    BTN -->|"GPIO4"| ESP
```

## 2. Eingangsschutz und Power-Latch

Die Zündung schaltet den Boardcomputer ein. Danach hält der ESP den Strom selbst über `PWR_HOLD` (GPIO7). Ist der Upload fertig (oder nach 10 min Timeout), setzt der ESP `PWR_HOLD` auf LOW und schaltet sich damit komplett ab. Im ausgeschalteten Zustand fließt nur der Leckstrom von TVS und MOSFET (wenige µA).

```
 Batterie +12V (Dauerplus)
     │
   [F1 2A]  Inline-Flachsicherung, nah an der Batterie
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

## 3. Spannungsmessung und Zündungserkennung

Beide Teiler sind gleich aufgebaut. 47k/10k teilt durch 5,7: 16 V ergeben 2,8 V am ADC. Der Batterieteiler hängt an `VBAT_SW` (hinter dem Latch), damit er im ausgeschalteten Zustand keinen Strom zieht. Der Wert ist um den Spannungsfall von D1 (ca. 0,3–0,5 V) zu niedrig und wird in der Firmware korrigiert.

```
 VBAT_SW                         IGN_ON (Zündungsplus)
     │                               │
  [R6 47k]                        [R8 47k]
     │                               │
     ●──────────── GPIO1 (ADC1)      ●──────────── GPIO2
     │      │      │                 │      │      │
  [R7 10k] [C1   [ZD2 3V3]        [R9 10k] [C2   [ZD3 3V3]
     │     100n]   │                 │     100n]   │
    GND     │     GND               GND     │     GND
           GND                             GND
```

## 4. ESP32-S3 Super Mini: Anschlüsse

| ESP-Pin | Netz | Gegenstelle | Hinweis |
|---|---|---|---|
| 5V | `+5V` | LM2596 OUT+ | 470 µF / 10 V direkt am Pin |
| GND | `GND` | LM2596 OUT−, alle Module | |
| 3V3 | `+3V3` | GPS VCC, SD VCC | Bordregler des Super Mini |
| GPIO1 | `VBAT_ADC` | Teiler R6/R7 | ADC1_CH0 |
| GPIO2 | `IGN_SENSE` | Teiler R8/R9 | HIGH = Zündung an |
| GPIO4 | `BTN` | Taster gegen GND | interner Pullup |
| GPIO5 | `GPS_TX` | GPS TX | UART1 RX |
| GPIO6 | `GPS_RX` | GPS RX | UART1 TX |
| GPIO7 | `PWR_HOLD` | D3/R4 zum Latch | HIGH = an bleiben |
| GPIO8 | `I2C_SDA` | Display / Sensoren | optional, 4,7k Pullup |
| GPIO9 | `I2C_SCL` | Display / Sensoren | optional, 4,7k Pullup |
| GPIO10 | `SD_CS` | SD CS | |
| GPIO11 | `SD_MOSI` | SD MOSI | |
| GPIO12 | `SD_SCK` | SD SCK | |
| GPIO13 | `SD_MISO` | SD MISO | |

Frei lassen: GPIO0, GPIO3, GPIO45, GPIO46 (Strapping-Pins) und GPIO48 (RGB-LED).

### GPS G10A-F30, 6-pol. JST 1,25 mm

Die Belegung des Steckers ist nicht gesichert. Typisch ist VCC, GND, TX, RX, SDA, SCL. Maßgeblich ist der Aufdruck auf der Platine. SDA/SCL bleiben offen, falls kein Kompass verbaut ist.

## 5. Laden: USB-C und XT60

```
 Batterie +12V ──[Hauptsicherung 20A]──► Relais 30/87 ──► Sicherungskasten (Eingang)
                                          │                    │
 Zündungsplus ──────────────────────────► Relais 86            ├─ F2 5A ──► USB-C-PD-Steckdose
 GND ───────────────────────────────────► Relais 85            └─ F3–F6 frei

 Batterie +12V ──[Inline 10A]── 1,5 mm² ──► XT60E-F (Buchse am Motorrad) +
 Batterie  GND ──────────────── 1,5 mm² ──► XT60E-F                       −
```

- Der Sicherungskasten hängt hinter dem Zündungsrelais. Der Boardcomputer bekommt deshalb **eigenen Dauerplus** mit Inline-Sicherung 2 A. Sonst könnte er nach Zündung aus nicht mehr hochladen.
- Der XT60-Ladeport geht direkt an die Batterie, mit eigener 10A-Sicherung und nicht über das Relais.
- Am Motorrad sitzt die **Buchse (XT60E-F)**, das Ladekabel hat den Stecker (XT60E-M).

## 6. Netzliste

| Netz | Verbindet |
|---|---|
| `+12V_BAT` | Batterie +, F1, Hauptsicherung, Relais 30, XT60-Sicherung |
| `+12V_F1` | F1, TVS Kathode, D1 Anode |
| `+12V_PROT` | D1 Kathode, Q2 Source, R1, ZD1 Kathode |
| `Q2_GATE` | Q2 Gate, R1, R2, ZD1 Anode |
| `Q1_C` | Q1 Collector, R2 |
| `Q1_B` | Q1 Basis, R3, R4, R5 |
| `IGN_ON` | Zündungsplus, D2 Anode, R8, Relais 86 |
| `PWR_HOLD` | ESP GPIO7, D3 Anode |
| `VBAT_SW` | Q2 Drain, LM2596 IN+, R6 |
| `VBAT_ADC` | R6, R7, C1, ZD2, ESP GPIO1 |
| `IGN_SENSE` | R8, R9, C2, ZD3, ESP GPIO2 |
| `+5V` | LM2596 OUT+, ESP 5V, C5 |
| `+3V3` | ESP 3V3, GPS VCC, SD VCC |
| `GND` | Batterie −, TVS Anode, Q1 Emitter, R5, R7, R9, C1, C2, ZD2, ZD3, LM2596 IN−/OUT−, alle Module |

## 7. Später

Für eine Platine wird der Schaltplan nach KiCad übertragen (`hardware/kicad/`). Bis dahin ist dieses Dokument die Referenz.
