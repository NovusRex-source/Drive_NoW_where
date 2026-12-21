// Drive NoW where – Gehäuse für den Motorrad-Boardcomputer
// OpenSCAD, parametrisch. Masse in mm.
//
// Export:
//   openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
//   openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
//
// Die Modulmasse stammen aus einem Foto auf Schneidematte (Genauigkeit ca. ±0,5 mm).
// Vor dem Druck mit dem Messschieber nachmessen und in `modules` anpassen.

part = "assembly";      // "base", "lid", "assembly", "test" (dünne Passplatte zum Probedruck)

// ---------- Gehäuse ----------
inner_w   = 117;        // Innenmass X
inner_d   = 68;         // Innenmass Y
inner_h   = 28;         // Innenhöhe Unterteil (Boden bis Dichtkante)
wall      = 3.2;        // Wandstärke (Platz für Dichtnut)
floor_t   = 2.5;        // Bodenstärke
lid_t     = 3;          // Deckelstärke
corner_r  = 4;          // Aussenradius der Ecken

// Dichtung: 2-mm-Rundschnur (Moosgummi/O-Ring-Schnur) oder TPU-Filament 1,75 mm
groove_w  = 2.2;
groove_d  = 2.5;        // 2-mm-Schnur wird mit tongue_h auf ca. 1,5 mm (25 %) gepresst
tongue_w  = 1.2;
tongue_h  = 1.0;

// Deckelschrauben M3 mit Gewindeeinsatz (Heat-Set) im Unterteil
boss_r      = 5;
insert_d    = 4.2;      // Bohrung für M3-Einsatz (Datenblatt des Einsatzes prüfen)
insert_h    = 6;
screw_d     = 3.4;
screw_head  = 6.2;

// Befestigung am Motorrad: Laschen mit Loch für Gummipuffer / Silentblock
tab_len   = 14;
tab_w     = 22;
tab_t     = 4;
tab_hole  = 6.5;

// Wanddurchführungen
gland_d   = 12.2;       // M12x1,5 Kabelverschraubung (Strom, Zündung, Masse)
gland_y   = 18;
gland_z   = 14;
gland2    = true;       // M16 mit 2-Loch-Dichteinsatz für das XT60-Kabel (2 × 12 AWG) zur Batterie
gland2_d  = 16.2;
gland2_y  = 48;
vent_d    = 12.2;       // M12 Druckausgleichselement (Rückwand)
vent_x    = 100;
vent_z    = 20;

// Wippschalter KCD11 (Snap-in) in der rechten Wand: Hauptschalter Dauerplus
// Ausschnitt 10 × 15 mm, Rahmen aussen 15 × 21 mm. Die Rastnasen brauchen eine dünne Wand.
switch     = true;
switch_y   = 54;        // Mitte, Innenmass
switch_z   = 15;        // Mitte über Boden
switch_w   = 10.1;      // Ausschnitt quer (Y)
switch_h   = 15.1;      // Ausschnitt hoch (Z)
switch_pan = 1.5;       // Wandstärke am Schalter
switch_rec = [14, 19];  // innere Aussparung für die Rastnasen (Y, Z)
// XT60E-F (Buchse) in der Rückwand: Flansch 34 × 16, Löcher 27 mm Abstand
xt60       = true;
xt60_x     = 30;        // Mitte, Innenmass
xt60_z     = 15;        // Mitte über Boden
xt60_cut_w = 8.8;       // Ausschnitt für den Steckerkörper (quer)
xt60_cut_h = 16.2;      // Ausschnitt für den Steckerkörper (hoch)
xt60_hole  = 3.2;       // Schraube M3 mit Mutter innen (bei M2,5: 2,7)
xt60_pitch = 27;
button    = false;      // Taster in der Vorderwand
button_d  = 12.2;
button_x  = 70;
button_z  = 18;

// ---------- Module ----------
clear   = 0.4;          // Spiel je Seite in der Tasche
rim_t   = 1.2;          // Wandstärke der Taschen
rim_h   = 3;            // Höhe der Taschen

