"""
commands.py — the "!" commands that bands and moderators send to the admin in a private message.

In:  the sender, the message, whether the sender is a moderator
Out: an answer for the sender, True if the book changed (then the plugin rescans the share),
     and messages for other people (the band, when a moderator approves, rejects or removes its list)

Why: Soulseek has no buttons for us, but every member can send a private message.
Bands: !help, !remove. Moderators also: !pending, !approve <band>, !reject <band> <reason>, !remove <band>,
!remove <email> (one person, for ever: the address goes on the do-not-list).
!submit is in __init__.py, because it needs Nicotine+ itself.
A Soulseek name can have spaces ("Big Band"), so a band name is the rest of the line, not one word.
"""

import os

import check
import guide
import tree


def list_file(folder, band):
    band = band.replace("/", "_").replace("\\", "_")  # a name must not make a path
    return os.path.join(folder, band + ".csv")


def pending_names():
    names = []
    if os.path.exists(check.PENDING_FOLDER):
        for name in sorted(os.listdir(check.PENDING_FOLDER)):
            names.append(name.removesuffix(".csv"))
    return names


def remove(band):
    # Delete the band's pending and approved list, then build the book again.
    found = False
    for folder in [check.PENDING_FOLDER, tree.APPROVED_FOLDER]:
        if os.path.exists(list_file(folder, band)):
            os.remove(list_file(folder, band))
            found = True
    if not found:
        return f"There is no list from {band}. Send !pending to see the waiting lists.", False
    tree.main()
    return f"The list from {band} is removed from the book.", True


def block(email):
    # Put one person on the do-not-list. tree.py leaves them out of every list, also future ones.
    email = email.strip().lower()
    if email in tree.read_do_not_list():
        return f"{email} is already on the do-not-list.", False
    with open(tree.DO_NOT_LIST_FILE, "a", encoding="utf-8") as file:
        file.write(email + "\n")
    tree.main()
    return f"{email} is on the do-not-list and out of the book.", True


def approve(band):
    pending = list_file(check.PENDING_FOLDER, band)
    if not os.path.exists(pending):
        return f"No list from {band} is waiting. Send !pending to see the names.", False
    os.makedirs(tree.APPROVED_FOLDER, exist_ok=True)
    os.replace(pending, list_file(tree.APPROVED_FOLDER, band))
    tree.main()
    return f"Approved: the list from {band} is in the book. I told {band}.", True


def reject(rest):
    # The band name can have spaces, so find the waiting name that the line starts with.
    for band in pending_names():
        if rest == band or rest.startswith(band + " "):
            reason = rest[len(band):].strip()
            if reason == "":
                reason = "no reason given"
            os.remove(list_file(check.PENDING_FOLDER, band))
            return f"Rejected the list from {band}. I told {band}.", band, reason
    return f"No list from '{rest}' is waiting. Send !pending to see the names.", None, ""


def moderator_command(command, rest):
    # Return the answer, True if the book changed, and messages for other people as (name, text).
    messages = []
    if command == "!pending":
        names = pending_names()
        if len(names) == 0:
            return "Nothing is waiting.", False, messages
        return "Waiting: " + ", ".join(names), False, messages
    if command == "!approve" and rest:
        answer, changed = approve(rest)
        if changed:
            messages.append((rest, guide.APPROVED))
        return answer, changed, messages
    if command == "!reject" and rest:
        answer, band, reason = reject(rest)
        if band:
            messages.append((band, guide.REJECTED.format(reason=reason)))
        return answer, False, messages
    # A band's list first: a Soulseek name may contain "@". Else an address means one person.
    if command == "!remove" and "@" in rest and not os.path.exists(list_file(tree.APPROVED_FOLDER, rest)):
        answer, changed = block(rest)
        return answer, changed, messages
    if command == "!remove" and rest:
        answer, changed = remove(rest)
        if changed:
            messages.append((rest, guide.REMOVED_BY_MODERATOR))
        return answer, changed, messages
    if command in ["!approve", "!reject", "!remove"]:
        return guide.NO_NAME.format(command=command), False, messages
    return guide.UNKNOWN.format(command=command), False, messages


def handle(user, line, moderator):
    command = line.split()[0].lower()
    rest = line[len(command):].strip()
    if command == "!help":
        return guide.HELP, False, []
    if command == "!remove" and not rest:
        answer, changed = remove(user)
        return answer, changed, []
    if moderator:
        return moderator_command(command, rest)
    return guide.UNKNOWN.format(command=command), False, []
