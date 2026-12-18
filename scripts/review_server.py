"""
review_server.py — show all contacts as an editable table on the band's own computer, and save the changes.

In:  data/out/contacts_prepared.csv  (made by colleagues.py)
     data/out/bodies.json            (made by bodies.py: the subject lines help the band remember people)
     data/out/corrections.csv        (earlier changes, if any)
Out: data/out/corrections.csv — the band's version of every row it changed; then data/out/contacts.csv

Why: editing CSV files in a spreadsheet is the hardest part for a band. The page works like a spreadsheet,
but shows where answers are missing and fills many rows at once. Changes go to their own file, so running
the AI again never deletes the band's work. The server runs only on this computer (127.0.0.1): no email
data leaves it. We use Python's own http.server, so no web framework is needed.
Run: uv run --no-project python scripts/review_server.py   (then the page opens in the browser)
"""

import csv
import json
import os
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

ADDRESS = "127.0.0.1"  # only this computer can open the page
PORT = 8765
# What the band does after the list is made: the rest happens in Soulseek (see plugin/guide.py HELP).
NEXT_STEPS = ("\n\nNext, in your Soulseek app (Nicotine+):\n"
              "1) Put data/out/contacts.csv in a shared folder whose 'Accessible To' is Buddies (Preferences -> Shares). Do not open it in Excel or Numbers.\n"
              "2) Add the admin as a buddy (ask the Subnet moderators for its name).\n"
              "3) Main menu -> Rescan Shares.\n"
              "4) Send the admin the private message !submit. It tells you each step.\n")
PAGE_FILE = "scripts/review_page.html"
PREPARED_FILE = "data/out/contacts_prepared.csv"
BODIES_FILE = "data/out/bodies.json"
CORRECTIONS_FILE = "data/out/corrections.csv"
CONTACTS_FILE = "data/out/contacts.csv"
EDITABLE = ["email", "name", "job_title", "company", "category", "city"]
MAX_SUBJECTS = 5


def read_table(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def by_email(rows):
    # A dictionary email -> row, so we find a contact's row fast.
    result = {}
    for row in rows:
        result[row["email"]] = row
    return result


def read_corrections():
    if not os.path.exists(CORRECTIONS_FILE):
        return {}
    return by_email(read_table(CORRECTIONS_FILE))


def table_rows():
    # Every contact as the band last saw it: the model's answer, or the band's correction.
    corrections = read_corrections()
    with open(BODIES_FILE, encoding="utf-8") as file:
        bodies = json.load(file)
    rows = []
    for contact in read_table(PREPARED_FILE):
        source = corrections.get(contact["email"], contact)
        row = {}
        for column in EDITABLE:
            row[column] = source[column]
        # Read-only columns that help the band sort and remember.
        row["group"] = contact["group"]
        row["last_date"] = contact["last_date"]
        # .get: a contact without saved text (bodies.json older than the table) shows no subjects.
        subjects = bodies.get(contact["email"], {"subjects": []})["subjects"]
        row["subjects"] = " | ".join(subjects[:MAX_SUBJECTS])
        rows.append(row)
    return rows


def save(rows):
    # Keep only the rows the band changed; an unchanged row stays the model's, so a new AI run can improve it.
    model = by_email(read_table(PREPARED_FILE))
    changed = []
    for row in rows:
        original = model.get(row.get("email", ""))
        if original is None:
            continue  # not in our table (the page was older than a new AI run): ignore it
        for column in EDITABLE:
            if str(row.get(column, "")).strip() != original[column].strip():
                changed.append(row)
                break
    with open(CORRECTIONS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=EDITABLE, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(changed)
    return f"Saved. You changed {len(changed)} contacts."


def make_list():
    # Run export.py as the band would in the terminal, and show its report and the result.
    result = subprocess.run([sys.executable, "scripts/export.py"], capture_output=True, text=True)
    report = result.stdout + result.stderr
    if result.returncode == 0:
        report += NEXT_STEPS
    if result.returncode != 0 or not os.path.exists(CONTACTS_FILE):
        return {"report": report, "contacts": []}
    return {"report": report, "contacts": read_table(CONTACTS_FILE)}


class Handler(BaseHTTPRequestHandler):
    def send(self, body, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def wrong_host(self):
        # A web site can point its own name at 127.0.0.1 ("DNS rebinding"). The browser then sends
        # that name in the Host line, so we answer only to our own address.
        if self.headers.get("Host") != f"{ADDRESS}:{PORT}":
            self.send_error(403)
            return True
        return False

    def do_GET(self):
        if self.wrong_host():
            return
        if self.path == "/":
            self.send(open(PAGE_FILE, encoding="utf-8").read(), "text/html; charset=utf-8")
        elif self.path == "/data":
            self.send(json.dumps(table_rows()), "application/json")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.wrong_host():
            return
        # Another web site open in the same browser must not be able to write our files.
        if self.headers.get("Origin") != f"http://{ADDRESS}:{PORT}":
            self.send_error(403)
            return
        if self.path not in ["/save", "/export"]:
            self.send_error(404)
            return
        try:
            report = save(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            # Tell the page what went wrong, so the band does not wait for an answer that never comes.
            self.send(json.dumps({"report": f"Not saved: {error}", "contacts": []}), "application/json")
            return
        if self.path == "/save":
            self.send(json.dumps({"report": report}), "application/json")
        else:
            self.send(json.dumps(make_list()), "application/json")


def main():
    try:
        server = HTTPServer((ADDRESS, PORT), Handler)
    except OSError:
        # Usually the review page from an earlier run is still open in another Terminal window.
        sys.exit(f"Port {PORT} is busy: an older review window is probably still open. Close every Terminal window and double-click run.command again.")
    print(f"The review page is open at http://{ADDRESS}:{PORT}. Close this window when you are done.")
    webbrowser.open(f"http://{ADDRESS}:{PORT}")
    server.serve_forever()


main()
