# Blackbox, Montageplatte und XT60-Halter (3D-Druck)

Alle Teile sind parametrisch in OpenSCAD gebaut. Fertige Druckdateien liegen in [`stl/`](stl/).

| Datei | Teile |
|---|---|
| [`gehaeuse.scad`](gehaeuse.scad) | Blackbox: Unterteil, Deckel, Service-Klappe, Halter, Kappen, Passplatte |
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
- **Vorne: Blende und Service-Klappe.** Hinter der Klappe liegt eine Nische, die an einer 1,6 mm dünnen Blende endet. Sie hat nur zwei Ausschnitte: 12,8 × 7,6 mm für den USB-C-Stecker und 14,5 × 3,2 mm für die microSD, mit Griffmulde. Masse: `usb_cut` und `sd_cut` in `gehaeuse.scad`.
- **Service-Klappe** über dem Kartenschlitz der microSD und dem USB-C des ESP32. Die Klappe hat eine Dichtzunge, der Rahmen eine Dichtnut für 2-mm-Schnur. Befestigung mit 2 × M3 (Rändelschrauben gehen ohne Werkzeug).
- **Hinten:**
  - Wippschalter KCD11 (Ausschnitt 9,1 × 15,1 mm, nach Passprobe 3 um 1 mm schmaler, Wand dort innen auf 1,5 mm ausgedünnt, damit die Rastnasen greifen)
  - Kabelverschraubung M12 für ein 4-adriges Kabel: Plus vom Zündschloss, Masse, zwei Adern Reserve. Sitzt direkt neben dem Schalter, damit Plus und Masse kurz zu S1 und zum Masse-Stern laufen
  - Druckausgleichselement M12
- **Links/rechts:** Laschen mit 6,5-mm-Loch für M6 zur Montageplatte.

| | Mass |
|---|---|
| Innenraum | 115 × 80 × 28 mm |
| Aussen ohne Laschen | ca. 122 × 87 × 34 mm, Klappenrahmen steht 4 mm vor |

### Module

| Modul | Mass B × T × H (mm) | Befestigung | Hinweis |
|---|---|---|---|
| ESP32-S3 Super Mini | 18 × 23 × 4 | Tasche auf 6-mm-Podest, Bügel mit 2 × M2 | USB-C zeigt zur Klappe |
| microSD | 18 × 18 × 3 | 2 × M2 auf 6-mm-Domen | Kartenschlitz zeigt zur Klappe, Aussparung 14,5 mm für den Kartenhalter |
| INA226 | 27 × 20 × 12 | 2 × M3 auf 4-mm-Domen (Platz für die Beinchen der Schraubklemme) | Löcher Mitte-Mitte ca. 15,2 mm (aussen 18 mm). Aussparungen links (Stiftleiste) und rechts (Schraubklemme) |
| LM2596HVS | 21 × 44 × 14 | 2 × M3 diagonal auf 3-mm-Domen | Poti von oben erreichbar. Breite Aussparungen vorne (IN) und hinten (OUT) |
| Lochraster 1 (Tasche „SCHUTZ“) | 20 × 30 × 18 | 2 × M2 hinten, vorne unter zwei Nasen | D1, C6 (0,22 µF), Masse-Stern. Die Seite mit den zwei Löchern zeigt nach hinten |
| Lochraster 2 (Tasche „PERF“) | 20 × 50 × 12 | vorne unter zwei Nasen, hinten 2 Klemmen mit M3 | Verteiler für Versorgung und Masse. 4 mm Luft darunter für Lötstellen |
| GPS G10A-F30 | 28 × 28 × 8 | Tasche mit 6 mm hohem Rand, 2 Bügel mit M2 | Antenne nach oben zum Deckel, Stecker nach links |

### Halter

![Halter](img/halter.png)

`stl/halter.stl` enthält alle fünf Halter, flach und ohne Stützen druckbar:

