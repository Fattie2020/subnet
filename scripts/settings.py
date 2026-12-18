"""
settings.py — ask the band who it is and where its emails are, once.

In:  the band's answers in small Mac windows with buttons (and band.txt, if it exists)
Out: band.txt — name, address, mail, member names, member addresses

Why: the other scripts need the band's name, its own email address and the mail export,
and filter.py needs the members' names and addresses: they are the band, not its contacts.
Before, these were written inside the code, so a second band had to edit Python.
Now the band answers five questions, and every script reads band.txt.
Run: uv run --no-project python scripts/settings.py  (run.command does this first)
"""

import os
import subprocess
import sys

from band import BAND_FILE, NEEDED, read_band

QUESTIONS = [("name", "Your name (band, label or venue):"),
             ("address", "The email address of your mailbox:"),
             ("mail", "Where is your mail export?"),
             ("member names", "The full names of the people in your band, label or venue, with commas:"),
             ("member addresses", "Every email address of these people (work, private, old), with commas:")]


def mac_window(script):
    # osascript is the Mac's own program for small windows. People click and type; nobody uses Terminal.
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        raise KeyboardInterrupt  # the person clicked Cancel
    return result.stdout.strip()


def type_box(question, answer):
    answer = answer.replace('"', "")  # a quote would end the text inside the Mac script
    return mac_window(f'text returned of (display dialog "{question}" default answer "{answer}" with title "Subnet")')


def buttons(question, names):
    listed = ", ".join(f'"{name}"' for name in names)
    script = f'button returned of (display dialog "{question}" buttons {{{listed}}} default button 2 with title "Subnet")'
    return mac_window(script)


def pick_mail(question):
    kind = buttons(question, ["A folder (Takeout zips, Proton)", "One .mbox file"])
    if kind == "One .mbox file":
        return mac_window('POSIX path of (choose file with prompt "Choose your .mbox file")')
    return mac_window('POSIX path of (choose folder with prompt "Choose the folder of your mail export")').rstrip("/")


def answer_to(key, question, answer):
    if key == "mail":
        return pick_mail(question)
    return type_box(question, answer).strip()


def problem(key, answer):
    # An empty string means the answer is good.
    if key in NEEDED and answer == "":
        return "This answer is needed."
    if key == "address" and ("@" not in answer or " " in answer):
        return "An email address has one @ and no spaces, for example band@example.com."
    if key == "mail" and not os.path.exists(answer):
        return "This file or folder does not exist. Choose it again."
    return ""


def ask():
    answers = {}
    for key, question in QUESTIONS:
        answer = answer_to(key, question, "")
        while problem(key, answer) != "":
            answer = answer_to(key, problem(key, answer) + " " + question, answer)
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
        elif buttons(f"Last time you said you are {band.get('name')}. Use the same answers?", ["Change", "Use them"]) == "Use them":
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
