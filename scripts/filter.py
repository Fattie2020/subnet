"""
filter.py — keep the real working contacts, remove the noise.

In:  data/out/contacts_raw.csv  (made by extract.py)
Out: data/out/contacts_kept.csv     — the contacts for the booking map
     data/out/contacts_dropped.csv  — the removed contacts, with the reason

Why: the raw table also has shops, banks, travel companies, newsletters and spam.
Simple rules can remove most of them. No AI is needed.
We do NOT remove people the band never wrote to: bookers often write in a thread
where the band answers someone else (see EVOLUTION.md, the Portuguese festival).
We save the dropped rows too, so we can check that the rules did not remove a real contact.
"""

import csv

from band import read_band, read_list

INPUT_FILE = "data/out/contacts_raw.csv"
KEPT_FILE = "data/out/contacts_kept.csv"
DROPPED_FILE = "data/out/contacts_dropped.csv"

# The band members' own names and addresses, from band.txt (made by settings.py).
# They are not contacts of the band, they ARE the band.
BAND = read_band()
MEMBER_ADDRESSES = read_list(BAND["member addresses"])
MEMBER_NAMES = read_list(BAND["member names"])

# Words in the part before the @ that show an automatic sender.
ROBOT_WORDS = ["noreply", "no-reply", "no_reply", "notification", "notify", "newsletter", "bounce", "mailer-daemon"]

# Words in the domain (after the @) of companies that are services, not part of the music scene.
SERVICE_WORDS = ["paypal", "bandcamp", "spotify", "proton.me", "google", "eurostar", "ryanair", "thalys", "flixbus",
                 "wetransfer", "swisstransfer", "grosfichiers", "mondialrelay", "colissimo", "sendcloud", "shopify",
                 "etsy", "docusign", "jotform", "distrokid", "substack", "brevo", "wix", "trustedshops", "wise.com",
                 "xoom", "blockchain", "mastodon", "transazurvoyages", "tax1099"]


def find_reason_to_drop(contact):
    # Give back the reason to drop this contact, or "" to keep it.
    mailbox = contact["email"].split("@")[0]
    # "bob" or "undisclosed-recipients" in a To line is a name, not an address we can write to.
    if contact["email"].count("@") != 1 or "." not in contact["domain"]:
        return "not an email address"
    # A member can also write from an address the band forgot, so the full name counts too.
    if contact["email"] in MEMBER_ADDRESSES or contact["name"].strip().lower() in MEMBER_NAMES:
        return "band member"
    if contact["found_as"] == "cc":
        return "only in cc (probably another band)"
    for word in ROBOT_WORDS:
        if word in mailbox:
            return "automatic sender"
    for word in SERVICE_WORDS:
        if word in contact["domain"]:
            return "service company"
    return ""


def save(rows, path, columns):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        contacts = list(reader)
    kept = []
    dropped = []
    for contact in contacts:
        reason = find_reason_to_drop(contact)
        if reason == "":
            kept.append(contact)
        else:
            dropped.append({**contact, "reason": reason})

    save(kept, KEPT_FILE, columns)
    save(dropped, DROPPED_FILE, columns + ["reason"])
    print(f"Read {len(contacts)} contacts. Kept {len(kept)}. Dropped {len(dropped)}.")


main()