- **ESP32-Bügel:** Die Zunge drückt auf die USB-C-Buchse, zwei Füsse drücken links und rechts der Antenne auf die Platine. Die Stiftleisten bleiben frei.
- **GPS-Bügel (2×):** Das schräge Ende unter die Rampe an der rechten Wand schieben, dann links festschrauben. Kunststoffschrauben sind hier besser als Stahl, weil sie den Empfang nicht stören.
- **Klemmen (2×)** für die 20 × 50 mm Lochrasterplatine: Platine vorne unter die Nasen schieben, hinten absenken, Klemmen anschrauben.

Im Boden sitzen zwei Ösen für Kabelbinder als Zugentlastung.

### Kappen

![Kappen](img/kappen.png)

`stl/kappen.stl` für die M12-Löcher der Rückwand:

- **Blindstopfen (2×):** Verschliesst ein Loch, solange keine Verschraubung oder kein Druckausgleich drin ist.
- **Kabeltülle (2 Hälften):** Um das Kabel legen, von aussen einstecken, innen mit einem Kabelbinder in der Nut festziehen. Bohrung 6,2 mm (`cable_d`).

Die Kappen schützen vor Spritzwasser und Staub, sind aber nicht dicht. Am Motorrad gehört die M12-Verschraubung hinein. USB-C und SD deckt die Service-Klappe ab.

Die Aussenmasse sind gemessen. Die Lochpositionen stammen aus dem Foto (ca. ±0,5 mm).

**Vor dem Druck des Gehäuses die Passplatte drucken** (`stl/passplatte_test.stl`). Sie enthält alle Taschen, Podeste und Dome auf einer dünnen Platte. Der Name jedes Moduls ist in seine Tasche eingraviert. Spiel in den Taschen: ESP32 und beide Lochraster 0,4 mm je Seite, SD, INA226, LM2596 und GPS nach der zweiten Passprobe 0,15 mm je Seite (`tight` in `gehaeuse.scad`).

![Deckel innen](img/deckel_innen.png)

**Deckel:** Auf der Innenseite ist der Schaltplan eingraviert (Versorgungskette, Masse, Pinbelegung, I2C-Adressen). Er liegt beim Druck oben und ist lesbar, wenn der Deckel abgenommen vor dir liegt.

**Stiftleisten:** Die Taschen sind für Stiftleisten mit dem Kunststoff **oben** und den langen Stiften nach oben ausgelegt. Unten stehen dann nur die kurzen Enden (ca. 3 mm) vor. Unter dem ESP ist das Podest dafür links und rechts 3,5 mm schmaler, die M2-Dome der SD-Platine sind dünner. Vorne an ESP und SD bleibt eine niedrige Lippe statt einer offenen Aussparung: Sie hält die Platine, USB-C-Stecker und Karte gehen darüber hinweg. Passt etwas nicht, den Wert in der Liste `modules` in `gehaeuse.scad` ändern und neu exportieren.

### Kabelwege

![Passplatte mit Kabelwegen](img/passplatte.png)

Die Passplatte zeigt die Verdrahtung als Rillen im Boden. Jede Leitung verlässt ihre Tasche durch eine Aussparung und läuft in freien Kanälen zwischen den Taschen. Das Skript `verdrahtung.py` prüft das und schreibt `verdrahtung.scad`:

```bash
cd enclosure
python3 verdrahtung.py
```

Geprüft wird: Kein Kabelweg läuft durch eine fremde Tasche, jeder Endpunkt an einer Tasche liegt in einer Aussparung, parallele Leitungen haben Abstand, Beschriftungen liegen frei. Auch die Dome der Halter werden geprüft. Aktuell: 10 Leitungen, 0 Fehler, 7 Kreuzungen (+12V_PROT, +5V und SIG untereinander). Kreuzungen sind bei isolierter Litze und Gleichstrom unkritisch.

| Rille | Von → Nach | Adern |
|---|---|---|
| 12V ZUENDSCHLOSS | Kabelverschraubung → S1 | Plus vom Zündschloss |
| +12V S1 | S1 → Lochraster (D1) | |
| GND | Kabelverschraubung → Lochraster (Masse-Stern) | Masse |
| 12V PROT | Lochraster → INA226 IN+ (Schraubklemme) | |
| VBAT | INA226 IN− → LM2596 IN+ | |
| +5V | LM2596 OUT+ → Lochraster 2 → ESP 5V | |
| SIG / SPI | ESP → microSD | CS, MOSI, SCK, MISO, 3V3, GND |
| SIG / I2C | ESP → INA226 Stiftleiste | SDA, SCL, ALERT, 3V3, GND |
| SIG / UART | ESP → GPS-Stecker | TX, RX, 3V3, GND |

