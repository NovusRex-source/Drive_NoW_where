// Drive NoW where – Blackbox für den Motorrad-Boardcomputer
// OpenSCAD, parametrisch. Masse in mm.
//
// Export:
//   openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
//   openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
//   openscad -D 'part="flap"' -o stl/gehaeuse_klappe.stl    gehaeuse.scad
//   openscad -D 'part="test"' -o stl/passplatte_test.stl    gehaeuse.scad
//
// Variante "ausbau" (theoretisch, Masse der Erweiterungsmodule geschätzt):
//   openscad -D 'variant="ausbau"' -D 'part="base"' -o stl/ausbau/gehaeuse_unterteil.stl gehaeuse.scad
//
// Vorne:  Service-Klappe für microSD und USB-C des ESP32
// Hinten: Wippschalter, Druckausgleich, Kabelverschraubung, USB-C-Ladeport (PD-Modul)

part = "assembly";      // "base", "lid", "flap", "assembly", "test"
variant = "basis";      // "basis": Grundversion
                        // "ausbau": zusätzlich Lademodul, IMU, Sensoranschlüsse (siehe docs/erweiterungen.md)
AUS = variant == "ausbau";

// ---------- Gehäuse ----------
inner_w   = AUS ? 140 : 117;   // Innenmass X
inner_d   = 80;                // Innenmass Y
inner_h   = 28;         // Innenhöhe Unterteil (Boden bis Dichtkante)
wall      = 3.2;        // Wandstärke (Platz für Dichtnut)
floor_t   = 2.5;        // Bodenstärke
lid_t     = 3;          // Deckelstärke
corner_r  = 4;          // Aussenradius der Ecken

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
gland_x   = 42;            // neben dem Schalter: kurze Wege zu S1 und Masse-Stern
gland_z   = 14;
// Druckausgleichselement M12x1,5
vent_d    = 12.2;
vent_x    = 65;
vent_z    = 18;
// Wippschalter KCD11 (Snap-in): Ausschnitt 10 × 15, Rahmen 15 × 21. Rastnasen brauchen dünne Wand.
switch     = true;
switch_x   = 20;
switch_z   = 15;
switch_w   = 10.1;      // quer (X)
switch_h   = 15.1;      // hoch (Z)
switch_pan = 1.5;       // Wandstärke am Schalter
switch_rec = [12.4, 19]; // innere Aussparung für die Rastnasen (X, Z). Passprobe: 14 hatte je 1 mm Spiel
// USB-C-Ladeport: Ausschnitt für die Buchse des PD-Moduls (Stecker mit Umspritzung passt durch)
usb_pd     = AUS;       // Lademodul SW3518S nur in der Ausbau-Variante
usb_pd_x   = AUS ? 127.5 : 98;
usb_pd_z   = AUS ? 6 : 9;         // Mitte über Boden: Podest 5 + Platine 1,6 + halbe Buchse. Nach Kauf anpassen
usb_pd_cut = [13, 7.5];
// Zusätzliche runde Durchbrüche in der Rückwand [x, z, Durchmesser]
// ausbau: 2. Kabelverschraubung M12 (Temperatur, Drehzahl, Display)
extra_holes = AUS ? [[87, 14, 12.2]] : [];

// ---------- Vorderwand: Service-Klappe ----------
flap        = true;
flap_open   = [10, 4, 36, 12];   // Öffnung [x, z über Boden, Breite, Höhe]
flap_margin = 13;                // Rand des Klappenrahmens links/rechts
flap_vmarg  = 6;                 // Rand oben/unten
flap_pad    = 4;                 // Rahmen steht so weit vor der Wand vor
flap_t      = 3;                 // Klappenstärke
flap_screw  = 8;                 // Schraubenabstand vom Öffnungsrand
flap_groove = [2.5, 2.2];        // Abstand der Nut zur Öffnung, Nutbreite

// ---------- Module ----------
clear   = 0.4;          // Spiel je Seite in der Tasche
rim_t   = 1.2;          // Wandstärke der Taschen
// Nach Passprobe 2: diese Taschen innen 0,5 mm enger (0,25 je Seite), Aussenmass bleibt
tight   = ["SD", "INA226", "LM2596", "GPS"];
tight_d = 0.25;
// Vorne an der Klappe: Rand nicht ganz offen, sondern eine Lippe so hoch wie die Platine.
// Hält die Platine nach vorne, USB-C-Stecker und Karte gehen darüber hinweg.
front_lip = [["ESP32S3", 0.8], ["SD", 1.2]];
// Volles Podest schmaler, damit Lötstellen und Stiftenden der Stiftleisten Platz haben
// [Name, [links, vorne, rechts, hinten]] zusätzlicher Abstand vom Platinenrand
relief = [["ESP32S3", [3.5, 0, 3.5, 0]], ["IMU", [0, 0, 0, 3.5]]];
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
  ["ESP32S3",  8,    2, 18.0, 23.0,  4, "DimGray",    6, [], 0, "front", 10,
   [["back", 12], ["left", 12]]],
  // microSD: Kartenschlitz nach vorne zur Klappe (Karte steht 2,5 mm über), Löcher M2
  ["SD",      29.5, 2.5, 18.0, 18.0, 3, "Navy",       6, [[1.65, 13.7], [16.35, 13.7]], 1.7, "front", 14.5,
   [["back", 12]]],
  // INA226: Schraubklemme rechts, Löcher Mitte-Mitte ca. 15,2 (aussen 18)
  // Stiftleiste links, Schraubklemme rechts: Aussparungen für die Kabel
  // Dome 4 mm: Beinchen der Schraubklemme stehen unten ca. 3,5 mm vor
  ["INA226",  50,    2, 27.0, 20.0, 12, "Red",        4, [[15.9, 2.4], [15.9, 17.6]], 2.5, "front", 8,
   [["left", 14], ["right", 18], ["back", 8, 4]]],
  // LM2596HVS: IN-Seite vorne, Löcher diagonal
  // IN+/IN- vorne, OUT+/OUT- hinten an den Ecken: breite Aussparungen vorne und hinten
  // Vorne und rechts liegt die Wand an: Kabel zu IN+ und OUT+ über Aussparungen links
  ["LM2596",  94,    2, 21.0, 44.0, 14, "RoyalBlue",  3, [[2.4, 7.0], [18.6, 37.0]], 2.5, "front", 17,
   [["back", 17], ["left", 8, 6], ["left", 8, 38]]],
  // Lochraster: Verpolschutz D1, Masse-Stern. Hinten S1 und Masse, rechts +12V_PROT
  ["SCHUTZ",   6,  33,   30.0, 20.0, 14, "SandyBrown", 0, [], 0, "front", 8,
   [["back", 12], ["right", 8, 12]]],
  // GPS G10A-F30: Antenne nach oben
  // GPS 4 mm weiter hinten als zuerst: Platz für den Stecker vorne
  ["GPS",     50,   32, 28.0, 28.0,  8, "Green",      0, [], 0, "front", 10, [], 6],
];

