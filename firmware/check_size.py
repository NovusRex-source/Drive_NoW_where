# Bricht den Build ab, wenn firmware.bin nicht in den App-Slot passt.
# PlatformIO zählt nur den Inhalt, nicht Kopf und Füllbytes der Datei. Eine zu grosse Datei startet nicht.
import os

Import("env")  # noqa: F821

SLOT = 0x1F0000  # wie app0/app1 in partitions.csv


def check(target, source, env):
    size = os.path.getsize(str(target[0]))
    print(f"firmware.bin: {size} von {SLOT} Byte, {(SLOT - size) // 1024} KB frei")
    if size > SLOT:
        os.remove(str(target[0]))
        print("FEHLER: firmware.bin ist zu gross für den App-Slot")
        return 1


env.AddPostAction("$BUILD_DIR/${PROGNAME}.bin", check)  # noqa: F821
