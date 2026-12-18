"""
bodies.py — collect the email text for each kept contact.

In:  data/out/contacts_kept.csv  (made by filter.py)
     the mail export named in band.txt (the full emails)
Out: data/out/bodies.json — per contact: subject lines and a few short email texts

We cut quoted older emails out of replies, and we use the emails the contact wrote first:
without this, three people in one thread got the same text, written by someone else.

Why: the AI step needs words to read, not only addresses. Most emails (about 1,411 of 1,704)
have only an HTML version, so we remove the HTML tags to get plain text.
We keep the text short (3 emails, 1,500 characters each): the start of an email says the most,
and short input keeps the local model fast.
"""

import csv
import html
import json
import re
from email.utils import getaddresses

from band import read_band
from messages import read_messages

CONTACTS_FILE = "data/out/contacts_kept.csv"
OUTPUT_FILE = "data/out/bodies.json"
MAX_TEXTS = 3
MAX_CHARS = 1500
MAX_SUBJECTS = 15

# Lines that start an old, quoted email inside a reply (English, French, Dutch, German, Spanish, Italian, Portuguese, Polish, Proton).
# Everything after the first of these is someone else's older text, so we cut it.
QUOTE_START = re.compile(r"(On .{5,80} wrote:|Le .{5,80} a écrit ?:|Op .{5,80} schreef|Am .{5,80} schrieb"
                         r"|El .{5,80} escribió:|Il .{5,80} ha scritto:|Em .{5,80} escreveu:|W dniu .{5,80} napisał"
                         r"|-+ ?Original Message|-+ ?Message d'origine|Envoyé avec la messagerie)")


def html_to_text(page):
    # Remove style and script blocks, then every <tag>, then turn &amp; etc. back into characters.
    page = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", page, flags=re.DOTALL | re.IGNORECASE)
    page = re.sub(r"<[^>]+>", " ", page)
    return html.unescape(page)


def body_text(message):
    # Prefer the plain text version. If there is none, use the HTML version.
    part = message.get_body(("plain", "html"))
    if part is None:
        return ""
    try:
        text = part.get_content()
    except (LookupError, ValueError):
        # An unknown charset name ("x-made-up"): read the bytes as UTF-8 and mark the bad characters.
        text = part.get_payload(decode=True).decode("utf-8", errors="replace")
    if part.get_content_type() == "text/html":
        text = html_to_text(text)
    text = " ".join(text.split())  # one space between words, no empty lines
    return QUOTE_START.split(text)[0].strip()


def main():
    with open(CONTACTS_FILE, newline="", encoding="utf-8") as file:
        kept = {row["email"] for row in csv.DictReader(file)}
    bodies = {}
    for address in kept:
        bodies[address] = {"subjects": [], "own_texts": [], "other_texts": []}

    for message in read_messages(read_band()["mail"]):
        people = getaddresses([str(message["From"] or ""), str(message["To"] or ""), str(message["Cc"] or "")])
        sender = people[0][1].lower()  # the From address comes first
        subject = str(message["Subject"] or "")
        text = None  # read the body only when a kept contact is on this email: most emails are skipped
        for person_name, address in people:
            address = address.lower()
            if address not in bodies:
                continue
            contact = bodies[address]
            if len(contact["subjects"]) < MAX_SUBJECTS and subject not in contact["subjects"]:
                contact["subjects"].append(subject)
            texts = contact["own_texts"] if address == sender else contact["other_texts"]
            # We use only the first MAX_TEXTS of each list, so we do not keep more (a big mailbox fills the memory).
            if len(texts) < MAX_TEXTS:
                if text is None:
                    text = body_text(message)
                if text:
                    texts.append(text[:MAX_CHARS])

    # Keep the contact's own emails first, then fill up with emails they only received.
    for contact in bodies.values():
        contact["texts"] = (contact.pop("own_texts") + contact.pop("other_texts"))[:MAX_TEXTS]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(bodies, file, ensure_ascii=False, indent=1)
    empty = 0
    for contact in bodies.values():
        if not contact["texts"]:
            empty += 1
    print(f"Saved text for {len(bodies)} contacts to {OUTPUT_FILE}. {empty} have no email text.")


main()
