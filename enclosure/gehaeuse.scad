// Drive NoW where – Blackbox für den Motorrad-Boardcomputer
// OpenSCAD, parametrisch. Masse in mm.
//
// Export:
//   openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
//   openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
//   openscad -D 'part="flap"' -o stl/gehaeuse_klappe.stl    gehaeuse.scad
//   openscad -D 'part="test"' -o stl/passplatte_test.stl    gehaeuse.scad
//   openscad -D 'part="halter"' -o stl/halter.stl          gehaeuse.scad
//   openscad -D 'part="kappen"' -o stl/kappen.stl          gehaeuse.scad
//
// Variante "ausbau" (modular, Module gemessen am 30.12.2026, Einsätze noch nicht geprüft):
//   openscad -D 'variant="ausbau"' -D 'part="base"' -o stl/ausbau/gehaeuse_unterteil.stl gehaeuse.scad
//
// Vorne:  Service-Klappe für microSD und USB-C des ESP32
// Hinten: Wippschalter, Druckausgleich, Kabelverschraubung, USB-C-Ladeport (PD-Modul)

part = "assembly";      // "base", "lid", "flap", "assembly", "test", "halter", "kappen", nur ausbau: "usbkappe", "usbblende", "einsatz_links", "einsatz_rechts"
variant = "basis";      // "basis": Grundversion
                        // "ausbau": zusätzlich Lademodul, IMU, Sensoranschlüsse (siehe docs/erweiterungen.md)
AUS = variant == "ausbau";

// ---------- Gehäuse ----------
inner_w   = AUS ? 170.6 : 115;   // Innenmass X
inner_d   = AUS ? 80.6 : 80;                // Innenmass Y
inner_h   = 28;         // Innenhöhe Unterteil (Boden bis Dichtkante)
wall      = 3.2;        // Wandstärke (Platz für Dichtnut)
floor_t   = 2.5;        // Bodenstärke
lid_t     = 3;          // Deckelstärke
corner_r  = 4;          // Aussenradius der Ecken

// Ausbau ist modular: Die Module sitzen auf zwei Einsätzen, die in die Schale geschraubt werden
tray_t    = 1.2;        // Plattenstärke der Einsätze, Oberseite liegt auf floor_t
tray_play = 0.3;        // Spiel zur Schale je Seite
tray_split = [115, 115.7];                 // Ende linker, Anfang rechter Einsatz
shell_floor = 4.2;      // Boden der Schale (Platz für die Gewinde M3 x 6)
shell_z   = AUS ? floor_t - tray_t - shell_floor : 0;    // Unterkante der Schale
tray_screws_l = [[39, 27.7], [38.5, 69], [70, 71], [85, 18]];
tray_screws_r = [[149, 10], [162, 10], [121.5, 70], [139, 70]];

// Dichtung: 2-mm-Rundschnur (Moosgummi/O-Ring-Schnur)
groove_w  = 2.2;
groove_d  = 2.5;        // 2-mm-Schnur wird mit tongue_h auf ca. 1,5 mm (25 %) gepresst
tongue_w  = 1.2;
tongue_h  = 1.0;

// Schrauben M3 mit Gewindeeinsatz (Heat-Set)
boss_r      = 5;
insert_d    = 4.2;      // Bohrung für M3-Einsatz (Datenblatt des Einsatzes prüfen)
insert_h    = 6;
screw_d     = 3.4;
screw_head  = 6.2;

// Befestigung: Laschen links/rechts, Loch für M6 (Montageplatte oder Silentblock)
tab_len   = 14;
tab_w     = 22;
tab_t     = 4;
tab_hole  = 6.5;

// ---------- Rückwand ----------
// Kabelverschraubung M12x1,5: 4-adriges Kabel (Plus Zündschloss, Masse, 2x Reserve)
gland_d   = 12.2;
gland_x   = 36;            // neben dem Schalter: kurze Wege zu S1 und Masse-Stern
gland_z   = 14;
// Druckausgleichselement M12x1,5
vent_d    = 12.2;
vent_x    = 58;
vent_z    = 18;
// Wippschalter KCD11 (Snap-in): Ausschnitt 10 × 15, Rahmen 15 × 21. Rastnasen brauchen dünne Wand.
switch     = true;
switch_x   = 14;
switch_z   = 15;
switch_w   = 9.1;       // quer (X). Nach Passprobe 3: 1 mm schmaler (vorher 10,1)
switch_h   = 15.1;      // hoch (Z)
switch_pan = 1.5;       // Wandstärke am Schalter
switch_rec = [11.4, 19]; // innere Aussparung für die Rastnasen (X, Z). Passprobe: 14 hatte je 1 mm Spiel
// Ladeport SW3518S: USB-C oben, USB-A unten auf der Platine. Ausschnitte lassen die Umspritzung der Stecker durch
usb_pd     = AUS;       // Lademodul SW3518S nur in der Ausbau-Variante
sw_x       = 146;       // Platine: linke Kante
sw_l       = 48.5;      // Länge, nach Passprobe 0,5 mm länger (vorher 48)
sw_y       = 78.3 - sw_l;      // Platine: Kante mit den Kabeln. USB-A steht 1,5 mm über und endet an der Rückwand
sw_z       = 9;         // Platinen-Unterseite über Boden (Bauteile unten 8 mm)
sw_top     = sw_z + 1;  // Platine 1 mm
usb_c_off  = 0;         // USB-C-Mitte ab Platinenmitte (+ = nach rechts, von oben gesehen, Rückwand hinten)
usb_c_cut  = [13, 7.5];
usb_a_cut  = [16.5, 8.5];
// Blende für den Ladeport: Öffnung in der Rückwand [x0, z0, x1, z1], Flansch, Schrauben M2
usb_open   = [144.6, -0.2, 165.2, 16.4];
usb_flange = [142, -2, 166, 24];
usb_screws = [[146, 20.5], [163, 20.5]];
// Zusätzliche runde Durchbrüche in der Rückwand [x, z, Durchmesser]
// ausbau: 2. Kabelverschraubung M12 (Temperatur, Drehzahl, Display)
extra_holes = AUS ? [[130, 15, 12.2]] : [];

