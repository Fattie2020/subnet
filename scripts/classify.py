"""
classify.py — let a local AI model say the category, city, company, job_title and "is a person" for each contact.

In:  data/out/contacts_kept.csv  (made by filter.py)
     data/out/bodies.json       (made by bodies.py)
Out: data/out/contacts_classified.csv — the kept contacts plus category, city, company, job_title, is_person

Why: rules cannot read an email and say "this is a festival in Lisbon". A language model can.
The model (Gemma 4 E4B, about 4 GB) runs on this laptop, so no email text leaves the machine.
"Thinking" is off: in a test, with thinking on, the model invented a city.
The library Outlines makes the model fill in a fixed answer form (the class Answer below):
the category can only be a word from our list, so we never get broken or made-up answers.
"unknown" is allowed on purpose: a model that may not say "I don't know" will guess.
The words sent to the model (the categories and rules) are in prompt.py.
Run: uv run --no-project --with mlx-lm --with outlines python -u scripts/classify.py  (up to one hour)
To try another model on the hand-checked contacts, use test_model.py.
Each answer is saved at once in data/out/answers_saved.jsonl. A new run asks the model only about contacts
whose question (or model, or instructions) changed, and a stopped run goes on where it stopped.
"""

import csv
import hashlib
import json
import os
import sys
from typing import Literal

import mlx_lm
import outlines
from pydantic import BaseModel

from prompt import INSTRUCTION

CONTACTS_FILE = "data/out/contacts_kept.csv"
BODIES_FILE = "data/out/bodies.json"
OUTPUT_FILE = "data/out/contacts_classified.csv"
SAVED_FILE = "data/out/answers_saved.jsonl"  # one saved answer per line
MODEL = "mlx-community/gemma-4-e4b-it-4bit"
MODEL_FOLDER = "model"  # the kit brings the model here, so no download is needed


class Answer(BaseModel):
    category: Literal["musician", "venue", "festival", "label", "agent", "promoter", "studio", "press", "friend", "service", "spam", "unknown"]
    city: str
    company: str
    job_title: str
    is_person: bool



def make_question(contact, body):
    # Put everything the model reads about the contact into one text.
    lines = [f"Name: {contact['name']}", f"Address: {contact['email']}",
             "Subject lines: " + " | ".join(body["subjects"])]
    for text in body["texts"]:
        lines.append("Email: " + text)
    return "\n".join(lines)


def load_model(model_name):
    if os.path.isdir(MODEL_FOLDER):
        model_name = MODEL_FOLDER  # the copy from the kit: works offline
    try:
        model_files, tokenizer = mlx_lm.load(model_name)
    except Exception as error:
        # The first run downloads the model; no internet or a full disk stops it here.
        sys.exit(f"Could not load the AI model ({error}). Check the internet connection and free disk space, then start again.")
    return outlines.from_mlxlm(model_files, tokenizer), tokenizer


def read_saved():
    # The answers of earlier runs: fingerprint -> answer text.
    saved = {}
    if os.path.exists(SAVED_FILE):
        with open(SAVED_FILE, encoding="utf-8") as file:
            for line in file:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue  # a line cut in half when the run was stopped: ask the model again
                saved[entry["key"]] = entry["answer"]
    return saved


def fingerprint(model_name, prompt):
    # A short code for "this model, these instructions, these emails". If one of them changes, the code changes.
    return hashlib.sha256((model_name + prompt).encode("utf-8")).hexdigest()


def classify(contacts, bodies, model_name):
    model, tokenizer = load_model(model_name)
    saved = read_saved()
    for number, contact in enumerate(contacts, start=1):
        # The rules go in the "system" turn, the emails in the "user" turn,
        # so the model can tell our instructions apart from the email text.
        messages = [{"role": "system", "content": INSTRUCTION},
                    {"role": "user", "content": make_question(contact, bodies[contact["email"]])}]
        prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False,
                                               enable_thinking=False)
        key = fingerprint(model_name, prompt)
        if key not in saved:
            saved[key] = model(prompt, Answer, max_tokens=200)
            with open(SAVED_FILE, "a", encoding="utf-8") as file:
                file.write(json.dumps({"key": key, "answer": saved[key]}) + "\n")
        try:
            answer = Answer.model_validate_json(saved[key])
        except ValueError:
            # The answer was cut off at max_tokens: we mark the contact, and a person decides on the review page.
            answer = Answer(category="unknown", city="", company="", job_title="", is_person=True)
        contact["category"] = answer.category
        contact["city"] = answer.city
        contact["company"] = answer.company
        contact["job_title"] = answer.job_title
        contact["is_person"] = answer.is_person
        print(f"{number}/{len(contacts)} {contact['email']}: {answer.category}, {answer.city}, {answer.company}, {answer.job_title}")


def read_inputs():
    with open(CONTACTS_FILE, newline="", encoding="utf-8") as file:
        contacts = list(csv.DictReader(file))
    with open(BODIES_FILE, encoding="utf-8") as file:
        bodies = json.load(file)
    return contacts, bodies


def write_contacts(path, contacts):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=contacts[0].keys())
        writer.writeheader()
        writer.writerows(contacts)
    print(f"Saved {len(contacts)} contacts to {path}")


# Only when started directly: test_model.py imports this file to reuse the functions above.
if __name__ == "__main__":
    contacts, bodies = read_inputs()
    if len(contacts) == 0:
        sys.exit("No contacts to sort. Check data/out/contacts_kept.csv (filter.py).")
    classify(contacts, bodies, MODEL)
    write_contacts(OUTPUT_FILE, contacts)
