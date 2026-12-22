# Projektfortschritt

Tagebuch zum Bau des Boardcomputers: was entstanden ist, welche Entscheidungen gefallen sind und warum. Neue Einträge kommen oben dazu.

## Stand

| Bereich | Stand |
|---|---|
| Planung, Schaltplan, Verkabelung | fertig, siehe [schaltplan.md](schaltplan.md) und [verkabelung.md](verkabelung.md) |
| Gehäuse (Blackbox) | PLA-Testdruck passt, Deckel mit Schaltplan in Vorbereitung, danach PETG |
| Montageplatte, XT60-Halter | konstruiert, noch nicht gedruckt |
| Firmware | geschrieben, noch nicht kompiliert und nicht getestet |
| Bordnetz Motorrad | Fotos erfasst, Durchmessen folgt mit neuem Multimeter, siehe [verkabelung.md](verkabelung.md#bestand-bordnetz-ist-zustand) |
| Einbau am Motorrad | offen |

---

## 22.12.2026 – Bestandsaufnahme Bordnetz

Für den Einbau muss klar sein, was am Motorrad schon verbaut ist. Einen fertigen Schaltplan gibt es nicht: Die Condor A350 ist auf 12 V umgebaut und hat eine nachgerüstete Zündung. Der Ist-Zustand wird deshalb fotografiert und durchgemessen. Die Liste steht in [verkabelung.md](verkabelung.md#bestand-bordnetz-ist-zustand).

![Heck: Verteiler und Regler](img/fortschritt/bestand_heck.jpg)

- **Regler:** Electrex World RR163. Er kann 6 V oder 12 V liefern; für 12 V muss das blaue Kabel durchtrennt sein. Das wird noch geprüft.
- **Verteiler:** Eine No-Name-Klemmenleiste („FJ6/JHD 接线盒“) ohne Unterlagen. Die Belegung wird Klemme für Klemme gemessen.
- **Zündung:** Elektronisch nachgerüstet, der Typ ist noch unklar. Vermutlich ist es ebenfalls ein Electrex-Kit.
- **Nächster Schritt:** Alle Leitungen durchmessen, dann eine Skizze des gesamten Bordnetzes zeichnen.

## 22.12.2026 – Passprobe 3: alle Module im Gehäuse

![Module im PLA-Gehäuse](img/fortschritt/passprobe3_module.jpg)

Alle Module sitzen im gedruckten Gehäuse: ESP32-S3, SD-Leser, INA226, Lochraster, GPS, LM2596 und der Kippschalter. Die Passungen aus den Passproben 1 und 2 stimmen.

## 22.12.2026 – Schaltplan im Deckel, Feinschliff

![Slicer: Gehäuse und Deckel in PLA auf der A1](img/fortschritt/slicer_pla.png)

Gehäuse und Deckel auf einer Platte: 97 g PLA, etwa 3,5 h Druckzeit.

- **Schaltplan auf der Deckel-Innenseite:** Die Versorgungskette, die Pinbelegung und die I2C-Adressen sind 0,6 mm tief eingraviert. Wer die Box am Motorrad öffnet, hat den Plan vor sich und braucht kein Handy.
- **Kippschalter:** Die Aussparung innen hatte links und rechts je 1 mm Spiel. Sie ist jetzt 12,4 mm statt 14 mm breit.
- **Lippen vorne:** Die Taschen von ESP32 und SD-Leser sind vorne teilweise geschlossen, damit die Platinen nicht nach vorne rutschen.
- **Platz für Stiftleisten:** Unter dem ESP und dem IMU ist das Podest ausgespart, damit die Stifte unten Platz haben. Der INA226 sitzt auf 4 mm hohen Domen, weil die Beine der Schraubklemmen 3,5 mm lang sind.

![Deckel innen](../enclosure/img/deckel_innen.png)

## 22.12.2026 – Kabelwege optimiert

Die Kabelwege in der Box werden von einem Skript geprüft ([verdrahtung.py](../enclosure/verdrahtung.py)). Es meldet Leitungen durch fremde Taschen, Engstellen und überlappende Beschriftungen. Die geprüften Wege sind in die Passplatte graviert.

- Die Kabelverschraubung und die Entlüftung haben die Plätze getauscht. Die 12-V-Zuleitung ist jetzt direkt neben dem Schalter.
- `+12V_PROT` läuft auf kürzerem Weg vorne zwischen INA226 und Signalkanal.
- Ergebnis: Die Leitungen sind zusammen etwa 34 cm lang statt 43 cm.
- Eine eigene Verteilerplatine braucht es nicht. Die Masse läuft schon sternförmig über das Lochraster. Ein Verteiler für 3,3 V und I2C lohnt sich erst mit den Erweiterungen.

![Passplatte mit Kabelwegen](../enclosure/img/passplatte.png)

## 22.12.2026 – Passproben 1 und 2

Vor dem Gehäuse wird eine flache Passplatte gedruckt. Darauf liegen nur die Taschen für die Module, so kostet jeder Versuch wenig Zeit und Material.

- **Probe 1:** Der GPS-Rand wurde auf 6 mm erhöht, der SD-Slot war 0,5 mm zu breit. LM2596 und INA226 brauchten Aussparungen für Bauteile, der Kabelschlitz des GPS ist 2 mm breiter geworden. Die Modulnamen sind jetzt eingraviert.
- **Probe 2:** Lochraster und ESP passen genau. SD, INA226, LM2596 und GPS sitzen mit 0,5 mm weniger Spiel jetzt fest.

## 22.12.2026 – Ausbauplan

Erweiterungen sind geplant, aber noch nicht gebaut. Der Pinplan hat für alle Platz, ohne Konflikte ([erweiterungen.md](erweiterungen.md)):

- USB-C-PD-Laden mit dem SW3518S
- IMU für Sturzerkennung und Schräglage
- Drehzahl und Temperatur
- Display, Tankinhalt

Ein Mobilfunkmodem war geplant und ist wieder rausgeflogen. Der Hotspot des Handys reicht für den Upload unterwegs.

![Ausbau-Variante](../enclosure/img/ausbau/assembly.png)

## 21.12.2026 – Stromversorgung vereinfacht

Die erste Planung war zu kompliziert. Sie hatte eine Selbsthaltung, ein Relais, eine TVS-Diode und eine Schottky-Diode am 5V-Pin. Übrig geblieben ist:

> Zündschloss (Schlüssel steckt) → Sicherung 5 A → Schalter S1 → 1N4007 → INA226 → LM2596 (5,1 V) → ESP32

- Die Box läuft nur, solange der Schlüssel steckt. Eine Ruhestromschaltung für die 8-Ah-Batterie ist so nicht nötig.
- Gegen Verpolung schützt eine einfache 1N4007. Der Boardcomputer braucht weniger als 1 A.
- Statt eines Spannungsteilers misst ein INA226 Spannung und Strom der Batterie.

## 21.12.2026 – Start

Idee, Bauteilliste, Schaltplan und ein erstes parametrisches Gehäuse in OpenSCAD. Die Masse aller Module wurden nachgemessen und eingetragen.

![Bauteile](img/bauteile.jpg)

![Gehäuse](../enclosure/img/assembly.png)