// ---------- Vorderwand: Service-Klappe ----------
flap        = true;
flap_open   = [7, 4, 36, 12];    // Nische [x, z über Boden, Breite, Höhe]
flap_margin = 11.5;                // Rand des Klappenrahmens links/rechts
flap_vmarg  = 6;                 // Rand oben/unten
flap_pad    = 4;                 // Rahmen steht so weit vor der Wand vor
flap_t      = 3;                 // Klappenstärke
flap_screw  = 8;                 // Schraubenabstand vom Öffnungsrand
flap_groove = [2.5, 2.2];        // Abstand der Nut zur Öffnung, Nutbreite
// Blende: Die Nische endet an einer dünnen Wand mit zwei knappen Ausschnitten
blende_t    = 1.6;               // Wandstärke der Blende
usb_cut     = [14, 8.4, 12.8, 7.6];    // USB-C [Mitte x, Mitte z über Boden, Breite, Höhe]: Stecker mit Umspritzung
sd_cut      = [35.5, 7.9, 14.5, 3.2];  // microSD-Schlitz, gleiche Angaben
sd_nail     = 10;                // Griffmulde für den Fingernagel, Durchmesser

// ---------- Module ----------
clear   = 0.4;          // Spiel je Seite in der Tasche
rim_t   = 1.2;          // Wandstärke der Taschen
// Nach Passprobe 2: diese Taschen innen 0,5 mm enger (0,25 je Seite), Aussenmass bleibt
// Platinen ohne Schraublöcher: siehe "Halter" weiter unten
tight   = ["SD", "INA226", "LM2596", "GPS", "IMU"];   // IMU nach Passprobe Ausbau
tight_d = 0.25;
// Vorne an der Klappe: Rand nicht ganz offen, sondern eine Lippe so hoch wie die Platine.
// Hält die Platine nach vorne, USB-C-Stecker und Karte gehen darüber hinweg.
front_lip = [["ESP32S3", 0.8], ["SD", 1.2]];
// Volles Podest schmaler, damit Lötstellen und Stiftenden der Stiftleisten Platz haben
// [Name, [links, vorne, rechts, hinten]] zusätzlicher Abstand vom Platinenrand
relief = [["ESP32S3", [3.5, 0, 3.5, 0]], ["IMU", [0, 0, 0, 0]]];
rim_h   = 3;            // Höhe der Taschen über Podest/Abstandshalter

// Aussenmasse gemessen, Lochpositionen aus dem Foto (ca. ±0,5 mm).
// Lochkoordinaten: Lochmitte ab linker vorderer Platinenecke.
// Podest: Höhe des Abstandshalters. Ohne Löcher wird daraus ein volles Podest.
// [Name, x, y, Breite, Tiefe, Bauhöhe, Farbe, Podest,
//  [[Loch-x, Loch-y], ...], Vorbohrung, Aussparung ("left"/"right"/"front"/"back"), Aussparungsbreite,
//  optional: weitere Aussparungen [[Seite, Breite, (Mitte ab Platinenecke)], ...], optional: Randhöhe über Podest (Standard rim_h)]
modules_basis = [
  // ESP32-S3 Super Mini: USB-C nach vorne zur Klappe, steht 2 mm über
  // rechts liegt die SD-Tasche, vorne die Wand: Kabel gehen nach hinten und links weg
  ["ESP32S3",  5,    2, 18.0, 23.0,  4, "DimGray",    6, [], 0, "front", 10,
   [["back", 12], ["left", 12]]],
  // microSD: Kartenschlitz nach vorne zur Klappe (Karte steht 2,5 mm über), Löcher M2
  ["SD",      26.5, 2.5, 18.0, 18.0, 3, "Navy",       6, [[1.65, 13.7], [16.35, 13.7]], 1.7, "front", 14.5,
   [["back", 12]]],
  // INA226: Schraubklemme rechts, Löcher Mitte-Mitte ca. 15,2 (aussen 18)
  // Stiftleiste links, Schraubklemme rechts: Aussparungen für die Kabel
  // Dome 4 mm: Beinchen der Schraubklemme stehen unten ca. 3,5 mm vor
  ["INA226",  47,    2, 27.0, 20.0, 12, "Red",        4, [[15.9, 2.4], [15.9, 17.6]], 2.5, "front", 8,
   [["left", 14], ["right", 18], ["back", 8, 4]]],
  // LM2596HVS: IN-Seite vorne, Löcher diagonal
  // IN+/IN- vorne, OUT+/OUT- hinten an den Ecken: breite Aussparungen vorne und hinten
  // Vorne und rechts liegt die Wand an: Kabel zu IN+ und OUT+ über Aussparungen links
  ["LM2596",  92.4,    2, 21.0, 44.0, 14, "RoyalBlue",  3, [[2.4, 7.0], [18.6, 37.0]], 2.5, "front", 17,
   [["back", 17], ["left", 8, 6], ["left", 8, 38]]],
  // Lochraster 20 x 30: D1 und C6 (0,22 uF). Hinten zwei Löcher M2 und S1/Masse, rechts +12V_PROT
  ["SCHUTZ",  54.5, 30.8, 20.0, 30.0, 18, "Peru",      4, [[2, 28], [18, 28]], 1.7, "back", 10,
   [["right", 10, 10]]],
  // Lochraster 20 x 50: Verteiler für Versorgung und Masse. Kabel vorne und hinten
  // Liegt auf vier Eckauflagen (4 mm Luft für Lötstellen), vorne unter Nasen, hinten zwei Klemmen
  ["PERF",     1.7, 35,  50.0, 20.0, 12, "SandyBrown", 4, [], 0, "front", 12,
   [["back", 14, 25], ["back", 8.6, 7.3], ["back", 8.6, 44.3]]],
  // GPS G10A-F30: Antenne nach oben, Stecker nach links
  ["GPS",     85.4, 50.4, 28.0, 28.0, 8, "Green",     0, [], 0, "left", 10, [], 6],
];

