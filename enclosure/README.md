# Blackbox, Montageplatte und XT60-Halter (3D-Druck)

Alle Teile sind parametrisch in OpenSCAD gebaut. Fertige Druckdateien liegen in [`stl/`](stl/).

| Datei | Teile |
|---|---|
| [`gehaeuse.scad`](gehaeuse.scad) | Blackbox: Unterteil, Deckel, Service-Klappe, Passplatte |
| [`montageplatte.scad`](montageplatte.scad) | Montageplatte, XT60-Halter |

## Blackbox

![Blackbox](img/assembly.png)

| Vorderseite: Service-Klappe | Rückseite: Anschlüsse |
|---|---|
| ![Vorderseite](img/vorderseite.png) | ![Rückseite](img/rueckseite.png) |

![Draufsicht Unterteil](img/draufsicht.png)

### Aufbau

- **Unterteil** mit Taschen und Schraubdomen für jedes Modul, Dichtnut im Rand.
- **Deckel** mit Dichtzunge, 4 × M3 in Gewindeeinsätzen.
- **Vorne: Service-Klappe** über dem Kartenschlitz der microSD und dem USB-C des ESP32. Die Klappe hat eine Dichtzunge, der Rahmen eine Dichtnut für 2-mm-Schnur. Befestigung mit 2 × M3 (Rändelschrauben gehen ohne Werkzeug).
- **Hinten:**
  - Wippschalter KCD11 (Ausschnitt 10 × 15 mm, Wand dort innen auf 1,5 mm ausgedünnt, damit die Rastnasen greifen)
  - Druckausgleichselement M12
  - Kabelverschraubung M12 für ein 4-adriges Kabel: Plus vom Zündschloss, Masse, zwei Adern Reserve
  - USB-C-Ladeport: Ausschnitt 13 × 7,5 mm für die Buchse des PD-Moduls. Der Stecker mit Umspritzung passt durch.
- **Links/rechts:** Laschen mit 6,5-mm-Loch für M6 zur Montageplatte.

| | Mass |
|---|---|
| Innenraum | 117 × 80 × 28 mm |
| Aussen ohne Laschen | ca. 124 × 87 × 34 mm, Klappenrahmen steht 4 mm vor |

### Module

| Modul | Mass B × T × H (mm) | Befestigung | Hinweis |
|---|---|---|---|
| ESP32-S3 Super Mini | 18 × 23 × 4 | Tasche auf 6-mm-Podest | USB-C zeigt zur Klappe |
| microSD | 18 × 18 × 3 | 2 × M2 auf 6-mm-Domen | Kartenschlitz zeigt zur Klappe |
| INA226 | 27 × 20 × 12 | 2 × M3 auf 2,5-mm-Domen | Löcher Mitte-Mitte ca. 15,2 mm (aussen 18 mm) |
| LM2596HVS | 21 × 44 × 14 | 2 × M3 diagonal auf 3-mm-Domen | Poti von oben erreichbar |
| Lochraster | 30 × 20 × 14 | Tasche | Verpolschutz D1, Masse-Stern. Mass geschätzt |
| GPS G10A-F30 | 28 × 28 × 8 | Tasche | Antenne nach oben zum Deckel |
| USB-C-PD-Modul | 32 × 22 × 8 | Tasche auf 5-mm-Podest | **Platzhalter**, siehe unten |

Die Aussenmasse sind gemessen. Die Lochpositionen stammen aus dem Foto (ca. ±0,5 mm).

**Vor dem Druck des Gehäuses die Passplatte drucken** (`stl/passplatte_test.stl`). Sie enthält alle Taschen, Podeste und Dome auf einer dünnen Platte. Passt etwas nicht, den Wert in der Liste `modules` in `gehaeuse.scad` ändern und neu exportieren.

### USB-C-Ladeport

Für das Handy braucht es ein **PD-Quellmodul** (12 V rein, USB-C PD raus), z. B. mit SW3518S oder IP6538. Das CH224K-Modul geht dafür nicht: Es ist ein Trigger und fordert selbst Spannung an, statt sie zu liefern.

Nach dem Kauf in `gehaeuse.scad` anpassen:
- Eintrag `USB-PD` in `modules` (Masse, Podesthöhe)
- `usb_pd_x` und `usb_pd_z` (Lage der Buchse)