// Ausbau, theoretisch: wie basis, 23 mm breiter. Masse der neuen Module geschätzt, nach Kauf messen
modules_ausbau = concat(modules_basis, [
  // IMU (MPU6050 GY-521) fest auf dem Boden (volles Podest, festschrauben oder kleben)
  ["IMU",     10,   58, 21.0, 16.0,  3, "Gold",       2, [], 0, "right", 6],
  // Lochraster Sensoranschlüsse: PC817 Drehzahl, DS18B20 mit 4,7 kOhm
  ["EXT",     82,   50, 30.0, 20.0, 12, "Tan",        0, [], 0, "left", 8],
  // USB-C-Lademodul SW3518S, Buchse durch die Rückwand
  ["SW3518",  119,  28, 17.0, 50.0, 15, "Purple",     0, [], 0, "back", 12],
]);


modules = AUS ? modules_ausbau : modules_basis;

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

boss_pos = [[-boss_r + 1, -boss_r + 1],
            [out_w + boss_r - 1, -boss_r + 1],
            [-boss_r + 1, out_d + boss_r - 1],
            [out_w + boss_r - 1, out_d + boss_r - 1]];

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
  if (so > 0 && len(m[8]) == 0)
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
  // Öffnung durch Rahmen und Wand
  translate([fo_x, -flap_pad - 1, fo_z]) cube([fo_w, flap_pad + wall + 2, fo_h]);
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
      rrect(out_w, out_d, base_h, corner_r);
      bosses(base_h);
      tabs();
      if (flap) flap_pad_solid();
    }
    // Innenraum
    translate([wall, wall, floor_t]) rrect(inner_w, inner_d, base_h, max(corner_r - wall, 0.5));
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
    if (usb_pd) translate([usb_pd_x + wall, out_d - wall - 1, floor_t + usb_pd_z])
      rotate([-90, 0, 0]) linear_extrude(wall + 2)
        offset(r = 1.5) square([usb_pd_cut[0] - 3, usb_pd_cut[1] - 3], center = true);
    // Vorderwand
    if (flap) flap_cuts();
    // Beschriftung im Boden
    // Beschriftung nur, wo kein volles Podest darüber liegt
    for (m = modules) if (!(m[7] > 0 && len(m[8]) == 0)) label(m);
  }
}

module base() {
  difference() {
    union() {
      shell();
      for (m = modules) pocket(m);
    }
    for (m = modules) pilots(m);
    // Taschenränder dürfen die Klappenöffnung nicht verdecken
    if (flap) translate([fo_x, wall - 0.01, fo_z]) cube([fo_w, 2, fo_h]);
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
    }
    for (m = modules) pilots(m);
    // Namen eingraviert, damit klar ist, welche Tasche wofür ist
    for (m = modules)
      if (m[7] > 0 && len(m[8]) == 0) translate([0, 0, m[7]]) label(m);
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
    translate([(out_w - 100) / 2, (out_d - 70) / 2, lid_t - 0.6])
      linear_extrude(1) lid_schematic();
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
  sch_text("GND: alles zum Masse-Stern (Lochraster)", 0, 35, 2.4);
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

module dummies() {
  for (m = modules)
    color(m[6], 0.9) translate([m[1] + wall, m[2] + wall, floor_t + m[7]]) cube([m[3], m[4], m[5]]);
}

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "flap") flap_part();
else if (part == "test") translate([0, 0, -(floor_t - 1.2)]) test_plate();
else {
  color("Gainsboro") base();
  dummies();
  // Klappe abgenommen vor der Öffnung
  color("Orange", 0.8)
    translate([pad_x, -flap_pad - 25 - flap_t - tongue_h, pad_z])
      multmatrix([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) flap_part();
  // Deckel abgehoben
  color("LightSteelBlue", 0.35)
    translate([0, out_d, base_h + 25]) mirror([0, 1, 0])
      translate([0, 0, lid_t + tongue_h]) mirror([0, 0, 1]) lid();
}
