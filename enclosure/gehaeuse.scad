// Drive NoW where – Gehäuse für den Motorrad-Boardcomputer
// OpenSCAD, parametrisch. Masse in mm.
//
// Export:
//   openscad -D 'part="base"' -o stl/gehaeuse_unterteil.stl gehaeuse.scad
//   openscad -D 'part="lid"'  -o stl/gehaeuse_deckel.stl    gehaeuse.scad
//
// Die Modulmasse stammen aus einem Foto auf Schneidematte (Genauigkeit ca. ±0,5 mm).
// Vor dem Druck mit dem Messschieber nachmessen und in `modules` anpassen.

part = "assembly";      // "base", "lid", "assembly"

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
vent_d    = 12.2;       // M12 Druckausgleichselement
vent_y    = 58;
vent_z    = 20;
button    = false;      // Taster in der Vorderwand
button_d  = 12.2;
button_x  = 70;
button_z  = 18;

// ---------- Module ----------
clear   = 0.4;          // Spiel je Seite in der Tasche
rim_t   = 1.2;          // Wandstärke der Taschen
rim_h   = 3;            // Höhe der Taschen

// [Name, x, y, Breite, Tiefe, Bauhöhe (nur Vorschau), Farbe]
modules = [
  ["LATCH",    9,  3, 40.0, 30.0, 14, "SandyBrown"],   // Lochraster: Schutz + Latch
  ["INA226",  56,  3, 27.0, 22.0, 11, "Red"],          // inkl. Schraubklemme
  ["LM2596",  93.5, 3, 21.3, 43.2, 14, "RoyalBlue"],    // hochkant
  ["ESP32S3",  9, 38, 22.6, 18.2,  5, "DimGray"],
  ["SD",      36, 38, 20.8, 18.4,  4, "Navy"],
  ["GPS",     61, 32, 28.3, 28.0,  9, "Green"],        // Antenne nach oben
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
  translate([x - clear - rim_t, y - clear - rim_t, floor_t])
  difference() {
    cube([w + 2*(clear + rim_t), d + 2*(clear + rim_t), rim_h]);
    translate([rim_t, rim_t, -1]) cube([w + 2*clear, d + 2*clear, rim_h + 2]);
    // Griffmulde zum Herausheben
    translate([(w + 2*(clear + rim_t)) / 2 - 4, -1, -1]) cube([8, rim_t + 2, rim_h + 2]);
  }
}

module label(m) {
  translate([m[1] + wall + m[3] / 2, m[2] + wall + m[4] / 2, floor_t - 0.6])
    linear_extrude(1) text(m[0], size = 3.5, halign = "center", valign = "center");
}

module base() {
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
    // Druckausgleich rechts
    translate([out_w - wall - 1, vent_y + wall, floor_t + vent_z]) rotate([0, 90, 0]) cylinder(d = vent_d, h = wall + 2);
    // Taster vorne
    if (button)
      translate([button_x + wall, -1, floor_t + button_z]) rotate([-90, 0, 0]) cylinder(d = button_d, h = wall + 2);
    // Beschriftung im Boden
    for (m = modules) label(m);
  }
  for (m = modules) pocket(m);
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
    color(m[6], 0.9) translate([m[1] + wall, m[2] + wall, floor_t]) cube([m[3], m[4], m[5]]);
}

if (part == "base") base();
else if (part == "lid") lid();
else {
  color("Gainsboro") base();
  dummies();
  // Deckel abgehoben und umgedreht darüber
  color("LightSteelBlue", 0.35)
    translate([0, out_d, base_h + 25]) mirror([0, 1, 0]) rotate([0, 0, 0])
      translate([0, 0, lid_t + tongue_h]) mirror([0, 0, 1]) lid();
}
