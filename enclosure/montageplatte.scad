// Drive NoW where – Montageplatte (Blackbox + Sicherungskasten + XT60-Halter) und XT60-Halter
// OpenSCAD, parametrisch. Masse in mm.
//
// Export:
//   openscad -D 'part="plate"' -o stl/montageplatte.stl montageplatte.scad
//   openscad -D 'part="xt60"'  -o stl/xt60_halter.stl  montageplatte.scad
//   openscad -D 'variant="ausbau"' -D 'part="plate"' -o stl/ausbau/montageplatte.stl montageplatte.scad
//
// Alle Schrauben von oben, Muttern sitzen unten in Sechskant-Taschen (Platte liegt plan auf).

part = "assembly";      // "plate", "xt60", "assembly"
variant = "basis";      // "basis" oder "ausbau" (grössere Blackbox, siehe gehaeuse.scad)

$fn = 48;

// ---------- Platte ----------
plate_t   = 5;
margin    = 8;
corner_r  = 6;

// ---------- Blackbox (Werte aus gehaeuse.scad) ----------
box_w      = variant == "ausbau" ? 177 : 121.4;   // out_w
box_d      = variant == "ausbau" ? 87 : 86.4;      // out_d
box_tab_x  = [-7, box_w + 7];   // Lochmitten der Laschen relativ zur Gehäuseecke
box_tab_y  = box_d / 2;
box_ext    = [-14, -9, box_w + 28, box_d + 18];  // Umriss inkl. Laschen und Deckelaugen [x, y, w, d]
box_boss_h = 6;         // Dome unter den Laschen (Platz für Gummischeiben)
box_boss_d = 18;
m6_hole    = 6.5;
m6_nut     = 10.3;      // Schlüsselweite + Spiel
m6_nut_h   = 5.2;

// ---------- Sicherungskasten (gemessen) ----------
fb_w      = 120;
fb_d      = 50;
fb_h      = 30;         // nur Vorschau
fb_holes  = [103, 33];  // Lochabstand X, Y
m4_hole   = 4.5;
m4_nut    = 7.3;
m4_nut_h  = 3.4;

// ---------- XT60-Halter ----------
xb_w      = 24;         // Fuss in X
xb_d      = 40;         // Fuss in Y
xb_t      = 4;
xb_up_h   = 32;         // Höhe der Stirnwand inkl. Fuss
xb_up_t   = 4;
xb_holes  = [[8, 10], [8, 30]];     // M4 im Fuss (frei von Rippen und Steckerkörper)
xt60_cut  = [16.2, 8.8];            // Ausschnitt Steckerkörper (Y, Z): liegt quer wie der Flansch, Pins nebeneinander
xt60_pitch = 27;                    // Flanschlöcher
xt60_hole = 3.2;                    // M3
xt60_z    = 18;                     // Mitte über Unterkante

// ---------- Befestigung am Motorrad ----------
mount_hole = 6.5;       // M6 oder Silentblock M6
clamp_slot = [14, 3.5]; // Schlitze für Schlauchschellen / Kabelbinder

// ---------- Anordnung ----------
box_pos = [margin - box_ext[0], margin - box_ext[1]];                 // Gehäuseecke
fb_pos  = [margin, box_pos[1] + box_ext[1] + box_ext[3] + margin];    // Sicherungskasten links unten
xb_pos  = [fb_pos[0] + fb_w + 4, fb_pos[1] + 7];                      // XT60-Halter

plate_w = max(box_ext[2] + 2*margin, xb_pos[0] + xb_w + 4);
plate_d = fb_pos[1] + fb_d + 13;

mount_pts = [[6, 6], [plate_w - 6, 6], [6, plate_d - 6], [plate_w - 6, plate_d - 6]];
clamp_x   = [box_pos[0] + 30, box_pos[0] + box_w - 30];
clamp_y   = [box_pos[1] + 20, box_pos[1] + box_d - 20];

module rrect(w, d, h, r) {
  translate([r, r, 0]) linear_extrude(h) offset(r) square([w - 2*r, d - 2*r]);
}

module nut_trap(af, h) {
  // Sechskant mit Schlüsselweite af, von unten
  translate([0, 0, -0.01]) cylinder(d = af / cos(30), h = h, $fn = 6);
}

function fb_hole_pts() = [for (sx = [-1, 1], sy = [-1, 1])
  [fb_pos[0] + fb_w / 2 + sx * fb_holes[0] / 2, fb_pos[1] + fb_d / 2 + sy * fb_holes[1] / 2]];

function box_hole_pts() = [for (tx = box_tab_x) [box_pos[0] + tx, box_pos[1] + box_tab_y]];

