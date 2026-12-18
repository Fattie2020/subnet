"""
messages.py — read all emails of a mail export, in either of two formats. Used by extract.py and bodies.py.
read_all() gives only the header facts (sender, recipients, date, newsletter) that extract.py counts.

Folder: Proton Mail export. Each email has a .metadata.json file, an .eml file, or both.
.mbox file: all emails in one file (Gmail Takeout, Apple Mail, Thunderbird).
Folder of .zip or .tgz files: a big export in parts (Google Takeout). Read inside the archives,
without unpacking, so 100 GB of mail needs no extra disk space.

Why: bands use different mail programs. Both formats hold the same standard emails,
so after this step the other scripts do not need to know which one it was.
Python's standard library reads both (the email module), so no extra library is needed.
"""

import json
import os
import tarfile
import zipfile
from datetime import datetime, timezone
from email import policy
from email.parser import BytesHeaderParser, BytesParser
from email.utils import getaddresses, parsedate_to_datetime

# Standard header lines (RFC 2369) that mailing programs add to newsletters and mailing lists.
NEWSLETTER_MARKERS = ["list-unsubscribe:", "list-id:", "precedence: bulk", "precedence: list"]
ARCHIVE_ENDINGS = (".zip", ".tgz", ".tar.gz")


def parse(data):
    # Read one email (its bytes) with the modern rules, so headers and text come out as plain strings.
    return BytesParser(policy=policy.default).parsebytes(data)


def read_mbox_stream(file):
    # An .mbox file read line by line: each line that starts with "From " begins a new email.
    # Each email is given out as soon as it is complete, so only one email is in memory at a time.
    lines = []
    for line in file:
        if line.startswith(b"From "):
            if lines:
                yield parse(b"".join(lines))
            lines = []
        else:
            lines.append(line)
    if lines:
        yield parse(b"".join(lines))


def read_archives(folder):
    # Every email inside the .zip and .tgz files of a folder, one at a time. Nothing is unpacked to disk.
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if name.endswith(".zip"):
            with zipfile.ZipFile(path) as archive:
                for member in archive.namelist():
                    if os.path.basename(member).startswith("._"):
                        continue  # a hidden Mac file ("._name"), not an email
                    if member.endswith(".mbox"):
                        yield from read_mbox_stream(archive.open(member))
                    elif member.endswith(".eml"):
                        yield parse(archive.open(member).read())
        elif name.endswith(ARCHIVE_ENDINGS):
            with tarfile.open(path, "r|gz") as archive:  # "|" = read as a stream, front to back
                for member in archive:
                    if os.path.basename(member.name).startswith("._"):
                        continue
                    if member.name.endswith(".mbox"):
                        yield from read_mbox_stream(archive.extractfile(member))
                    elif member.name.endswith(".eml"):
                        yield parse(archive.extractfile(member).read())


def has_archives(folder):
    # True if the folder holds .zip or .tgz files: then we read inside them.
    for name in os.listdir(folder):
        if name.endswith(ARCHIVE_ENDINGS):
            return True
    return False


def read_eml_folder(folder):
    # Every .eml file of a folder, one at a time, so a large mailbox does not have to fit in memory.
    for name in sorted(os.listdir(folder)):
        if name.endswith(".eml"):
            with open(os.path.join(folder, name), "rb") as file:
                yield parse(file.read())


def read_messages(path):
    # All emails of an .mbox file, a folder of archives, or a folder of .eml files: always one at a time.
    if os.path.isfile(path):
        with open(path, "rb") as file:
            yield from read_mbox_stream(file)
    elif has_archives(path):
        yield from read_archives(path)
    else:
        yield from read_eml_folder(path)


def find_email_ids(folder):
    # One email = one ID. Files named "...(1).json" are copies, so we skip them.
    ids = set()
    for name in os.listdir(folder):
        if name.endswith(".metadata.json"):
            ids.add(name.removesuffix(".metadata.json"))
        elif name.endswith(".eml"):
            ids.add(name.removesuffix(".eml"))
    return ids


def is_newsletter(header_text):
    # True if one of the standard newsletter lines is in the headers.
    header_text = header_text.lower()
    for marker in NEWSLETTER_MARKERS:
        if marker in header_text:
            return True
    return False


def read_metadata(path):
    # The metadata file already lists sender and recipients as name + address.
    with open(path, encoding="utf-8") as file:
        payload = json.load(file)["Payload"]
    sender = (payload["Sender"]["Name"], payload["Sender"]["Address"])
    recipients = []
    for person in payload["ToList"] + payload["CCList"]:
        recipients.append((person["Name"], person["Address"]))
    date = datetime.fromtimestamp(payload["Time"], tz=timezone.utc)
    return sender, recipients, date, is_newsletter(payload["Headers"])


def read_eml(path):
    # No metadata file: read the headers of the email itself (we skip the body here).
    with open(path, "rb") as file:
        return read_headers(BytesHeaderParser(policy=policy.default).parse(file))


def read_headers(headers):
    # Sender, recipients, date and "is a newsletter" from the standard header lines of one email.
    sender = getaddresses([str(headers["From"] or "")])[0]
    recipients = getaddresses([str(headers["To"] or ""), str(headers["Cc"] or "")])
    date = None
    try:
        date = parsedate_to_datetime(str(headers["Date"]))
    except (TypeError, ValueError):
        pass  # no Date line, or one we cannot read ("not a date"): we count the email without a date
    return sender, recipients, date, is_newsletter(headers.as_string())


def read_all(path):
    # One (sender, recipients, date, newsletter) per email, from a Proton folder or an .mbox file.
    emails = []
    if os.path.isfile(path) or has_archives(path):
        for message in read_messages(path):
            emails.append(read_headers(message))
        return emails
    for email_id in sorted(find_email_ids(path)):  # a fixed order, so every run gives the same names
        metadata_path = os.path.join(path, email_id + ".metadata.json")
        if os.path.exists(metadata_path):
            emails.append(read_metadata(metadata_path))
        else:
            emails.append(read_eml(os.path.join(path, email_id + ".eml")))
    return emails
