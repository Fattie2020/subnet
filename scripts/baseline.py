"""
baseline.py — ask a large remote model (Claude Sonnet 5.5) the same question as classify.py.

In:  data/out/contacts_kept.csv, data/out/bodies.json
Out: data/out/contacts_baseline.csv — the same columns as classify.py's output

Why: to measure our small local model we need a better reference ("baseline") than our own guesses.
This is a measuring tool only. Its answers never go into the shared contact book.
Ethics: this sends the email text of all contacts to Anthropic. Decided 2026-12-17 (EVOLUTION.md).
Cost: about $1.50-2.50 for 323 contacts.
Run: ANTHROPIC_API_KEY=$(cat ~/.anthropic/api_key) uv run --no-project --with anthropic
     --with mlx-lm --with outlines python -u scripts/baseline.py
"""

import csv
import json

import anthropic

from classify import INSTRUCTION, Answer, make_question

CONTACTS_FILE = "data/out/contacts_kept.csv"
BODIES_FILE = "data/out/bodies.json"
OUTPUT_FILE = "data/out/contacts_baseline.csv"
MODEL = "claude-sonnet-5-5"


def main():
    with open(CONTACTS_FILE, newline="", encoding="utf-8") as file:
        contacts = list(csv.DictReader(file))
    with open(BODIES_FILE, encoding="utf-8") as file:
        bodies = json.load(file)
    client = anthropic.Anthropic()

    for number, contact in enumerate(contacts, start=1):
        # Same rules and same email text as the local model, so the comparison is fair.
        response = client.messages.parse(
            model=MODEL, max_tokens=8000, system=INSTRUCTION, output_format=Answer,
            messages=[{"role": "user", "content": make_question(contact, bodies[contact["email"]])}])
        answer = response.parsed_output
        contact["category"] = answer.category
        contact["city"] = answer.city
        contact["is_person"] = answer.is_person
        print(f"{number}/{len(contacts)} {contact['email']}: {answer.category}, {answer.city}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=contacts[0].keys())
        writer.writeheader()
        writer.writerows(contacts)
    print(f"Saved {len(contacts)} contacts to {OUTPUT_FILE}")


main()
