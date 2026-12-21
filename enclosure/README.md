# Gehäuse (3D-Druck)

Parametrisches Gehäuse in OpenSCAD: [`gehaeuse.scad`](gehaeuse.scad). Fertige Druckdateien liegen in [`stl/`](stl/).

![Zusammenbau](img/assembly.png)

![Draufsicht Unterteil](img/draufsicht.png)

## Aufbau

- **Unterteil** mit Taschen für jedes Modul, Beschriftung im Boden, Dichtnut im Rand.
- **Deckel** mit Dichtzunge, vier M3-Schrauben in Gewindeeinsätzen.
- **Befestigung:** zwei Laschen mit 6,5-mm-Loch für Gummipuffer (Silentblock M6) gegen Vibration.
- **Links:** Bohrung für eine Kabelverschraubung M12x1,5 (Dauerplus, Zündung, Masse).
- **Rechts:** Bohrung für ein Druckausgleichselement M12 gegen Kondenswasser.
- **Optional:** Bohrung für einen Taster in der Vorderwand (`button = true`).

| | Mass |
|---|---|
| Innenraum | 117 × 68 × 28 mm |
| Aussen ohne Laschen | ca. 124 × 75 × 34 mm (mit Deckel) |

## Module und Taschen

| Modul | Mass (B × T) | Hinweis |
|---|---|---|
| Lochraster (Schutz + Latch) | 40 × 30 | TVS, D1, Q1, Q2 und Widerstände |
| INA226 | 27 × 22 | inklusive Schraubklemme |
| LM2596HVS | 21,3 × 43,2 | hochkant, Poti von oben erreichbar |
| ESP32-S3 Super Mini | 22,6 × 18,2 | Firmware-Updates per WLAN (OTA), daher keine USB-Öffnung |
| microSD | 20,8 × 18,4 | Karte zum Wechseln Deckel öffnen |
| GPS G10A-F30 | 28,3 × 28,0 | Antenne nach oben zum Deckel |

Die Masse stammen aus einem Foto auf der Schneidematte (ca. ±0,5 mm). **Vor dem Druck mit dem Messschieber nachmessen** und in der Liste `modules` in `gehaeuse.scad` anpassen. Jede Tasche hat 0,4 mm Spiel pro Seite.

Die Module liegen in den Taschen und werden mit einer 5 mm Schaumstoffmatte unter dem Deckel angedrückt. Zusätzlich mit einem Punkt Heißkleber oder doppelseitigem Schaumklebeband sichern.

## Drucken

| Einstellung | Wert |
|---|---|
| Material | PETG oder ASA (PLA wird in der Sonne weich) |
| Düse / Schicht | 0,4 mm / 0,2 mm |
| Wände | 4 Perimeter |
| Infill | 30 % Gyroid |
| Ausrichtung | Unterteil: Boden auf dem Bett. Deckel: Aussenseite auf dem Bett, Zunge oben |
| Stützen | keine |

## Zubehör

- 4× Gewindeeinsatz M3 (Bohrung 4,2 mm, Länge bis 6 mm)
- 4× Zylinderschraube M3 × 8
- Dichtung: 2 mm Moosgummi-Rundschnur oder O-Ring-Schnur, ca. 400 mm
- 1× Kabelverschraubung M12x1,5 (Kabel 3–6,5 mm)
- 1× Druckausgleichselement M12x1,5
- 2× Gummipuffer M6 (Silentblock)
- Schaumstoffmatte 5 mm

## Einbau

- Deckel nach oben, damit die GPS-Antenne freie Sicht hat. Kein Metall über dem Deckel.
- Weit weg von Zündspule, Zündkabel und Auspuff.

## Exportieren

```
openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
openscad -o img/assembly.png --imgsize=1400,1000 --camera=60,40,30,55,0,25,320 --colorscheme=Tomorrow gehaeuse.scad
```
