#!/usr/bin/env python3
"""Erzeugt druckfertige Bambu-Studio-Projekte (3MF) für den Bambu Lab A1.

Aufruf aus enclosure/:  python3 druck/make_3mf.py        (PETG, druck/)
                        python3 druck/make_3mf.py pla    (PLA-Testdruck, druck/pla/)
Braucht Bambu Studio (CLI) mit den mitgelieferten BBL-Profilen.
"""
import json, os, subprocess, sys, tempfile, glob, zipfile, shutil
from concurrent.futures import ThreadPoolExecutor

PROFILES = next((p for p in ["/usr/share/BambuStudio/profiles/BBL",
                             "/usr/share/bambu-studio/resources/profiles/BBL"] if os.path.isdir(p)), None)
MACHINE = "Bambu Lab A1 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL A1"
FILAMENT = "Generic PETG @BBL A1"
BED = "Textured PEI Plate"

# Platte: (Datei, STLs, Überschreibungen der Druckeinstellungen)
PLATES = [
    ("01_passplatte_test", ["stl/passplatte_test.stl"],
     {"wall_loops": "3", "sparse_infill_density": "15%"}),
    ("02_gehaeuse", ["stl/gehaeuse_unterteil.stl", "stl/gehaeuse_deckel.stl", "stl/gehaeuse_klappe.stl",
                     "stl/halter.stl", "stl/kappen.stl"],
     {"wall_loops": "4", "sparse_infill_density": "30%"}),
    ("03_montage", ["stl/montageplatte.stl", "stl/xt60_halter.stl"],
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
    out["from"] = "system"
    return out


def set_model_id(path, model_id="N2S"):
    """Die CLI lässt die Druckerkennung leer; der A1 (N2S) erwartet sie beim Senden."""
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/slice_info.config":
                data = data.replace(b'key="printer_model_id" value=""',
                                    f'key="printer_model_id" value="{model_id}"'.encode())
            zout.writestr(item, data)
    shutil.move(tmp, path)


def main():
    if not PROFILES:
        sys.exit("BBL-Profile von Bambu Studio nicht gefunden")
    tmp = tempfile.mkdtemp()
    machine = flatten("machine", MACHINE)
    pla = len(sys.argv) > 1 and sys.argv[1].lower() == "pla"
    filament = flatten("filament", "Generic PLA @BBL A1" if pla else FILAMENT)
    outdir = "druck/pla" if pla else "druck"
    os.makedirs(outdir, exist_ok=True)
    machine["curr_bed_type"] = BED
    json.dump(machine, open(f"{tmp}/machine.json", "w"))
    json.dump(filament, open(f"{tmp}/filament.json", "w"))

    def slice_plate(plate):
        out, stls, over = plate
        proc = flatten("process", PROCESS)
        proc.update(COMMON)
        proc.update(over)
        proc["curr_bed_type"] = BED
        proc["name"] = f"Drive NoW where {out}"
        proc["from"] = "User"
        proc["inherits"] = PROCESS
        json.dump(proc, open(f"{tmp}/{out}.json", "w"))
        cmd = ["bambu-studio", "--arrange", "1", "--orient", "0", "--slice", "0",
               "--load-settings", f"{tmp}/machine.json;{tmp}/{out}.json",
               "--load-filaments", f"{tmp}/filament.json",
               "--export-3mf", f"{outdir}/{out}.gcode.3mf", *stls]
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = os.path.exists(f"{outdir}/{out}.gcode.3mf") and r.returncode == 0
        if ok:
            set_model_id(f"{outdir}/{out}.gcode.3mf")
        print(out, "ok" if ok else f"FEHLER {r.returncode}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")

    with ThreadPoolExecutor() as pool:
        list(pool.map(slice_plate, PLATES))


if __name__ == "__main__":
    main()