// Masse gemessen (Messschieber), Lochpositionen aus dem Foto abgeleitet.
// Lochkoordinaten: Mitte des Lochs, bezogen auf die linke vordere Platinenecke.
// [Name, x, y, Breite, Tiefe, Bauhöhe, Farbe, Abstandshalter-Höhe,
//  [[Loch-x, Loch-y], ...], Vorbohrung, Aussparung ("left"/"right"/"front"/"back"), Aussparungsbreite]
modules = [
  // Lochraster: Eingangsschutz + Latch, noch nicht gebaut
  ["LATCH",    9,    3, 40.0, 30.0, 14, "SandyBrown", 0, [], 0, "front", 8],
  // INA226: Schraubklemme rechts, Löcher Mitte-Mitte ca. 15,2 (aussen 18)
  ["INA226",  56,    3, 27.0, 20.0, 12, "Red",        2.5, [[15.9, 2.4], [15.9, 17.6]], 2.5, "front", 8],
  // LM2596HVS: IN-Seite vorne (y=0), Löcher diagonal
  ["LM2596",  93.5,  3, 21.0, 44.0, 14, "RoyalBlue",  3, [[2.4, 7.0], [18.6, 37.0]], 2.5, "front", 8],
  // ESP32-S3 Super Mini: USB-C links, steht 2 mm über
  ["ESP32S3",  9,   38, 23.0, 18.0,  4, "DimGray",    0, [], 0, "left", 10],
  // microSD: Stiftleiste links, Kartenschlitz rechts (Karte steht 2,5 mm über), Löcher M2
  ["SD",      37,   38, 18.0, 18.0,  3, "Navy",       2, [[4.3, 1.65], [4.3, 16.35]], 1.7, "right", 13],
  // GPS G10A-F30: Antenne nach oben
  ["GPS",     61,   32, 28.0, 28.0,  8, "Green",      0, [], 0, "front", 8],
];

// ---------- Ableitungen ----------
out_w = inner_w + 2*wall;
out_d = inner_d + 2*wall;
base_h = floor_t + inner_h;

$fn = 48;

module rrect(w, d, h, r) {
  translate([r, r, 0]) linear_extrude(h)
    offset(r) square([w - 2*r, d - 2*r]);
}

