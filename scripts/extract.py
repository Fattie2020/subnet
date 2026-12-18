"""
extract.py — make one table of every person the band emailed with.

In:  the mail export named in band.txt (made by settings.py):
     a Proton Mail folder (each email has a .metadata.json file, an .eml file, or both),
     or one .mbox file (Gmail, Apple Mail, Thunderbird).
Out: data/out/contacts_raw.csv  — one row per email address.

Why: the names and addresses are already structured in the files.
Plain Python can collect them. No AI is needed for this step.
"""

import csv
import sys

from band import read_band
from messages import read_all

OUTPUT_FILE = "data/out/contacts_raw.csv"
BAND = read_band()
BAND_ADDRESS = BAND["address"]
GROUP_SIZE = 5  # an email to this many people or more is a group email


def add_person(contacts, name, address, date, direction, group_email=False, newsletter=False):
    address = address.strip().lower()
    if address == "" or address == BAND_ADDRESS:
        return
    if address not in contacts:
        contacts[address] = {"email": address, "name": "", "domain": address.split("@")[-1],
                             "emails_from_them": 0, "emails_to_them": 0, "emails_cc": 0,
                             "found_as": "cc", "in_group_email": "no", "sends_newsletter": "no",
                             "first_date": "", "last_date": ""}
    person = contacts[address]
    if name and not person["name"]:
        person["name"] = name.strip()
    person[direction] += 1
    if direction != "emails_cc":
        person["found_as"] = "direct"
    if group_email:
        person["in_group_email"] = "yes"
    if newsletter:
        person["sends_newsletter"] = "yes"
    if date:
        day = date.strftime("%Y-%m-%d")
        if person["first_date"] == "" or day < person["first_date"]:
            person["first_date"] = day
        if day > person["last_date"]:
            person["last_date"] = day



def main():
    contacts = {}
    emails = read_all(BAND["mail"])
    for sender, recipients, date, newsletter in emails:
        # If the band sent it, the recipients are contacts. If not, the sender is,
        # and the other people on the email are marked as "cc".
        if sender[1].lower() == BAND_ADDRESS:
            for name, address in recipients:
                add_person(contacts, name, address, date, "emails_to_them")
        else:
            add_person(contacts, sender[0], sender[1], date, "emails_from_them", False, newsletter)
            group_email = len(recipients) >= GROUP_SIZE
            for name, address in recipients:
                add_person(contacts, name, address, date, "emails_cc", group_email)

    if len(contacts) == 0:
        sys.exit(f"No contacts found in {BAND['mail']}. Is this the right mail export? Run settings again to choose another.")
    sent = 0
    for sender, recipients, date, newsletter in emails:
        if sender[1].lower() == BAND_ADDRESS:
            sent += 1
    if sent == 0:
        # Without the band's own sent emails, we miss the people the band wrote to.
        print(f"Warning: no email in the export was sent from {BAND_ADDRESS}. Is the address right? Is the Sent folder in the export?")
    rows = sorted(contacts.values(), key=lambda p: p["emails_from_them"] + p["emails_to_them"], reverse=True)
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Read {len(emails)} emails. Found {len(rows)} contacts. Saved to {OUTPUT_FILE}")


main()