// Ausbau: wie basis, rechts 55 mm breiter
modules_neu = [
  // IMU GY-521: Stiftleiste vorne, zwei Löcher 4 mm hinten (1,5 mm Rand, Mitte 3,5 mm). Starr mit M3 verschraubt
  ["IMU",     119.8, 2, 21.0, 16.0,  3, "Gold",       4, [[3.5, 12.5], [17.5, 12.5]], 2.5, "left", 8],
  // Klemmenplatine DS18B20 (G, V, D): 10 mm hoch, darunter ist Platz für die Stiftleiste. M2 in den vier Ecken
  // Löcher ca. 1 mm vom Rand, Durchmesser 3 mm angenommen: Mitte 2,5 mm
  ["TEMP",    119.8, 23, 21.0, 24.0, 12, "Teal",     10, [[2.5, 2.5], [18.5, 2.5], [2.5, 21.5], [18.5, 21.5]], 1.7, "front", 12, [["back", 12]], 1.5],
  // SW3518S ohne Löcher: hinten unter zwei Nasen, vorne zwei Klemmen. Kabel vorne, USB durch die Rückwand
  ["SW3518",  sw_x, sw_y, 18.0, sw_l, 4, "Purple",    sw_z, [], 0, "back", 14.4, [["front", 8]], 0.7],
];
modules_ausbau = concat(modules_basis, modules_neu);


modules = AUS ? modules_ausbau : modules_basis;

// ---------- Halter ----------
// Geschraubte Halter für Platinen ohne Schraublöcher. Koordinaten: Innenraum, z ab Boden.
esp_top   = 6.8;        // Oberseite der ESP-Platine (Podest 6 + Platine 0,8)
usb_h     = 3.2;        // Höhe der USB-C-Buchse über der Platine
perf_top  = 5.6;        // Oberseite Lochraster (Auflage 4 + Platine 1,6)
gps_top   = 8;          // Oberseite der GPS-Antenne
press     = 0.2;        // Vorspannung: Domhöhe liegt so viel tiefer
corner_support = ["PERF", "SCHUTZ", "TEMP", "SW3518"];  // Eckauflagen statt vollem Podest
// Ausbau: Klemmen für SW3518 [Dom x, y, Oberseite Platine, Richtung der Zunge, Zungenbreite]
corner_clamps = AUS ? [[147.1, sw_y - 4.8, sw_top, 1, 2.2], [162.9, sw_y - 4.8, sw_top, 1, 2.2]] : [];
esp_posts  = [[5, 29.2], [27.5, 24.9]];  // M2
perf_posts = [[9, 59.4], [46, 59.4]];    // M3
gps_posts  = [[81.1, 55], [81.1, 73.8]]; // M2
gps_wall   = 115;       // hier endet der GPS-Bügel unter der Rampe
noses      = [[8, 35], [45, 35], [58.5, 30.8], [70.5, 30.8]]; // [Mitte x, Vorderkante y] der Lochrasterplatinen
strap_t    = 2.4;       // Stärke von Klemmen und GPS-Bügeln
esp_strap_t = 3.2;
ties       = [[27, 70.5, 0], [50, 70.5, 0]];
ties_r     = [[130, 62, 0]]; // Ösen für Kabelbinder [x, y, Drehung]

// ---------- Kappen ----------
cable_d   = 6.2;        // Kabelmantel (4 x 0,75 mm²), nachmessen
cap_play  = 0.3;

// ---------- Ableitungen ----------
out_w  = inner_w + 2*wall;
out_d  = inner_d + 2*wall;
base_h = floor_t + inner_h;

fo_x = flap_open[0] + wall;           // Öffnung in Aussenkoordinaten
fo_z = floor_t + flap_open[1];
fo_w = flap_open[2];
fo_h = flap_open[3];
pad_x = fo_x - flap_margin;
pad_z = fo_z - flap_vmarg;
pad_w = fo_w + 2*flap_margin;
pad_h = fo_h + 2*flap_vmarg;
flap_screws = [[fo_x - flap_screw, fo_z + fo_h/2], [fo_x + fo_w + flap_screw, fo_z + fo_h/2]];

$fn = 48;

// Kabelwege der Basis (erzeugt von verdrahtung.py, dort auch geprüft)
include <verdrahtung.scad>

module rrect(w, d, h, r) {
  translate([r, r, 0]) linear_extrude(h)
    offset(r) square([w - 2*r, d - 2*r]);
}

module ring2d(w, d, r, off_in, off_out) {
  difference() {
    offset(off_out) translate([r, r]) offset(r) square([w - 2*r, d - 2*r]);
    offset(off_in)  translate([r, r]) offset(r) square([w - 2*r, d - 2*r]);
  }
}

// Ring um ein Rechteck (für Klappendichtung), in der XZ-Ebene gezeichnet als 2D
module rect_ring2d(w, h, a, b) {
  difference() {
    offset(r = b) square([w, h]);
    offset(r = a) square([w, h]);
  }
}

// Augen seitlich statt diagonal: Klappe bleibt frei, Gehäuse baut in der Tiefe kürzer
boss_pos = [[-boss_r + 1, 1],
            [out_w + boss_r - 1, 1],
            [-boss_r + 1, out_d - 1],
            [out_w + boss_r - 1, out_d - 1],
            // Ausbau: lange Seiten zusätzlich in der Mitte verschraubt, sonst dichtet der Deckel dort nicht
            if (AUS) [104, -boss_r + 1],
            if (AUS) [104, out_d + boss_r - 1]];

module bosses(h) {
  for (p = boss_pos) hull() {
    translate([p[0], p[1], 0]) cylinder(r = boss_r, h = h);
    translate([min(max(p[0], corner_r), out_w - corner_r),
               min(max(p[1], corner_r), out_d - corner_r), 0])
      cylinder(r = boss_r, h = h);
  }
}

module tabs() {
  for (sx = [0, 1]) {
    x0 = sx == 0 ? -tab_len : out_w - corner_r;
    difference() {
      translate([x0, (out_d - tab_w) / 2, 0])
        rrect(tab_len + corner_r, tab_w, tab_t, 3);
      translate([sx == 0 ? -tab_len / 2 : out_w + tab_len / 2, out_d / 2, -1])
        cylinder(d = tab_hole, h = tab_t + 2);
    }
  }
}