function xb_hole_pts() = [for (h = xb_holes) [xb_pos[0] + h[0], xb_pos[1] + h[1]]];

module plate() {
  difference() {
    union() {
      rrect(plate_w, plate_d, plate_t, corner_r);
      for (p = box_hole_pts()) translate([p[0], p[1], 0]) cylinder(d = box_boss_d, h = plate_t + box_boss_h);
    }
    // Blackbox M6
    for (p = box_hole_pts()) translate([p[0], p[1], 0]) {
      translate([0, 0, -1]) cylinder(d = m6_hole, h = plate_t + box_boss_h + 2);
      nut_trap(m6_nut, m6_nut_h);
    }
    // Sicherungskasten M4
    for (p = fb_hole_pts()) translate([p[0], p[1], 0]) {
      translate([0, 0, -1]) cylinder(d = m4_hole, h = plate_t + 2);
      nut_trap(m4_nut, m4_nut_h);
    }
    // XT60-Halter M4
    for (p = xb_hole_pts()) translate([p[0], p[1], 0]) {
      translate([0, 0, -1]) cylinder(d = m4_hole, h = plate_t + 2);
      nut_trap(m4_nut, m4_nut_h);
    }
    // Befestigung am Motorrad
    for (p = mount_pts) translate([p[0], p[1], -1]) cylinder(d = mount_hole, h = plate_t + 2);
    // Schlitze für Schlauchschellen (unter der Blackbox, die auf Domen steht)
    for (x = clamp_x, y = clamp_y)
      translate([x - clamp_slot[0] / 2, y - clamp_slot[1] / 2, -1]) cube([clamp_slot[0], clamp_slot[1], plate_t + 2]);
    // Beschriftung
    translate([fb_pos[0] + fb_w / 2, fb_pos[1] + fb_d / 2, plate_t - 0.6])
      linear_extrude(1) text("SICHERUNGEN", size = 5, halign = "center", valign = "center");
    translate([box_pos[0] + box_w / 2, box_pos[1] + box_d / 2, plate_t - 0.6])
      linear_extrude(1) text("BLACKBOX", size = 6, halign = "center", valign = "center");
    translate([box_pos[0] + box_w / 2, margin / 2 + 1, plate_t - 0.6])
      linear_extrude(1) text("VORNE: SD / USB", size = 4, halign = "center", valign = "center");
  }
}

module xt60_bracket() {
  difference() {
    union() {
      cube([xb_w, xb_d, xb_t]);
      // Stirnwand (Stecker zeigt nach +X)
      translate([xb_w - xb_up_t, 0, 0]) cube([xb_up_t, xb_d, xb_up_h]);
      // Seitenrippen
      for (y = [0, xb_d - 3]) translate([0, y, 0])
        hull() {
          cube([xb_w, 3, xb_t]);
          translate([xb_w - xb_up_t, 0, 0]) cube([xb_up_t, 3, xb_up_h - 4]);
        }
    }
    // Ausschnitt XT60
    translate([xb_w - xb_up_t - 1, xb_d / 2 - xt60_cut[0] / 2, xt60_z - xt60_cut[1] / 2])
      cube([xb_up_t + 2, xt60_cut[0], xt60_cut[1]]);
    for (sy = [-1, 1])
      translate([xb_w - xb_up_t - 1, xb_d / 2 + sy * xt60_pitch / 2, xt60_z]) rotate([0, 90, 0]) cylinder(d = xt60_hole, h = xb_up_t + 2);
    // Befestigung M4
    for (h = xb_holes) translate([h[0], h[1], -1]) cylinder(d = m4_hole, h = xb_t + 2);
  }
}

module fuse_box_dummy() {
  color("Black", 0.85) difference() {
    rrect(fb_w, fb_d, fb_h, 3);
    for (sx = [-1, 1], sy = [-1, 1])
      translate([fb_w / 2 + sx * fb_holes[0] / 2, fb_d / 2 + sy * fb_holes[1] / 2, -1]) cylinder(d = 5, h = fb_h + 2);
  }
}

if (part == "plate") plate();
else if (part == "xt60") xt60_bracket();
else {
  color("SlateGray") plate();
  translate([fb_pos[0], fb_pos[1], plate_t]) fuse_box_dummy();
  color("Gold") translate([xb_pos[0], xb_pos[1], plate_t]) xt60_bracket();
  // Blackbox (vereinfacht)
  color("Gainsboro", 0.9) translate([box_pos[0], box_pos[1], plate_t + box_boss_h]) {
    translate([0, 0, 0]) cube([box_w, box_d, 33.5]);
    for (tx = box_tab_x) translate([tx - 7, box_tab_y - 11, 0]) cube([14, 22, 4]);
  }
}
