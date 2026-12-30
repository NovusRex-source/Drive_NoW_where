// Drive NoW where – Cockpit-Gehäuse für das 1,3" OLED
// OpenSCAD, parametrisch. Masse in mm, Display gemessen am 30.12.2026.
//
// Export:
//   openscad -D 'part="front"'         -o stl/ausbau/oled_front.stl         oled_gehaeuse.scad
//   openscad -D 'part="back"'          -o stl/ausbau/oled_deckel.stl        oled_gehaeuse.scad
//   openscad -D 'part="back_magnet"'   -o stl/ausbau/oled_deckel_magnet.stl oled_gehaeuse.scad

part = "assembly";      // "front", "back", "back_magnet", "assembly"
$fn = 48;

// ---------- Display (Koordinaten ab linker oberer Platinenecke, Blick auf die Anzeige) ----------
pcb      = [36, 34];
pcb_t    = 1.6;         // angenommen
oled_h   = 4;           // Platine + Glas
hole_in  = 2.5;         // Lochmitte ab Kante: Loch 3 mm, Rand 1 mm
lit      = [1.5, 7, 33, 15.5];  // leuchtende Fläche [links, oben, Breite, Höhe]
lit_play = 0.5;

// ---------- Gehäuse ----------
wall     = 2.4;
front_t  = 2.8;
back_t   = 2.4;
magnet_t = 4.2;         // Deckelstärke mit Magneten
side     = 7.5;         // Platz links/rechts für die Schraubdome
play     = 0.5;
room     = 9;           // Platz hinter der Platine für Lötstellen und Kabel
r        = 4;
pane     = [40, 21, 1.2];       // Vertiefung für eine Scheibe 1 mm (Acryl/PC), mit Silikon eingeklebt
cable_d  = 5;           // Kabel zum Boardcomputer, nach dem Kauf anpassen
magnet   = [10.3, 3.2]; // Scheibenmagnet 10 x 3 mm: Durchmesser und Tiefe mit Spiel

in_w  = pcb[0] + 2*side;
in_h  = pcb[1] + 2*play;
out_w = in_w + 2*wall;
out_h = in_h + 2*wall;
glass = oled_h - pcb_t;
depth = front_t + glass + pcb_t + room;
px = wall + side;       // Platinenecke im Gehäuse
py = wall + play;
screws = [for (x = [wall + 3.4, out_w - wall - 3.4], y = [wall + 3.4, out_h - wall - 3.4]) [x, y]];

module rbox(w, d, h) { translate([r, r, 0]) linear_extrude(h) offset(r) square([w - 2*r, d - 2*r]); }

// Druck: Anzeige auf dem Bett. y zeigt nach unten (Kabelseite), x ist deshalb gespiegelt
module front() {
  translate([out_w, 0, 0]) mirror([1, 0, 0]) difference() {
    union() {
      difference() {
        rbox(out_w, out_h, depth);
        translate([wall, wall, front_t]) cube([in_w, in_h, depth]);
      }
      for (x = [hole_in, pcb[0] - hole_in], y = [hole_in, pcb[1] - hole_in])
        translate([px + x, py + y, front_t - 0.01]) cylinder(d = 4.6, h = glass + 0.01);
      for (s = screws) translate([s[0], s[1], front_t - 0.01]) intersection() {
        cylinder(d = 7.4, h = depth - front_t + 0.01);
        translate([-3.8, -3.8, 0]) cube([7.6, 7.6, depth]);
      }
    }
    // Fenster und Scheibe
    translate([px + lit[0] - lit_play, py + lit[1] - lit_play, -1])
      cube([lit[2] + 2*lit_play, lit[3] + 2*lit_play, front_t + 2]);
    translate([px + lit[0] + lit[2]/2 - pane[0]/2, py + lit[1] + lit[3]/2 - pane[1]/2, -0.01])
      cube([pane[0], pane[1], pane[2]]);
    // Display M2 x 6, Deckel M3 x 8, selbstschneidend
    for (x = [hole_in, pcb[0] - hole_in], y = [hole_in, pcb[1] - hole_in])
      translate([px + x, py + y, front_t + glass - 4.5]) cylinder(d = 1.7, h = 10);
    for (s = screws) translate([s[0], s[1], depth - 9]) cylinder(d = 2.5, h = 10);
    // Kabel nach unten
    translate([out_w/2, out_h - wall - 1, depth - room/2]) rotate([-90, 0, 0]) cylinder(d = cable_d, h = wall + 2);
  }
}

// Druck: Aussenseite auf dem Bett
module back(mag) {
  t = mag ? magnet_t : back_t;
  difference() {
    union() {
      rbox(out_w, out_h, t);
      // Zentrierrand zwischen den Schraubdomen
      translate([wall + 7.4, wall + 0.25, t - 0.01]) difference() {
        cube([in_w - 14.8, in_h - 0.5, 1.5]);
        translate([1.2, 1.2, -1]) cube([in_w - 17.2, in_h - 2.9, 4]);
      }
    }
    for (s = screws) {
      translate([s[0], s[1], -1]) cylinder(d = 3.4, h = t + 2);
      translate([s[0], s[1], -0.01]) cylinder(d1 = 6.6, d2 = 3.4, h = 1.7);   // Senkkopf
    }
    // Magnete von innen einkleben, aussen bleibt 1 mm Kunststoff: kratzt den Lack nicht
    if (mag) for (x = [-11, 11], y = [-9, 9])
      translate([out_w/2 + x, out_h/2 + y, t - magnet[1]]) cylinder(d = magnet[0], h = magnet[1] + 5);
  }
}

if (part == "front") front();
else if (part == "back") back(false);
else if (part == "back_magnet") back(true);
else {
  color("Gainsboro") front();
  color("SteelBlue") translate([px, py, front_t + glass]) cube([pcb[0], pcb[1], pcb_t]);
  color("Orange", 0.6) translate([0, 0, depth + 20]) translate([0, 0, back_t]) mirror([0, 0, 1]) back(false);
}
