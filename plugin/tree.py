"""
tree.py — build the shared folder tree from all approved contact lists. Runs on the admin's computer.

In:  data/admin/approved/*.csv  (one contacts.csv per band, approved by a moderator)
     plugin/cities.csv           (city name as written -> city, country, continent)
     data/admin/do_not_list.txt  (emails of people who asked to be left out, one per line)
Out: data/admin/Subnet book/map.html (made by book_map.py from the same contacts)
     data/admin/Subnet book/<continent>/<country>/<city>/<category>/<company>/<name> · <job_title> · <email> .txt

Why: Soulseek search reads only folder and file names, not the text inside files.
So the path is the data: each level is a search word, and members can also open the folders.
Each band is shown as a random ID code ("SN-4F7K"), never by name, so a booker does not see which band
shared their address. Only the admin keeps the list of names and numbers (data/admin/member_ids.csv).
A person on the do-not-list is never written, so a band that shares them again cannot bring them back.
One person shared by several bands becomes one file that names every band.
The tree is deleted and built again each time, so a removed or changed list leaves nothing behind.
Only the standard library: the Nicotine+ plugin cannot load other libraries.
Run: uv run --no-project python plugin/tree.py
"""

import csv
import os
import secrets
import shutil

import book_map

APPROVED_FOLDER = "data/admin/approved"
BOOK_FOLDER = "data/admin/Subnet book"
CITIES_FILE = "plugin/cities.csv"
IDS_FILE = "data/admin/member_ids.csv"  # private: Soulseek name -> ID code
DO_NOT_LIST_FILE = "data/admin/do_not_list.txt"
NO_CITY = "_no city"
UNKNOWN_COUNTRY = "_unknown country"
FORBIDDEN = '/\\:*?"<>|'
MAX_NAME = 120
MAX_PART = 40  # name and job title: 40 characters each, so the file name stays short


def read_cities():
    # Small letters as the key, so "bremen" and "Bremen" find the same row.
    cities = {}
    with open(CITIES_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            cities[row["name"].lower()] = row
    return cities


def clean(text):
    # Remove characters that are not allowed in file names on Windows, Mac or Linux.
    for character in FORBIDDEN:
        text = text.replace(character, " ")
    text = " ".join(text.split())
    # A name of only dots (".." means "the folder above") must not move the file to another folder.
    text = text.lstrip(". ")
    return text[:MAX_NAME]


def place_for(contact, cities):
    # The row of cities.csv for this contact, or None if the city is missing or not in the list.
    return cities.get(contact["city"].strip().lower())


def known(value):
    return value.strip() not in ["", "unknown"]


def folder_for(contact, place):
    city = contact["city"].strip()
    if not known(city):
        folder = os.path.join(BOOK_FOLDER, NO_CITY, contact["category"])
    elif place is None:
        # Not in the list yet: a moderator adds it to cities.csv.
        folder = os.path.join(BOOK_FOLDER, UNKNOWN_COUNTRY, clean(city), contact["category"])
    else:
        folder = os.path.join(BOOK_FOLDER, place["continent"], place["country"], place["city"], contact["category"])
    # Colleagues share one folder, so members see who works there without a download.
    if known(contact["company"]):
        folder = os.path.join(folder, clean(contact["company"]))
    return folder


def file_name_for(contact):
    # Search reads folder and file names, so the name, the job title and the email go in the file name.
    name = contact["name"].strip()
    if name == "":
        name = contact["email"].split("@")[0]
    # Cut the name and the job title, not the email: members search for the email.
    parts = [clean(name)[:MAX_PART]]
    if known(contact["job_title"]):
        parts.append(clean(contact["job_title"])[:MAX_PART])
    parts.append(clean(contact["email"]))
    return " · ".join(parts) + " .txt"  # the space keeps the email apart from .txt


def text_for(contact, place):
    # The file itself is a small card, for a member who downloads it.
    lines = [contact["name"]]
    if known(contact["job_title"]) and known(contact["company"]):
        lines.append(contact["job_title"] + " at " + contact["company"])
    elif known(contact["company"]):
        lines.append(contact["company"])
    elif known(contact["job_title"]):
        lines.append(contact["job_title"])
    lines.append(contact["email"])
    lines.append("")
    where = contact["city"].strip()
    if not known(where):
        where = "city unknown"
    if place is not None:
        where = place["city"] + ", " + place["country"]
    lines.append(contact["category"].capitalize() + " · " + where)
    lines.append("Shared by " + contact["added_by"] + " on " + contact["date_added"])
    return "\n".join(lines) + "\n"


def write_contact(contact, cities):
    place = place_for(contact, cities)
    folder = folder_for(contact, place)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, file_name_for(contact)), "w", encoding="utf-8") as file:
        file.write(text_for(contact, place))


def read_ids():
    # The codes given before. A band keeps its code for ever, also after it removes its list.
    ids = {}
    if os.path.exists(IDS_FILE):
        with open(IDS_FILE, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                ids[row["band"]] = row["id"]
    return ids


def id_for(band, ids):
    # The band's ID code. A new band gets a random code, and the file is saved at once.
    # Random, not made from the name: a code made from a name can be found by trying names.
    if band not in ids:
        code = "SN-" + secrets.token_hex(2).upper()
        while code in ids.values():  # 65,536 codes; try again in the rare case it is taken
            code = "SN-" + secrets.token_hex(2).upper()
        ids[band] = code
        with open(IDS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["band", "id"])
            writer.writeheader()
            for name, number in ids.items():
                writer.writerow({"band": name, "id": number})
    return ids[band]


def read_do_not_list():
    # Small letters, so "Anna@X.ch" and "anna@x.ch" are the same person.
    blocked = set()
    if os.path.exists(DO_NOT_LIST_FILE):
        with open(DO_NOT_LIST_FILE, encoding="utf-8") as file:
            for line in file:
                email = line.strip().lower()
                if email:
                    blocked.add(email)
    return blocked


def read_contacts(ids, blocked):
    # All approved contacts, one per email. The first band's row is kept; later bands only add their code.
    contacts = {}
    for list_name in sorted(os.listdir(APPROVED_FOLDER)):
        if not list_name.endswith(".csv"):
            continue
        member = id_for(list_name.removesuffix(".csv"), ids)
        with open(os.path.join(APPROVED_FOLDER, list_name), newline="", encoding="utf-8-sig") as file:
            for contact in csv.DictReader(file):
                email = contact["email"].strip().lower()
                if email in blocked:
                    continue
                if email not in contacts:
                    contact["added_by"] = member  # whatever the file says, the book shows only the code
                    contacts[email] = contact
                elif member not in contacts[email]["added_by"]:  # codes have one length: no false match
                    contacts[email]["added_by"] += ", " + member
    return contacts


def main():
    cities = read_cities()
    ids = read_ids()
    blocked = read_do_not_list()
    if os.path.exists(BOOK_FOLDER):
        shutil.rmtree(BOOK_FOLDER)
    entries = []  # (contact, its row of cities.csv), for the map
    for contact in read_contacts(ids, blocked).values():
        write_contact(contact, cities)
        entries.append((contact, place_for(contact, cities)))
    print(f"Wrote {len(entries)} contact files to {BOOK_FOLDER} ({len(blocked)} on the do-not-list)")
    book_map.write_map(entries, BOOK_FOLDER)


if __name__ == "__main__":
    main()