function has(list, n) = len([for (e = list) if (e == n) 1]) > 0;

// pos: Mitte der Aussparung ab Platinenecke (undef = Seitenmitte)
module notch(side, nw, ow, od, h, pos) {
  o = clear + rim_t;
  cx = is_undef(pos) ? ow/2 : o + pos;
  cy = is_undef(pos) ? od/2 : o + pos;
  if (side == "front") translate([cx - nw/2, -1, -1]) cube([nw, rim_t + 2, h + 2]);
  if (side == "back")  translate([cx - nw/2, od - rim_t - 1, -1]) cube([nw, rim_t + 2, h + 2]);
  if (side == "left")  translate([-1, cy - nw/2, -1]) cube([rim_t + 2, nw, h + 2]);
  if (side == "right") translate([ow - rim_t - 1, cy - nw/2, -1]) cube([rim_t + 2, nw, h + 2]);
}

module pocket(m) {
  x = m[1] + wall; y = m[2] + wall; w = m[3]; d = m[4];
  so = m[7];
  extra = len(m) > 12 ? m[12] : [];
  rh = len(m) > 13 ? m[13] : rim_h;
  ow = w + 2*(clear + rim_t); od = d + 2*(clear + rim_t); h = rh + so;
  t = len([for (n = tight) if (n == m[0]) 1]) > 0 ? tight_d : 0;
  translate([x - clear - rim_t, y - clear - rim_t, floor_t])
  difference() {
    cube([ow, od, h]);
    translate([rim_t + t, rim_t + t, -1]) cube([w + 2*clear - 2*t, d + 2*clear - 2*t, h + 2]);
    lip = [for (l = front_lip) if (l[0] == m[0]) l[1]];
    if (m[10] == "front" && len(lip) > 0)
      translate([0, 0, so + lip[0] + 1]) notch(m[10], m[11], ow, od, h);
    else
      notch(m[10], m[11], ow, od, h);
    for (n = extra) notch(n[0], n[1], ow, od, h, len(n) > 2 ? n[2] : undef);
  }
  if (has(corner_support, m[0]))
    // SW3518: schmaler, dazwischen sitzt die USB-A-Buchse
    let (cs = m[0] == "SW3518" ? 2.4 : m[0] == "TEMP" ? 4.4 : 3.4, cd = m[0] == "TEMP" ? 4.4 : 3.4)
    for (cx = [0, 1], cy = [0, 1])
      translate([x - clear + cx * (w + 2*clear - cs), y - clear + cy * (d + 2*clear - cd), floor_t]) cube([cs, cd, so]);
  else if (so > 0 && len(m[8]) == 0)
    // volles Podest
    let (rl = [for (q = relief) if (q[0] == m[0]) q[1]], e = len(rl) > 0 ? rl[0] : [0, 0, 0, 0])
      translate([x + 1 + e[0], y + 1 + e[1], floor_t]) cube([w - 2 - e[0] - e[2], d - 2 - e[1] - e[3], so]);
  for (hp = m[8])
    // M2-Dome dünner: Stiftleiste der SD-Platine liegt nahe an den Löchern
    translate([x + hp[0], y + hp[1], floor_t]) cylinder(d = m[9] + (m[9] < 2 ? 2.4 : 3.5), h = so);
}

module pilots(m) {
  for (hp = m[8])
    translate([m[1] + wall + hp[0], m[2] + wall + hp[1], floor_t - 1.5])
      cylinder(d = m[9], h = m[7] + 2);
}

module label(m) {
  rl = [for (q = relief) if (q[0] == m[0]) q[1]];
  e = len(rl) > 0 ? rl[0] : [0, 0, 0, 0];
  lw = m[3] - e[0] - e[2]; ld = m[4] - e[1] - e[3];
  // schmales Podest: Schrift längs drehen
  rot = ld > lw * 1.3;
  len_ = rot ? ld : lw;
  translate([m[1] + wall + e[0] + lw / 2, m[2] + wall + e[1] + ld / 2, floor_t - 0.6])
    rotate(rot ? 90 : 0)
    linear_extrude(1) text(m[0], size = min(3.2, (len_ - 3) / (0.72 * len(m[0]))), halign = "center", valign = "center");
}

// Rahmen der Service-Klappe vor der Vorderwand
module flap_pad_solid() {
  translate([pad_x, -flap_pad, pad_z]) cube([pad_w, flap_pad + 0.01, pad_h]);
}

module flap_cuts() {
  // Nische durch Rahmen und Wand bis zur Blende
  translate([fo_x, -flap_pad - 1, fo_z]) cube([fo_w, flap_pad + 1 + wall - blende_t, fo_h]);
  // Ausschnitte in der Blende
  for (c = [usb_cut, sd_cut])
    translate([c[0] + wall, wall + 1, floor_t + c[1]]) rotate([90, 0, 0]) linear_extrude(blende_t + 2)
      offset(1.2) square([c[2] - 2.4, c[3] - 2.4], center = true);
  translate([sd_cut[0] + wall, wall + 1, floor_t + sd_cut[1] + 1]) rotate([90, 0, 0])
    intersection() {
      cylinder(d = sd_nail, h = blende_t + 2);
      translate([-sd_nail, 0, 0]) cube([2 * sd_nail, sd_nail, blende_t + 2]);
    }
  // Dichtnut im Rahmen
  translate([fo_x, -flap_pad - 0.01, fo_z]) rotate([90, 0, 0]) mirror([0, 0, 1])
    linear_extrude(groove_d) rect_ring2d(fo_w, fo_h, flap_groove[0], flap_groove[0] + flap_groove[1]);
  // Gewindeeinsätze
  for (p = flap_screws)
    translate([p[0], -flap_pad - 1, p[1]]) rotate([-90, 0, 0]) cylinder(d = insert_d, h = insert_h + 1);
}