module ring2d(w, d, r, off_in, off_out) {
  // Ring entlang der Wandmitte
  difference() {
    offset(off_out) translate([r, r]) offset(r) square([w - 2*r, d - 2*r]);
    offset(off_in)  translate([r, r]) offset(r) square([w - 2*r, d - 2*r]);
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

module pocket(m) {
  x = m[1] + wall; y = m[2] + wall; w = m[3]; d = m[4];
  so = m[7]; nside = m[10]; nw = m[11];
  ow = w + 2*(clear + rim_t); od = d + 2*(clear + rim_t); h = rim_h + so;
  translate([x - clear - rim_t, y - clear - rim_t, floor_t])
  difference() {
    cube([ow, od, h]);
    translate([rim_t, rim_t, -1]) cube([w + 2*clear, d + 2*clear, h + 2]);
    // Aussparung (Griffmulde, USB-C, SD-Karte)
    if (nside == "front") translate([ow/2 - nw/2, -1, -1]) cube([nw, rim_t + 2, h + 2]);
    if (nside == "back")  translate([ow/2 - nw/2, od - rim_t - 1, -1]) cube([nw, rim_t + 2, h + 2]);
    if (nside == "left")  translate([-1, od/2 - nw/2, -1]) cube([rim_t + 2, nw, h + 2]);
    if (nside == "right") translate([ow - rim_t - 1, od/2 - nw/2, -1]) cube([rim_t + 2, nw, h + 2]);
  }
  // Abstandshalter
  for (hp = m[8])
    translate([x + hp[0], y + hp[1], floor_t]) cylinder(d = m[9] + 3.5, h = so);
}

module pilots(m) {
  for (hp = m[8])
    translate([m[1] + wall + hp[0], m[2] + wall + hp[1], floor_t - 1.5])
      cylinder(d = m[9], h = m[7] + 2);
}

module label(m) {
  translate([m[1] + wall + m[3] / 2, m[2] + wall + m[4] / 2, floor_t - 0.6])
    linear_extrude(1) text(m[0], size = 3.5, halign = "center", valign = "center");
}

module base() {
  difference() {
    union() {
      shell();
      for (m = modules) pocket(m);
    }
    for (m = modules) pilots(m);
  }
}

module test_plate() {
  // Dünne Platte mit allen Taschen und Abstandshaltern zum Prüfen der Passform
  difference() {
    union() {
      translate([wall, wall, floor_t - 1.2]) cube([inner_w, inner_d, 1.2]);
      for (m = modules) pocket(m);
    }
    for (m = modules) pilots(m);
  }
}

module shell() {
  difference() {
    union() {
      rrect(out_w, out_d, base_h, corner_r);
      bosses(base_h);
      tabs();
    }
    // Innenraum
    translate([wall, wall, floor_t]) rrect(inner_w, inner_d, base_h, max(corner_r - wall, 0.5));
    // Dichtnut in der Wandmitte
    translate([0, 0, base_h - groove_d])
      linear_extrude(groove_d + 1)
        ring2d(out_w, out_d, corner_r, -wall / 2 - groove_w / 2, -wall / 2 + groove_w / 2);
    // Gewindeeinsätze
    for (p = boss_pos) translate([p[0], p[1], base_h - insert_h]) cylinder(d = insert_d, h = insert_h + 1);
    // Kabelverschraubung links
    translate([-1, gland_y + wall, floor_t + gland_z]) rotate([0, 90, 0]) cylinder(d = gland_d, h = wall + 2);
    // zweite Kabelverschraubung links
    if (gland2)
      translate([-1, gland2_y + wall, floor_t + gland_z]) rotate([0, 90, 0]) cylinder(d = gland2_d, h = wall + 2);
    // XT60-Ladeport hinten
    if (xt60) translate([xt60_x + wall, out_d - wall - 1, floor_t + xt60_z]) {
      translate([-xt60_cut_w / 2, 0, -xt60_cut_h / 2]) cube([xt60_cut_w, wall + 2, xt60_cut_h]);
      for (sx = [-1, 1]) translate([sx * xt60_pitch / 2, 0, 0]) rotate([-90, 0, 0]) cylinder(d = xt60_hole, h = wall + 2);
    }
    // Druckausgleich hinten
    translate([vent_x + wall, out_d - wall - 1, floor_t + vent_z]) rotate([-90, 0, 0]) cylinder(d = vent_d, h = wall + 2);
    // Wippschalter rechts
    if (switch) translate([out_w - wall, switch_y + wall, floor_t + switch_z]) {
      translate([-1, -switch_w / 2, -switch_h / 2]) cube([wall + 2, switch_w, switch_h]);
      translate([-1, -switch_rec[0] / 2, -switch_rec[1] / 2]) cube([1 + wall - switch_pan, switch_rec[0], switch_rec[1]]);
    }
    // Taster vorne
    if (button)
      translate([button_x + wall, -1, floor_t + button_z]) rotate([-90, 0, 0]) cylinder(d = button_d, h = wall + 2);
    // Beschriftung im Boden
    for (m = modules) label(m);
  }
}

module lid() {
  difference() {
    union() {
      rrect(out_w, out_d, lid_t, corner_r);
      bosses(lid_t);
      // Dichtzunge (zeigt im Druck nach oben, im Einbau nach unten)
      translate([0, 0, lid_t])
        linear_extrude(tongue_h)
          ring2d(out_w, out_d, corner_r, -wall / 2 - tongue_w / 2, -wall / 2 + tongue_w / 2);
    }
    for (p = boss_pos) {
      translate([p[0], p[1], -1]) cylinder(d = screw_d, h = lid_t + 2);
      translate([p[0], p[1], -1]) cylinder(d = screw_head, h = 1 + 1.2);   // Senkung Kopf
    }
    // Hinweis über dem GPS
    g = modules[5];
    translate([g[1] + wall + g[3] / 2, out_d - (g[2] + wall + g[4] / 2), -0.01])
      mirror([0, 1, 0]) linear_extrude(0.6)
        text("GPS", size = 6, halign = "center", valign = "center");
  }
}

module dummies() {
  for (m = modules)
    color(m[6], 0.9) translate([m[1] + wall, m[2] + wall, floor_t + m[7]]) cube([m[3], m[4], m[5]]);
}

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "test") translate([0, 0, -(floor_t - 1.2)]) test_plate();
else {
  color("Gainsboro") base();
  dummies();
  // Deckel abgehoben und umgedreht darüber
  color("LightSteelBlue", 0.35)
    translate([0, out_d, base_h + 25]) mirror([0, 1, 0]) rotate([0, 0, 0])
      translate([0, 0, lid_t + tongue_h]) mirror([0, 0, 1]) lid();
}
