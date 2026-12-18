"""
check.py — check a contact list that a band uploaded to the admin. Runs on the admin's computer.

In:  one uploaded contacts.csv (Nicotine+ saves it in received/<band>/) and the band's Soulseek name
Out: data/admin/pending/<band>.csv if the list is good, for a moderator to approve;
     otherwise a list of problems, which the plugin sends back to the band

Why: one bad list harms all members and the people in it. The machine checks the form
(columns, categories, addresses, size); a person (the moderator) still checks the content.
Only the standard library: the Nicotine+ plugin cannot load other libraries.
Run: uv run --no-project python plugin/check.py <file.csv> <band>
"""

import csv
import os
import shutil
import sys

PENDING_FOLDER = "data/admin/pending"
COLUMNS = ["name", "job_title", "company", "email", "category", "city", "added_by", "date_added"]
SHARED_CATEGORIES = ["musician", "venue", "festival", "label", "agent", "promoter", "studio", "press", "service"]
MAX_BYTES = 1_000_000
MAX_ROWS = 5000
MAX_PROBLEMS = 10


def check_row(number, row):
    # Return the problems of one row, as short sentences for the band.
    problems = []
    if None in row.values() or None in row:
        return [f"row {number}: it does not have {len(COLUMNS)} columns"]
    email = row["email"].strip()
    if email.count("@") != 1 or " " in email or "." not in email.split("@")[-1]:
        problems.append(f"row {number}: '{email}' is not an email address")
    if row["category"] not in SHARED_CATEGORIES:
        problems.append(f"row {number}: category '{row['category']}' cannot be shared")
    return problems


def check_list(path):
    # Return all problems of the file. An empty list means the file is good.
    if os.path.getsize(path) > MAX_BYTES:
        return ["the file is larger than 1 MB"]
    try:
        # "utf-8-sig" also reads the hidden mark that Excel puts at the start of a UTF-8 file.
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames and ";" in reader.fieldnames[0]:
                return ["the columns are separated by ';', so a spreadsheet program saved the file"]
            if reader.fieldnames != COLUMNS:
                return ["the first line must be the column names " + ", ".join(COLUMNS)]
            rows = list(reader)
    except UnicodeDecodeError:
        return ["the file is not UTF-8 text, so a spreadsheet program probably saved it"]
    if len(rows) == 0 or len(rows) > MAX_ROWS:
        return [f"the list has {len(rows)} contacts; it must have 1 to {MAX_ROWS}"]
    problems = []
    seen = set()
    for number, row in enumerate(rows, start=2):
        row_problems = check_row(number, row)
        problems.extend(row_problems)
        if row_problems:
            continue  # a broken row may have no email: do not check it for doubles
        if row["email"].lower() in seen:
            problems.append(f"row {number}: {row['email']} is in the list twice")
        seen.add(row["email"].lower())
    return problems[:MAX_PROBLEMS]


def count_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return len(list(csv.DictReader(file)))


def list_file(folder, band):
    band = band.replace("/", "_").replace("\\", "_")  # a name must not make a path
    return os.path.join(folder, band + ".csv")


def accept(path, band):
    # Check the file; if it is good, copy it to pending/. Return the problems (empty = accepted).
    problems = check_list(path)
    if len(problems) > 0:
        return problems
    os.makedirs(PENDING_FOLDER, exist_ok=True)
    # The band's Soulseek name is the file name: a new upload replaces its old one.
    shutil.copy(path, list_file(PENDING_FOLDER, band))
    return []


def main():
    problems = accept(sys.argv[1], sys.argv[2])
    if len(problems) > 0:
        print("Not accepted:")
        for problem in problems:
            print("- " + problem)
        return
    print(f"Accepted. Waiting for a moderator in {PENDING_FOLDER}")


if __name__ == "__main__":
    main()