module shell() {
  difference() {
    union() {
      translate([0, 0, shell_z]) {
        rrect(out_w, out_d, base_h - shell_z, corner_r);
        bosses(base_h - shell_z);
        tabs();
      }
      if (flap) flap_pad_solid();
    }
    // Innenraum
    translate([wall, wall, AUS ? floor_t - tray_t : floor_t]) rrect(inner_w, inner_d, base_h, max(corner_r - wall, 0.5));
    if (AUS) for (p = concat(tray_screws_l, tray_screws_r))
      translate([p[0] + wall + tray_play, p[1] + wall + tray_play, floor_t - tray_t - 3.7]) cylinder(d = 2.5, h = 10);
    // Dichtnut Deckel
    translate([0, 0, base_h - groove_d])
      linear_extrude(groove_d + 1)
        ring2d(out_w, out_d, corner_r, -wall / 2 - groove_w / 2, -wall / 2 + groove_w / 2);
    // Gewindeeinsätze Deckel
    for (p = boss_pos) translate([p[0], p[1], base_h - insert_h]) cylinder(d = insert_d, h = insert_h + 1);
    // Rückwand
    translate([gland_x + wall, out_d - wall - 1, floor_t + gland_z]) rotate([-90, 0, 0]) cylinder(d = gland_d, h = wall + 2);
    translate([vent_x + wall, out_d - wall - 1, floor_t + vent_z]) rotate([-90, 0, 0]) cylinder(d = vent_d, h = wall + 2);
    if (switch) translate([switch_x + wall, out_d - wall, floor_t + switch_z]) {
      translate([-switch_w / 2, -1, -switch_h / 2]) cube([switch_w, wall + 2, switch_h]);
      translate([-switch_rec[0] / 2, -1, -switch_rec[1] / 2]) cube([switch_rec[0], 1 + wall - switch_pan, switch_rec[1]]);
    }
    for (h = extra_holes)
      translate([h[0] + wall, out_d - wall - 1, floor_t + h[1]]) rotate([-90, 0, 0]) cylinder(d = h[2], h = wall + 2);
    if (usb_pd) translate([wall + tray_play, out_d - wall - 1, floor_t]) {
      translate([usb_open[0], 0, usb_open[1]]) cube([usb_open[2] - usb_open[0], wall + 2, usb_open[3] - usb_open[1]]);
      for (p = usb_screws) translate([p[0], 0, p[1]]) rotate([-90, 0, 0]) cylinder(d = 1.7, h = wall + 2);
    }
    // Vorderwand
    if (flap) flap_cuts();
    // Beschriftung im Boden
    // Beschriftung nur, wo kein volles Podest darüber liegt
    if (!AUS) for (m = modules) if (!(m[7] > 0 && len(m[8]) == 0) || has(corner_support, m[0])) label(m);
  }
}

// Ausschnitt für beide USB-Stecker (x, z ab Innenraum), off = Spiel
module usb_pd_2d(off) {
  offset(delta = off) union() {
    translate([sw_x + 9 + usb_c_off, sw_top + 1.6]) offset(r = 1.5) square([usb_c_cut[0] - 3, usb_c_cut[1] - 3], center = true);
    translate([sw_x + 9, sw_z - 3]) offset(r = 1) square([usb_a_cut[0] - 2, usb_a_cut[1] - 2], center = true);
  }
}

// Stopfen für den Ladeport, solange kein Kabel steckt (Spritzschutz, nicht dicht)
module usb_cap() {
  translate([-(sw_x + 9), -8.5, 0]) {
    linear_extrude(2) offset(r = 2) usb_pd_2d(0);
    linear_extrude(2 + 2.8) usb_pd_2d(-0.2);
    translate([sw_x + 9 - 5, -3, 0]) cube([10, 4, 2]);   // Griff
  }
}

// Nase über einer Platinenkante, 45 Grad. dir 1: Platine liegt hinten (+y), -1: vorne
module nose(x, y, w, top, dir) {
  translate([x - w/2, y, 0]) rotate([90, 0, 90]) linear_extrude(w) scale([dir, 1])
    polygon([[0, 0], [rim_t, 0], [rim_t, top - 0.2], [rim_t + 1.4, top + 1.2], [rim_t + 1.4, top + 2.2], [0, top + 2.2]]);
}

// Ausbau: Dome, Nasen und Auflage für IMU, TEMP, SW3518
module mounts_ausbau() {
  for (c = corner_clamps) post(c, 6.4, c[2] - press, 2.5);
  for (x = [sw_x + 0.8, sw_x + 17.2]) nose(x, sw_y + sw_l + clear + rim_t, 2.4, sw_top, -1);
  // Stütze hinter den dünnen GPS-Rampen des linken Einsatzes
  for (p = gps_posts) translate([115.8, p[1] - 4, 0]) cube([1.8, 8, gps_top - press + strap_t + 2]);
  // Auflage unter der IMU hinter der Stiftleiste
  translate([119.8 + 5, 2 + 3.2, 0]) cube([11, 2, 4]);
}

// Dome, Nasen und Rampen für die Halter
module mounts() {
  translate([wall, wall, floor_t]) {
    for (p = esp_posts) post(p, 5.2, esp_top + usb_h - press, 1.7);
    for (p = perf_posts) post(p, 6.4, perf_top - press, 2.5);
    for (p = gps_posts) post(p, 5.2, gps_top - press, 1.7);
    // Nasen über der Vorderkante der Lochrasterplatine, 45 Grad (ohne Stützen druckbar)
    for (n = noses) translate([n[0] - 4, n[1] - clear - rim_t, 0]) rotate([90, 0, 90]) linear_extrude(8)
      polygon([[0, 0], [rim_t, 0], [rim_t, perf_top - 0.2], [rim_t + 1.4, perf_top + 1.2], [rim_t + 1.4, perf_top + 2.2], [0, perf_top + 2.2]]);
    // Rampe an der rechten Wand: darunter greift das abgeschrägte Ende der GPS-Bügel
    for (p = gps_posts) translate([gps_wall, p[1] + 4, 0]) rotate([90, 0, 0]) linear_extrude(8) {
      zt = gps_top - press + strap_t;
      polygon([[0.5, 0], [0, 0], [0, zt - 1.4], [-1.6, zt + 0.2], [-1.6, zt + 2], [0.5, zt + 2]]);
    }
  }
}