Das Modul erzeugt beim Laden etwa 2 W Wärme in der geschlossenen Box. Bei Dauerbetrieb im Sommer die Temperatur prüfen.

## Montageplatte

![Montageplatte](img/montageplatte.png)

![Montageplatte Draufsicht](img/montageplatte_draufsicht.png)

Trägt die Blackbox, den Sicherungskasten und den XT60-Halter. Alle Schrauben kommen von oben, die Muttern sitzen unten in Sechskant-Taschen. So liegt die Platte plan auf.

| | |
|---|---|
| Grösse | ca. 167 × 183 × 5 mm (passt auf ein 220er-Druckbett) |
| Blackbox | 2 × M6 auf 6-mm-Domen. Gummischeiben zwischen Lasche und Dom dämpfen Vibration |
| Sicherungskasten | 4 × M4. Mass 120 × 50 mm, Lochabstand 103 × 33 mm (gemessen) |
| XT60-Halter | 2 × M4 |
| Befestigung am Motorrad | 4 × Loch 6,5 mm in den Ecken (M6 oder Silentblock M6), 4 Schlitze für Schlauchschellen unter der Blackbox |

Die Blackbox steht mit der Klappe zur Vorderkante der Platte. Die Rückwand mit Kabelverschraubung zeigt zum Sicherungskasten.

## XT60-Halter

![XT60-Halter](img/xt60_halter.png)

Winkel mit Ausschnitt für den XT60E-F (Flansch 34 × 16 mm, 2 × M3 mit 27 mm Abstand). Fuss mit 2 × M4, Lochabstand 20 mm. Er passt auf die Montageplatte oder einzeln an einen anderen Ort am Motorrad.

## Variante Ausbau (theoretisch)

![Ausbau Zusammenbau](img/ausbau/assembly.png)

![Ausbau Draufsicht](img/ausbau/draufsicht.png)

![Ausbau Rückwand](img/ausbau/rueckseite.png)

Blackbox für Stufe 2 aus [docs/erweiterungen.md](../docs/erweiterungen.md): ESP32-S3-DevKitC-1, LTE-M-Modem, SW3518S-Lademodul, IMU und eine zweite Lochrasterplatine (EXT) für Drehzahl und Temperatur. Gleiche Bauweise wie die Basis, nur grösser.

| | |
|---|---|
| Innenmass | 140 × 120 × 28 mm (Basis: 117 × 80 × 28) |
| Aussen ohne Laschen | ca. 147 × 127 × 34 mm |
| Klappe | Öffnung 48 × 12 mm für USB-C des DevKit und SD-Schlitz |
| Rückwand, zusätzlich | 2. Kabelverschraubung M12 (Temperaturfühler, Drehzahl, Display), Loch 6,5 mm für SMA-Buchse der LTE-Antenne |
| USB-C-Ladeport | rechts in der Rückwand, direkt am SW3518S |
| Montageplatte | ca. 190 × 223 mm, passt auf den A1 |

**Nicht drucken, bevor die Module gemessen sind.** DEVKIT, MODEM, SW3518, IMU und EXT sind Schätzwerte. Die STLs in `stl/ausbau/` zeigen nur, dass alles Platz hat.

```
openscad -D 'variant="ausbau"' -D 'part="base"'  -o stl/ausbau/gehaeuse_unterteil.stl gehaeuse.scad
openscad -D 'variant="ausbau"' -D 'part="lid"'   -o stl/ausbau/gehaeuse_deckel.stl    gehaeuse.scad
openscad -D 'variant="ausbau"' -D 'part="flap"'  -o stl/ausbau/gehaeuse_klappe.stl    gehaeuse.scad
openscad -D 'variant="ausbau"' -D 'part="test"'  -o stl/ausbau/passplatte_test.stl    gehaeuse.scad
openscad -D 'variant="ausbau"' -D 'part="plate"' -o stl/ausbau/montageplatte.stl      montageplatte.scad
```

Der XT60-Halter ist in beiden Varianten gleich.

## Drucken

### Bambu Lab A1: fertige Druckdateien

Im Ordner [`druck/`](druck/) liegen fertig geslicte Dateien für den A1 mit 0,4-mm-Düse, Generic PETG und Textured PEI Plate. Sie lassen sich in Bambu Studio öffnen oder in Bambu Handy direkt an den Drucker schicken.

