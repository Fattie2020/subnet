"""
export.py — make the list that the band shares with the network.

In:  data/out/contacts_prepared.csv  (made by colleagues.py)
     data/out/corrections.csv        (the band's changes, saved by the review page; may not exist yet)
Out: data/out/contacts.csv — name, job_title, company, email, category, city, added_by (left empty: the admin fills in an ID code), date_added
     data/out/contacts_not_shared.csv — the rows we keep back, so a person can see why
     My contacts/ — the list and the corrections, plus a dated copy of each that is never overwritten

Why: this is the last step on the band's computer. Only work contacts leave it.
Friends, spam and contacts that nobody could judge stay private (GDPR: share only what is needed).
A person's correction always wins over the model's answer.
The band reads contacts.csv once more before it uploads it to the admin.
Run: uv run --no-project python scripts/export.py
"""

import csv
import datetime
import os
import shutil


PREPARED_FILE = "data/out/contacts_prepared.csv"
CORRECTIONS_FILE = "data/out/corrections.csv"
OUTPUT_FILE = "data/out/contacts.csv"
NOT_SHARED_FILE = "data/out/contacts_not_shared.csv"
NOT_SHARED_CATEGORIES = ["friend", "spam", "unknown", ""]
MY_CONTACTS_FOLDER = "My contacts"  # the one folder a person needs to know; data/out is the workshop
COLUMNS = ["name", "job_title", "company", "email", "category", "city", "added_by", "date_added"]


def read_table(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def read_corrections():
    # The band's version of each row it changed, by email address. No file yet means no changes.
    corrections = {}
    if os.path.exists(CORRECTIONS_FILE):
        for row in read_table(CORRECTIONS_FILE):
            corrections[row["email"]] = row
    return corrections


def write_table(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    contacts = read_table(PREPARED_FILE)
    corrections = read_corrections()
    today = datetime.date.today().isoformat()

    shared = []
    not_shared = []
    for contact in contacts:
        contact = corrections.get(contact["email"], contact)
        category = contact["category"].strip().lower()
        if category in NOT_SHARED_CATEGORIES:
            not_shared.append({"email": contact["email"], "name": contact["name"], "category": category})
            continue
        shared.append({"name": contact["name"], "job_title": contact["job_title"], "company": contact["company"],
                       "email": contact["email"], "category": category, "city": contact["city"],
                       "added_by": "", "date_added": today})

    write_table(OUTPUT_FILE, shared, COLUMNS)
    write_table(NOT_SHARED_FILE, not_shared, ["email", "name", "category"])
    print(f"Shared: {len(shared)} contacts -> {OUTPUT_FILE}")
    if len(shared) == 0:
        print("Warning: no contact is shared. Check the categories on the review page: friend, spam and unknown stay private.")
    print(f"Kept back: {len(not_shared)} contacts -> {NOT_SHARED_FILE}")

    keep_copies(today)


def keep_copies(today):
    # The review is hours of human work. A dated copy is never overwritten, so a new run cannot lose it.
    old_versions = os.path.join(MY_CONTACTS_FOLDER, "old versions")
    os.makedirs(old_versions, exist_ok=True)
    for path in [OUTPUT_FILE, CORRECTIONS_FILE]:
        if os.path.exists(path):
            name = os.path.basename(path)
            shutil.copy(path, os.path.join(MY_CONTACTS_FOLDER, name))
            shutil.copy(path, os.path.join(old_versions, name.replace(".csv", f" {today}.csv")))
    print(f"Your list is in the folder '{MY_CONTACTS_FOLDER}'.")


main()
