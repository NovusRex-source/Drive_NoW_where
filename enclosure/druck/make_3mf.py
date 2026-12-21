#!/usr/bin/env python3
"""Erzeugt druckfertige Bambu-Studio-Projekte (3MF) für den Bambu Lab A1.

Aufruf aus enclosure/:  python3 druck/make_3mf.py
Braucht Bambu Studio (CLI) mit den mitgelieferten BBL-Profilen.
"""
import json, os, subprocess, sys, tempfile, glob

PROFILES = next((p for p in ["/usr/share/BambuStudio/profiles/BBL",
                             "/usr/share/bambu-studio/resources/profiles/BBL"] if os.path.isdir(p)), None)
MACHINE = "Bambu Lab A1 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL A1"
FILAMENT = "Generic PETG @BBL A1"

# Platte: (Datei, STLs, Überschreibungen der Druckeinstellungen)
PLATES = [
    ("01_passplatte_test", ["stl/passplatte_test.stl"],
     {"wall_loops": "3", "sparse_infill_density": "15%"}),
    ("02_gehaeuse", ["stl/gehaeuse_unterteil.stl", "stl/gehaeuse_deckel.stl"],
     {"wall_loops": "4", "sparse_infill_density": "30%"}),
    ("03_montage", ["stl/montageplatte.stl", "stl/xt60_halter.stl", "stl/gehaeuse_klappe.stl"],
     {"wall_loops": "5", "sparse_infill_density": "40%"}),
]
COMMON = {"sparse_infill_pattern": "gyroid", "enable_support": "0",
          "top_shell_layers": "5", "bottom_shell_layers": "4"}


def flatten(kind, name):
    """Löst die inherits-Kette eines Profils auf (die CLI braucht vollständige Profile)."""
    index = {}
    for f in glob.glob(f"{PROFILES}/{kind}/**/*.json", recursive=True):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if "name" in d:
            index[d["name"]] = d
    chain, n = [], name
    while n:
        d = index[n]
        chain.append(d)
        n = d.get("inherits")
    out = {}
    for d in reversed(chain):
        out.update(d)
    out.pop("inherits", None)
    out["from"] = "User"
    out["is_custom_defined"] = "1"
    return out


def main():
    if not PROFILES:
        sys.exit("BBL-Profile von Bambu Studio nicht gefunden")
    tmp = tempfile.mkdtemp()
    machine = flatten("machine", MACHINE)
    filament = flatten("filament", FILAMENT)
    for f in (machine, filament):
        f["name"] = f["name"]
    json.dump(machine, open(f"{tmp}/machine.json", "w"))
    json.dump(filament, open(f"{tmp}/filament.json", "w"))
    for out, stls, over in PLATES:
        proc = flatten("process", PROCESS)
        proc.update(COMMON)
        proc.update(over)
        proc["name"] = f"Drive NoW where {out}"
        json.dump(proc, open(f"{tmp}/process.json", "w"))
        cmd = ["bambu-studio", "--arrange", "1", "--orient", "0", "--slice", "0",
               "--load-settings", f"{tmp}/machine.json;{tmp}/process.json",
               "--load-filaments", f"{tmp}/filament.json",
               "--export-3mf", f"druck/{out}.gcode.3mf", *stls]
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = os.path.exists(f"druck/{out}.gcode.3mf") and r.returncode == 0
        print(out, "ok" if ok else f"FEHLER {r.returncode}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")


if __name__ == "__main__":
    main()
