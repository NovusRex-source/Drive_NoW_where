# Gehäuse (3D-Druck)

Parametrisches Gehäuse in OpenSCAD: [`gehaeuse.scad`](gehaeuse.scad). Fertige Druckdateien liegen in [`stl/`](stl/).

![Zusammenbau](img/assembly.png)

![Draufsicht Unterteil](img/draufsicht.png)

![Rückseite mit XT60](img/rueckseite.png)

## Aufbau

- **Unterteil** mit Taschen für jedes Modul, Beschriftung im Boden, Dichtnut im Rand.
- **Deckel** mit Dichtzunge, vier M3-Schrauben in Gewindeeinsätzen.
- **Befestigung:** zwei Laschen mit 6,5-mm-Loch für Gummipuffer (Silentblock M6) gegen Vibration.
- **Links:** Kabelverschraubung M12x1,5 vorne (Dauerplus, Zündung, Masse als 3-adriges Kabel). Kabelverschraubung M16x1,5 hinten mit 2-Loch-Dichteinsatz für die zwei 12AWG-Leitungen des XT60. Zwei Einzeladern in einer normalen Verschraubung dichten nicht.
- **Rechts:** Ausschnitt 10 × 15 mm für den Wippschalter KCD11 (Snap-in, Rahmen 15 × 21 mm). Die Wand ist dort innen auf 1,5 mm ausgedünnt, damit die Rastnasen greifen.
- **Hinten:** Ausschnitt für den XT60E-F-Ladeport (Flansch 34 × 16 mm, Löcher 27 mm Abstand, M3 mit Mutter innen).
- **Hinten:** Bohrung für ein Druckausgleichselement M12 gegen Kondenswasser.
- **Optional:** Bohrung für einen Taster in der Vorderwand (`button = true`).

| | Mass |
|---|---|
| Innenraum | 117 × 68 × 28 mm |
| Aussen ohne Laschen | ca. 124 × 75 × 34 mm (mit Deckel) |

## Module und Taschen

| Modul | Mass B × T × H (mm) | Befestigung | Hinweis |
|---|---|---|---|
| Lochraster (Schutz + Latch) | 40 × 30 × 14 | Tasche | noch nicht gebaut, Mass geschätzt |
| INA226 | 27 × 20 × 12 | 2 × M3 auf 2,5 mm Abstandshaltern | Löcher Mitte-Mitte ca. 15,2 mm (aussen 18 mm) |
| LM2596HVS | 21 × 44 × 14 | 2 × M3 diagonal auf 3 mm Abstandshaltern | IN-Seite vorne, Poti von oben erreichbar |
| ESP32-S3 Super Mini | 23 × 18 × 4 | Tasche | USB-C steht 2 mm über, Aussparung links. Updates per WLAN (OTA) |
| microSD | 18 × 18 × 3 | 2 × M2 auf 2 mm Abstandshaltern | Karte steht 2,5 mm über, Aussparung rechts. Zum Wechseln Deckel öffnen |
| GPS G10A-F30 | 28 × 28 × 8 | Tasche | Antenne nach oben zum Deckel |
| XT60E-F | Flansch 34 × 16 | 2 × M3 + Mutter | Rückwand, vorkonfektioniert mit 12 AWG |
| Wippschalter KCD11-101 | Ausschnitt 10 × 15, Rahmen 15 × 21, Körper 8 × 13,5 | Snap-in | rechte Wand, Hauptschalter Dauerplus |

Die Aussenmasse sind mit dem Messschieber gemessen. Die Lochpositionen stammen aus dem Foto und sind auf ca. ±0,5 mm genau. Die Schrauben für INA226, LM2596 und SD gehen als selbstschneidende Schrauben in Vorbohrungen (M3: 2,5 mm, M2: 1,7 mm).

**Vor dem Druck des Gehäuses die Passplatte drucken** (`stl/passplatte_test.stl`, ca. 20 min). Sie enthält alle Taschen und Abstandshalter auf einer dünnen Platte. Passt etwas nicht, den Wert in der Liste `modules` in `gehaeuse.scad` anpassen und neu exportieren.

Der CH224K ist nicht im Gehäuse vorgesehen, er bleibt Testnetzteil. Seine zwei grossen Löcher sind die Lötpunkte für VCC und GND, keine Befestigungslöcher.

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
- 4× Zylinderschraube M3 × 8 (Deckel)
- 4× selbstschneidende Schraube M3 × 6 (INA226, LM2596)
- 2× selbstschneidende Schraube M2 × 5 (SD)
- 2× Schraube M3 × 10 mit Mutter (XT60)
- Dichtung: 2 mm Moosgummi-Rundschnur oder O-Ring-Schnur, ca. 400 mm
- 1× Kabelverschraubung M12x1,5 (Kabel 3–6,5 mm)
- 1× Kabelverschraubung M16x1,5 mit 2-Loch-Dichteinsatz (für 2 × ca. 4,5 mm)
- 1× Druckausgleichselement M12x1,5
- 2× Gummipuffer M6 (Silentblock)
- Schaumstoffmatte 5 mm

## Einbau

- Deckel nach oben, damit die GPS-Antenne freie Sicht hat. Kein Metall über dem Deckel.
- XT60 und KCD11 sind nicht wasserdicht: XT60 mit Schutzkappe, Schalter mit Spritzschutzkappe (für KCD1 erhältlich). Beide Seiten möglichst vom Spritzwasser weg einbauen.
- Weit weg von Zündspule, Zündkabel und Auspuff.

## Exportieren

```
openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
openscad -D 'part="test"' -o stl/passplatte_test.stl     gehaeuse.scad
openscad -o img/assembly.png --imgsize=1400,1000 --camera=60,40,30,55,0,25,320 --colorscheme=Tomorrow gehaeuse.scad
```