module post(p, d, h, hole) {
  translate([p[0], p[1], 0]) difference() {
    cylinder(d = d, h = h);
    translate([0, 0, max(h - 8, 0.6)]) cylinder(d = hole, h = 10);
  }
}

module tie_loops(list = ties) {
  for (t = list) translate([t[0] + wall, t[1] + wall, floor_t]) rotate(t[2]) difference() {
    translate([-5, -2.5, 0]) cube([10, 5, 4.5]);
    translate([-2.5, -3, -0.01]) cube([5, 6, 2.5]);
  }
}

module base() {
  difference() {
    union() {
      shell();
      if (!AUS) {
        for (m = modules) pocket(m);
        mounts();
        tie_loops();
      }
    }
    if (!AUS) for (m = modules) pilots(m);
    // Taschenränder dürfen die Klappenöffnung nicht verdecken
    if (flap) translate([fo_x, wall - 0.01, fo_z]) cube([fo_w, 2, fo_h]);
  }
}

// Einsatz mit Modultaschen (Ausbau). Koordinaten wie im Gehäuse der Basis
module tray(right) {
  mods = right ? modules_neu : modules_basis;
  x0 = right ? tray_split[1] : 0;
  x1 = right ? 170 : tray_split[0];
  scr = right ? tray_screws_r : tray_screws_l;
  difference() {
    union() {
      translate([wall + x0, wall, floor_t - tray_t]) cube([x1 - x0, 80, tray_t]);
      for (m = mods) pocket(m);
      if (right) translate([wall, wall, floor_t]) mounts_ausbau(); else mounts();
      tie_loops(right ? ties_r : ties);
      for (p = scr) translate([p[0] + wall, p[1] + wall, floor_t - 0.01]) cylinder(d = 8, h = 1.2);
    }
    for (m = mods) pilots(m);
    for (p = scr) translate([p[0] + wall, p[1] + wall, 0]) cylinder(d = screw_d, h = 10);
    for (m = mods)
      if (m[7] > 0 && len(m[8]) == 0 && !has(corner_support, m[0])) translate([0, 0, m[7]]) label(m);
      else label(m);
    if (!right) {
      wiring_engrave();
      translate([fo_x, wall - 0.01, fo_z]) cube([fo_w, 2, fo_h]);
    }
  }
}

// Blende für den Ladeport: von aussen in die Rückwand, Flansch auf dem Druckbett
module usb_panel() {
  difference() {
    union() {
      translate([usb_flange[0], usb_flange[1], 0]) cube([usb_flange[2] - usb_flange[0], usb_flange[3] - usb_flange[1], 2]);
      translate([usb_open[0] + 0.2, usb_open[1] + 0.2, 0]) cube([usb_open[2] - usb_open[0] - 0.4, usb_open[3] - usb_open[1] - 0.4, 2 + 3]);
    }
    translate([0, 0, -1]) linear_extrude(10) usb_pd_2d(0);
    for (p = usb_screws) translate([p[0], p[1], -1]) cylinder(d = 2.4, h = 10);
  }
}

module flap_part() {
  // Druck: Aussenseite auf dem Bett, Zunge oben
  difference() {
    union() {
      translate([0, 0, 0]) cube([pad_w, pad_h, flap_t]);
      // Dichtzunge
      translate([flap_margin, flap_vmarg, flap_t])
        linear_extrude(tongue_h)
          rect_ring2d(fo_w, fo_h, flap_groove[0] + (flap_groove[1] - tongue_w) / 2,
                      flap_groove[0] + (flap_groove[1] + tongue_w) / 2);
      // Griffleiste
      translate([pad_w / 2 - 10, -4, 0]) cube([20, 4.01, flap_t]);
    }
    for (p = flap_screws) {
      translate([p[0] - pad_x, p[1] - pad_z, -1]) cylinder(d = screw_d, h = flap_t + 2);
      translate([p[0] - pad_x, p[1] - pad_z, -1]) cylinder(d = screw_head, h = 1 + 1.2);
    }
  }
}

module test_plate() {
  difference() {
    union() {
      translate([wall, wall, floor_t - 1.2]) cube([inner_w, inner_d, 1.2]);
      for (m = modules) pocket(m);
      mounts();
    }
    for (m = modules) pilots(m);
    // Namen eingraviert, damit klar ist, welche Tasche wofür ist
    for (m = modules)
      if (m[7] > 0 && len(m[8]) == 0 && !has(corner_support, m[0])) translate([0, 0, m[7]]) label(m);
      else label(m);
    // Verdrahtung als Rillen mit Beschriftung (nur Basis)
    if (!AUS) wiring_engrave();
  }
}

module wiring_engrave() {
  translate([wall, wall, floor_t - 0.6]) {
    for (rt = wiring_routes) {
      pts = rt[1];
      for (i = [0 : len(pts) - 2])
        hull() {
          translate(pts[i])     cylinder(d = wiring_groove, h = 1, $fn = 12);
          translate(pts[i + 1]) cylinder(d = wiring_groove, h = 1, $fn = 12);
        }
    }
    for (lb = wiring_labels)
      translate([lb[1], lb[2], 0]) rotate(lb[3]) linear_extrude(1)
        text(lb[0], size = lb[4], halign = "center", valign = "center");
  }
}

// ---------- Halter (eigene Druckteile, hier in Einbaulage) ----------
module bar2d(a, b, d) { hull() { translate(a) circle(d = d); translate(b) circle(d = d); } }

// ESP32: Bügel hinter der Platine, Zunge zwischen den Stiftleisten bis auf die USB-Buchse,
// zwei Füsse neben der Chip-Antenne. Schrauben sitzen seitlich, weg von der Antenne.
module esp_strap() {
  z = esp_top + usb_h - press;
  difference() {
    union() {
      translate([0, 0, z]) linear_extrude(esp_strap_t) {
        bar2d(esp_posts[0], [14, 29.2], 5.6);
        bar2d([14, 29.2], [22.5, 29.2], 5.6);
        bar2d([22.5, 29.2], esp_posts[1], 5.6);
        translate([11, 1]) square([6, 28]);
        translate([8, 22.6]) square([12, 6]);
      }
      for (x = [8, 18.2]) translate([x, 22.6, esp_top - 0.1]) cube([1.8, 2.2, z - esp_top + 0.2]);
    }
    for (p = esp_posts) translate([p[0], p[1], z - 1]) cylinder(d = 2.4, h = 10);
  }
}

