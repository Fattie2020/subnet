"""
colleagues.py — fill a missing city or company name from a colleague at the same place.

In:  data/out/contacts_classified.csv  (made by classify.py)
Out: data/out/contacts_prepared.csv — the same contacts, plus a "group" column, with some gaps filled

Why: the AI often finds the city for one person at a venue, but not for the others who work there.
People at the same work domain (@petitbain.org) share a place, so one known city is enough for all.
For free mail (@gmail.com) only the company name that the model found joins people.
The "group" column lets the band sort colleagues next to each other on the review page.
Run: uv run --no-project python scripts/colleagues.py
"""

import csv
import sys

INPUT_FILE = "data/out/contacts_classified.csv"
OUTPUT_FILE = "data/out/contacts_prepared.csv"
FREE_MAIL = ["gmail.com", "googlemail.com", "hotmail.com", "hotmail.fr", "yahoo.com", "yahoo.fr", "outlook.com",
             "icloud.com", "me.com", "proton.me", "protonmail.com", "live.com", "gmx.de", "gmx.net", "web.de",
             "orange.fr", "free.fr", "wanadoo.fr", "laposte.net", "skynet.be", "telenet.be", "btinternet.com",
             "bluewin.ch", "aol.com", "mail.ru", "seznam.cz", "libero.it",
             "riseup.net", "posteo.de", "posteo.net", "disroot.org", "autistici.org", "inventati.org",
             "tutanota.com", "tuta.io", "gmx.fr", "gmx.ch", "outlook.fr", "hotmail.co.uk", "yahoo.co.uk",
             "live.fr", "msn.com", "ymail.com", "pm.me", "mailbox.org"]
FILLED = ["city", "company"]


def known(value):
    return value.strip() not in ["", "unknown"]


def group_of(contact):
    # The value that joins people of one company, or "" if the contact has none.
    domain = contact["email"].split("@")[1].lower()
    if domain not in FREE_MAIL:
        return domain
    if not known(contact["company"]):
        return ""
    return contact["company"].strip().lower()


def main():
    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        contacts = list(csv.DictReader(file))

    # First pass: the first known city and company name in each group.
    found = {}
    for contact in contacts:
        group = group_of(contact)
        if group == "":
            continue
        if group not in found:
            found[group] = {"city": "", "company": ""}
        for column in FILLED:
            if found[group][column] == "" and known(contact[column]):
                found[group][column] = contact[column]

    # Second pass: give it to colleagues who have a gap. A person's own answer is never replaced.
    filled = 0
    rows = []
    for contact in contacts:
        row = dict(contact)
        row["group"] = group_of(contact)
        for column in FILLED:
            if row["group"] != "" and not known(row[column]) and found[row["group"]][column] != "":
                row[column] = found[row["group"]][column]
                filled += 1
        rows.append(row)

    if len(rows) == 0:
        sys.exit("No contacts. Check data/out/contacts_classified.csv (classify.py).")
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Filled {filled} gaps from colleagues. Saved to {OUTPUT_FILE}")


main()
