"""
sample.py — pick 30 contacts at random, for checking by hand.

In:  data/out/contacts_kept.csv  (made by filter.py)
Out: data/out/labels_by_hand.csv — 30 contacts with empty columns to fill in

Why: the AI step (classify.py) will guess a category, a city and "is a person" for each contact.
To know if the guesses are good, we need true answers for some contacts. A person fills them in.
Then we compare the AI with the person. Random choice, so we do not test only the easy contacts.
The seed is fixed: each run picks the same 30, so a new run does not change the test.
"""

import csv
import random

INPUT_FILE = "data/out/contacts_kept.csv"
OUTPUT_FILE = "data/out/labels_by_hand.csv"
HOW_MANY = 30
SEED = 2026

# Categories we allow. The same list goes into the AI prompt later.
CATEGORIES = "musician, venue, festival, label, agent, promoter, studio, press, friend, service, spam, unknown"

with open(INPUT_FILE, newline="", encoding="utf-8") as file:
    contacts = list(csv.DictReader(file))

random.seed(SEED)
chosen = random.sample(contacts, HOW_MANY)

columns = ["email", "name", "domain", "emails_from_them", "emails_to_them", "category", "city", "is_person", "note"]
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)
    for contact in chosen:
        writer.writerow([contact["email"], contact["name"], contact["domain"],
                         contact["emails_from_them"], contact["emails_to_them"], "", "", "", ""])

print(f"Picked {HOW_MANY} of {len(contacts)} contacts -> {OUTPUT_FILE}")
print(f"Fill in: category ({CATEGORIES}), city, is_person (yes/no), note.")