Die Masse vom Masse-Stern zu LM2596 (IN−/OUT−) und den Modulen läuft mit den jeweiligen Leitungen mit und ist nicht eigens eingezeichnet. Die Rillen gibt es nur in der Passplatte der Basis-Variante, nicht im Gehäuse.

### USB-C-Ladeport

Die Basis-Variante hat keinen Ladeport mehr. Das SW3518S-Lademodul (Erweiterung E1) sitzt in der [Ausbau-Variante](#variante-ausbau-theoretisch). Das violette „Usb-Pwr“-Modul mit den DIP-Schaltern ist ein PD-Trigger (wie der CH224K): Es fordert am USB-C-Netzteil 5–20 V an und dient nur als Labornetzteil am Tisch. Ins Gehäuse kommt es nicht.

## Montageplatte

![Montageplatte](img/montageplatte.png)

![Montageplatte Draufsicht](img/montageplatte_draufsicht.png)

Trägt die Blackbox, den Sicherungskasten und den XT60-Halter. Alle Schrauben kommen von oben, die Muttern sitzen unten in Sechskant-Taschen. So liegt die Platte plan auf.

| | |
|---|---|
| Grösse | ca. 165 × 183 × 5 mm (passt auf ein 220er-Druckbett) |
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

Blackbox für Stufe 1 aus [docs/erweiterungen.md](../docs/erweiterungen.md): wie die Basis, aber 25 mm breiter. Rechts sitzt das SW3518S-Lademodul, dazu kommt eine Tasche für die IMU (GY-521). PC817 und DS18B20-Anschluss kommen auf die 20 × 50 mm Lochrasterplatine. Mikrocontroller bleibt der Super Mini.

| | |
|---|---|
| Innenmass | 140 × 80 × 28 mm (Basis: 115 × 80 × 28) |
| Aussen ohne Laschen | ca. 147 × 87 × 34 mm |
| Klappe | wie Basis |
| Rückwand, zusätzlich | 2. Kabelverschraubung M12 für Display, Temperaturfühler und Drehzahl |
| USB-C-Ladeport | rechts in der Rückwand, direkt am SW3518S |
| Montageplatte | ca. 190 × 183 mm |

**Nicht drucken, bevor die Module gemessen sind.** SW3518 und IMU sind Schätzwerte. Die STLs in `stl/ausbau/` zeigen nur, dass alles Platz hat.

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
| `01_passplatte_test.gcode.3mf` | Passplatte | 3 Wände, 15 % | ca. 1 h 5 min | 23 g |
| `02_gehaeuse.gcode.3mf` | Unterteil, Deckel, Klappe, Halter, Kappen | 4 Wände, 30 % | ca. 5 h 20 min | 132 g |
| `03_montage.gcode.3mf` | Montageplatte, XT60-Halter | 5 Wände, 40 % | ca. 5 h 20 min | 130 g |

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
- 2× selbstschneidende Schraube M3 × 8 (Klemmen der 20 × 50 mm Lochrasterplatine)
- 2× selbstschneidende Schraube M2 × 6 (20 × 30 mm Lochrasterplatine)
- 6× selbstschneidende Schraube M2 × 8 (2 SD, 2 ESP32-Bügel, 2 GPS-Bügel; GPS am besten aus Kunststoff)
- Kabelbinder 2,5 mm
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
openscad -D 'part="halter"' -o stl/halter.stl            gehaeuse.scad
openscad -D 'part="kappen"' -o stl/kappen.stl            gehaeuse.scad
openscad -D 'part="plate"' -o stl/montageplatte.stl      montageplatte.scad
openscad -D 'part="xt60"'  -o stl/xt60_halter.stl        montageplatte.scad
```
