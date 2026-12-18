"""
settings.py — ask the band who it is and where its emails are, once.

In:  the band's answers in the terminal (and band.txt, if it exists)
Out: band.txt — name, address, mail, member names, member addresses

Why: the other scripts need the band's name, its own email address and the mail export,
and filter.py needs the members' names and addresses: they are the band, not its contacts.
Before, these were written inside the code, so a second band had to edit Python.
Now the band answers five questions, and every script reads band.txt.
Run: uv run --no-project python scripts/settings.py  (run.command does this first)
"""

import os

import sys

from band import BAND_FILE, NEEDED, read_band

QUESTIONS = [("name", "Your name (band, label or venue): "),
             ("address", "The email address of your mailbox: "),
             ("mail", "Drag your mail export (a folder, an .mbox file, or the folder with your Takeout .zip files) into this window, then press Enter: "),
             ("member names", "The full names of the people in your band, label or venue, with commas: "),
             ("member addresses", "Every email address of these people that can be in the emails (work, private, old), with commas: ")]


def clean_path(text):
    # A dragged file arrives as '/path/My\ Mail' or '/path/My Mail ' with quotes or a space at the end.
    text = text.strip().strip("'\"")
    return text.replace("\\ ", " ")


def problem(key, answer):
    # An empty string means the answer is good.
    if key in NEEDED and answer == "":
        return "This answer is needed."
    if key == "address" and ("@" not in answer or " " in answer):
        return "An email address has one @ and no spaces, for example band@example.com."
    if key == "mail" and not os.path.exists(answer):
        return "This file or folder does not exist. Drag it from the Finder into this window."
    return ""


def ask():
    answers = {}
    for key, question in QUESTIONS:
        answer = clean_path(input(question))
        while problem(key, answer) != "":
            print(problem(key, answer))
            answer = clean_path(input(question))
        if key == "address":
            answer = answer.lower()
        answers[key] = answer
    return answers


def main():
    if os.path.exists(BAND_FILE):
        band = read_band(check=False)
        for key, value in band.items():
            print(f"{key}: {value}")
        broken = False
        for key in NEEDED:
            if problem(key, band.get(key, "")) != "":
                broken = True
        if broken:
            print("These settings are not complete (or the mail export moved). Answer the questions again.")
        elif input("Use these settings? (y/n) ").strip().lower() == "y":
            return
    answers = ask()
    with open(BAND_FILE, "w", encoding="utf-8") as file:
        for key, value in answers.items():
            file.write(f"{key} = {value}\n")
    print(f"Saved to {BAND_FILE}")


try:
    main()
except (KeyboardInterrupt, EOFError):
    # Ctrl+C or a closed window: stop with one clear line, not a Python error.
    sys.exit("\nStopped. Nothing was saved. Start again when you are ready.")