module perf_clamp(p) {
  difference() {
    translate([0, 0, perf_top - press]) linear_extrude(strap_t) union() {
      translate(p) circle(d = 7.6);
      translate([p[0] - 3.8, 52.5]) square([7.6, p[1] - 52.5]);
    }
    translate([p[0], p[1], 0]) cylinder(d = screw_d, h = 20);
  }
}

module gps_strap(p) {
  z = gps_top - press; e = gps_wall - 0.3;
  difference() {
    translate([0, 0, z]) linear_extrude(strap_t) union() {
      translate(p) circle(d = 6);
      translate([p[0], p[1] - 3]) square([e - p[0], 6]);
    }
    translate([p[0], p[1], 0]) cylinder(d = 2.4, h = 20);
    // Schräge am Ende, passt unter die Rampe
    translate([e, p[1] + 4, z + strap_t]) rotate([90, 0, 0]) linear_extrude(8) polygon([[0.1, 0.1], [-1.6, 0.1], [-1.6, 0], [0, -1.6], [0.1, -1.6]]);
  }
}

// Klemme mit schmaler Zunge: drückt nur auf die Platinenecke
module corner_clamp(c) {
  difference() {
    translate([0, 0, c[2] - press]) linear_extrude(strap_t) {
      translate([c[0], c[1]]) circle(d = 6.4);
      translate([c[0] - c[4]/2, c[3] > 0 ? c[1] : c[1] - 7.4]) square([c[4], 7.4]);
    }
    translate([c[0], c[1], 0]) cylinder(d = screw_d, h = 30);
  }
}

module halter_assembly() {
  translate([wall, wall, floor_t]) {
    esp_strap();
    for (p = perf_posts) perf_clamp(p);
    for (p = gps_posts) gps_strap(p);
    for (c = corner_clamps) corner_clamp(c);
  }
}

// Druckplatte: flache Seite auf dem Bett, ohne Stützen
module halter_plate() {
  translate([0, 0, esp_top + usb_h - press + esp_strap_t]) mirror([0, 0, 1]) esp_strap();
  for (i = [0, 1]) translate([36 + i * 11 - perf_posts[i][0], -50, -(perf_top - press)]) perf_clamp(perf_posts[i]);
  for (i = [0, 1]) translate([36 - gps_posts[i][0], 20 + i * 11 - gps_posts[i][1], -(gps_top - press)]) gps_strap(gps_posts[i]);
  for (i = [0 : 1 : len(corner_clamps) - 1]) let (c = corner_clamps[i])
    translate([62 + i * 11 - c[0], -c[1], -(c[2] - press)]) corner_clamp(c);
}

// ---------- Kappen für die M12-Löcher der Rückwand ----------
// Flansch aussen (auf dem Bett), Rastwulst greift hinter die Wand.
module cap_shaft(tail) {
  d = gland_d - cap_play;
  cylinder(d = 18, h = 2);
  cylinder(d = d, h = 2 + wall + 0.2);
  translate([0, 0, 2 + wall + 0.2]) {
    cylinder(d1 = d, d2 = d + 0.9, h = 0.5);
    translate([0, 0, 0.5]) cylinder(d1 = d + 0.9, d2 = d - 1, h = 1.4);
    if (tail) translate([0, 0, 1.9]) difference() {
      cylinder(d = d - 1, h = 7);
      // Nut für den Kabelbinder: klemmt die Hälften auf das Kabel
      translate([0, 0, 2]) difference() { cylinder(d = 20, h = 3); cylinder(d = d - 2.6, h = 3); }
    }
  }
}

module cap_blind() {
  difference() {
    cap_shaft(false);
    translate([0, 0, 2]) cylinder(d = gland_d - 4, h = 20);
    for (a = [0, 90]) rotate(a) translate([-10, -0.6, 3]) cube([20, 1.2, 20]);
  }
}

// Zwei gleiche Hälften, werden um das Kabel gelegt
module cap_cable_half() {
  difference() {
    cap_shaft(true);
    translate([0, 0, -1]) cylinder(d = cable_d, h = 30);
    translate([-15, -30 + 0.2, -1]) cube([30, 30, 30]);
  }
}

module caps_plate() {
  for (i = [0, 1]) translate([9 + i * 21, 9, 0]) cap_blind();
  for (i = [0, 1]) translate([9 + i * 21, 21, 0]) cap_cable_half();
}

module lid() {
  difference() {
    union() {
      rrect(out_w, out_d, lid_t, corner_r);
      bosses(lid_t);
      translate([0, 0, lid_t])
        linear_extrude(tongue_h)
          ring2d(out_w, out_d, corner_r, -wall / 2 - tongue_w / 2, -wall / 2 + tongue_w / 2);
    }
    for (p = boss_pos) {
      translate([p[0], p[1], -1]) cylinder(d = screw_d, h = lid_t + 2);
      translate([p[0], p[1], -1]) cylinder(d = screw_head, h = 1 + 1.2);
    }
    // Schaltplan auf der Innenseite (oben beim Druck), lesbar beim Blick in den abgenommenen Deckel
    translate([(out_w - (AUS ? 162 : 100)) / 2, (out_d - 70) / 2, lid_t - 0.6])
      linear_extrude(1) { lid_schematic(); if (AUS) translate([108, 0]) lid_schematic_ausbau(); }
    g = modules[search(["GPS"], modules, 1, 0)[0]];
    translate([g[1] + wall + g[3] / 2, out_d - (g[2] + wall + g[4] / 2), -0.01])
      mirror([0, 1, 0]) linear_extrude(0.6)
        text("GPS", size = 6, halign = "center", valign = "center");
  }
}

// ---------- Schaltplan für die Deckel-Innenseite (2D, 100 × 70 mm) ----------
sch_font = "Liberation Sans:style=Bold";
sch_line = 0.7;