| Datei | Teile | Einstellungen | Zeit | PETG |
|---|---|---|---|---|
| `01_passplatte_test.gcode.3mf` | Passplatte | 3 Wände, 15 % | ca. 51 min | 22 g |
| `02_gehaeuse.gcode.3mf` | Unterteil, Deckel | 4 Wände, 30 % | ca. 4 h 30 min | 122 g |
| `03_montage.gcode.3mf` | Montageplatte, XT60-Halter, Klappe | 5 Wände, 40 % | ca. 5 h 35 min | 136 g |

Alle: 0,2 mm Schicht, Gyroid, 5 Deck- und 4 Bodenschichten, keine Stützen.

**Reihenfolge:** Zuerst die Passplatte drucken und die Module darauflegen. Passen die Löcher nicht, die Lochabstände in `gehaeuse.scad` korrigieren und neu exportieren, bevor das Gehäuse gedruckt wird.

**Material:** PETG. Der A1 ist offen, ASA und ABS verziehen sich darauf. PLA wird in der Sonne weich.

**Eigenes Filament:** Datei in Bambu Studio öffnen, Filament wechseln, neu slicen. Nach Änderungen an den STLs alles neu erzeugen:

```bash
cd enclosure
python3 druck/make_3mf.py
```

Für einen Testdruck in PLA erzeugt `python3 druck/make_3mf.py pla` dieselben Dateien mit Generic PLA in `druck/pla/` (nicht im Repo).

Das Skript nimmt die A1-Profile aus der lokalen Bambu-Studio-Installation, ordnet die Teile auf dem Bett an und slict.

### Andere Drucker

| Einstellung | Wert |
|---|---|
| Material | PETG (ASA nur mit geschlossenem Drucker) |
| Düse / Schicht | 0,4 mm / 0,2 mm |
| Wände | 4 Perimeter, Montageplatte 5 |
| Infill | 30 % Gyroid, Montageplatte 40 % |
| Ausrichtung | Wie in den STLs: Unterteil, Platte, Halter mit dem Boden auf dem Bett. Deckel und Klappe mit der Aussenseite auf dem Bett, Zunge oben |
| Stützen | keine |

## Zubehör

Blackbox:
- 6× Gewindeeinsatz M3 (Bohrung 4,2 mm, bis 6 mm lang): 4 Deckel, 2 Klappe
- 4× Zylinderschraube M3 × 8 (Deckel), 2× Rändelschraube M3 × 8 (Klappe)
- 4× selbstschneidende Schraube M3 × 6 (INA226, LM2596)
- 2× selbstschneidende Schraube M2 × 8 (SD, 6-mm-Dome)
- Dichtung: 2 mm Moosgummi-Rundschnur, ca. 550 mm
- 1× Kabelverschraubung M12x1,5 (Kabel 3–6,5 mm)
- 1× Druckausgleichselement M12x1,5
- Schaumstoffmatte 5 mm unter dem Deckel

Montageplatte und XT60-Halter:
- 2× Schraube M6 × 20 + Mutter + Gummischeibe (Blackbox)
- 6× Schraube M4 × 12 + Mutter (Sicherungskasten, XT60-Halter)
- 2× Schraube M3 × 10 + Mutter (XT60)
- 4× M6 oder Silentblock M6 bzw. Schlauchschellen (Motorrad)

## Einbau

- Deckel nach oben, damit die GPS-Antenne freie Sicht hat. Kein Metall über dem Deckel.
- XT60 und KCD11 sind nicht wasserdicht: XT60 mit Schutzkappe, Schalter mit Spritzschutzkappe. Rückwand möglichst vom Spritzwasser weg einbauen.
- Weit weg von Zündspule, Zündkabel und Auspuff.

## Exportieren

```
openscad -D 'part="base"'  -o stl/gehaeuse_unterteil.stl gehaeuse.scad
openscad -D 'part="lid"'   -o stl/gehaeuse_deckel.stl    gehaeuse.scad
openscad -D 'part="flap"'  -o stl/gehaeuse_klappe.stl    gehaeuse.scad
openscad -D 'part="test"'  -o stl/passplatte_test.stl    gehaeuse.scad
openscad -D 'part="plate"' -o stl/montageplatte.stl      montageplatte.scad
openscad -D 'part="xt60"'  -o stl/xt60_halter.stl        montageplatte.scad
```
