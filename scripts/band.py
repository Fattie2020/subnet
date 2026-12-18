"""
band.py — read band.txt, the band's own settings. Used by the other scripts, not run alone.

band.txt has one "key = value" per line: name, address, mail, member names, member addresses
(made by settings.py). A list is written with commas: "Ann Lee, Bo Kim".
"""

import os
import sys

BAND_FILE = "band.txt"
NEEDED = ["name", "address", "mail"]


def read_band(check=True):
    # check=False: settings.py reads an old or broken band.txt to repair it.
    if not os.path.exists(BAND_FILE):
        sys.exit("band.txt is missing. Double-click run.command, or run scripts/settings.py, to answer the questions.")
    band = {}
    with open(BAND_FILE, encoding="utf-8") as file:
        for line in file:
            if "=" in line:
                key, value = line.split("=", 1)
                band[key.strip()] = value.strip()
    for key in NEEDED:
        if check and band.get(key, "") == "":
            sys.exit(f"band.txt has no '{key}'. Run settings again and answer every question.")
    return band


def read_list(text):
    # "Ann Lee, Bo Kim" -> ["ann lee", "bo kim"], in small letters so the comparison ignores capitals.
    items = []
    for item in text.split(","):
        if item.strip() != "":
            items.append(item.strip().lower())
    return items