module sch_text(t, x, y, size = 2.6, ha = "left") {
  translate([x, y]) text(t, size = size, font = sch_font, halign = ha, valign = "center");
}
module sch_box(t, x, y, w, h = 7.5) {
  difference() {
    translate([x, y - h / 2]) square([w, h]);
    translate([x + sch_line, y - h / 2 + sch_line]) square([w - 2 * sch_line, h - 2 * sch_line]);
  }
  sch_text(t, x + w / 2, y, 2.6, "center");
}
// Pfeil von (x1,y1) nach (x2,y2), waagrecht oder senkrecht
module sch_arrow(x1, y1, x2, y2) {
  hull() { translate([x1, y1]) circle(d = sch_line, $fn = 8); translate([x2, y2]) circle(d = sch_line, $fn = 8); }
  a = atan2(y2 - y1, x2 - x1);
  translate([x2, y2]) rotate(a) polygon([[0, 0], [-2.2, 1.2], [-2.2, -1.2]]);
}

module lid_schematic() {
  sch_text("DRIVE NOW WHERE  -  BLACKBOX", 0, 67, 3.2);
  // Versorgung: oben links nach rechts, dann unten zurück zum ESP
  ya = 57; yb = 44;
  sch_box("12V KEY", 0, ya, 18.5);
  sch_arrow(18.5, ya, 23.5, ya);
  sch_box("F 5A", 24, ya, 12);
  sch_arrow(36, ya, 42.5, ya);
  sch_box("S1", 43, ya, 9);
  sch_arrow(52, ya, 58.5, ya);
  sch_box("D1 1N4007", 59, ya, 22);
  sch_arrow(70, ya - 3.75, 70, yb + 4.5);
  sch_box("INA226", 60, yb, 20);
  sch_arrow(60, yb, 52.5, yb);
  sch_box("LM2596 5,1V", 23.5, yb, 29);
  sch_arrow(23.5, yb, 19.5, yb);
  sch_box("ESP 5V", 0, yb, 19);
  sch_text("IN+ > IN-", 82, yb, 2.2);
  sch_text("GND: alles zum Masse-Stern (Lochraster 20x50)", 0, 35, 2.4);
  sch_text("LM2596 vor dem Anschliessen auf 5,1 V stellen", 0, 31, 2.4);
  translate([0, 28]) square([100, sch_line]);
  // Pinbelegung ESP32-S3 Super Mini
  pins1 = ["IO1  INA ALERT", "IO2  IMU INT", "IO4  RPM PC817", "IO5  GPS TX", "IO6  GPS RX", "IO7  DS18B20"];
  pins2 = ["IO8  I2C SDA", "IO9  I2C SCL", "IO10 SD CS", "IO11 SD MOSI", "IO12 SD SCK", "IO13 SD MISO"];
  for (i = [0 : 5]) {
    sch_text(pins1[i], 0, 24.5 - i * 3.7, 2.5);
    sch_text(pins2[i], 52, 24.5 - i * 3.7, 2.5);
  }
  sch_text("I2C: INA 0x40  MPU 0x68  OLED 0x3C", 0, 1.2, 2.5);
}

// Rechter Block, nur Ausbau (54 × 70 mm)
module lid_schematic_ausbau() {
  translate([-4, 0]) square([sch_line, 69]);
  sch_text("AUSBAU", 0, 67, 3.2);
  sch_box("S1", 0, 57, 9);
  sch_arrow(9, 57, 13.5, 57);
  sch_box("D5", 14, 57, 9);
  sch_arrow(23, 57, 27.5, 57);
  sch_box("SW3518S", 28, 57, 21);
  sch_box("LM2596", 0, 44, 18);
  sch_arrow(18, 44, 22.5, 44);
  sch_box("D6", 23, 44, 9);
  sch_arrow(32, 44, 36.5, 44);
  sch_box("ESP 5V", 37, 44, 17);
  sch_text("D5 TSF20H150C   D6 1N5817", 0, 35, 2.4);
  translate([0, 28]) square([54, sch_line]);
  t = ["IMU/OLED: 3V3 GND IO8 IO9", "DS18B20: G  V=3V3  D=IO7", "D-V: 4,7k", "PC817: 4=IO4  3=GND",
       "IO4-3V3: 10k", "PC817: 1=Gelb+R1  2=Gelb", "1N914: Ring an 1"];
  for (i = [0 : 6]) sch_text(t[i], 0, 24.5 - i * 3.7, 2.4);
}

module dummies() {
  for (m = modules)
    color(m[6], 0.9) translate([m[1] + wall, m[2] + wall, floor_t + m[7]]) cube([m[3], m[4], m[5]]);
}

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "flap") flap_part();
else if (part == "halter") halter_plate();
else if (part == "kappen") caps_plate();
else if (part == "usbkappe") usb_cap();
else if (part == "usbblende") translate([-usb_flange[0], -usb_flange[1], 0]) usb_panel();
else if (part == "einsatz_links") translate([-wall, -wall, tray_t - floor_t]) tray(false);
else if (part == "einsatz_rechts") translate([-wall - tray_split[1], -wall, tray_t - floor_t]) tray(true);
else if (part == "test") translate([0, 0, -(floor_t - 1.2)]) test_plate();
else {
  color("Gainsboro") base();
  o = AUS ? tray_play : 0;
  translate([o, o, 0]) { dummies(); color("Orange") halter_assembly(); }
  if (AUS) {
    translate([o, o, 0]) { color("LightBlue") tray(false); color("PaleGreen") tray(true); }
    color("Orange") translate([wall + o, out_d + 2, floor_t]) rotate([90, 0, 0]) usb_panel();
  }
  // Klappe abgenommen vor der Öffnung
  color("Orange", 0.8)
    translate([pad_x, -flap_pad - 25 - flap_t - tongue_h, pad_z])
      multmatrix([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) flap_part();
  // Deckel abgehoben
  color("LightSteelBlue", 0.35)
    translate([0, out_d, base_h + 25]) mirror([0, 1, 0])
      translate([0, 0, lid_t + tongue_h]) mirror([0, 0, 1]) lid();
}
