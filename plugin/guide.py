"""
guide.py — every text that the admin sends to a band or a moderator. Part of the plugin.

In:  nothing; the other plugin files use these texts
Out: short messages in plain English

Why: a band talks to the admin only through private messages, so each message must say
what happened and what to do next. All texts are in one file, so we can read and improve them together.
Soulseek shows a message as one block of text, so a list uses " — " and numbers, not new lines.
"""

ROOM = "SUBNET"
LIST_NAME = "contacts.csv"

WELCOME = (f"Hello, I am the admin of the Subnet contact book. I am a program, not a person. "
           f"Members of the private room {ROOM} share their work contacts here. Send !help for the steps.")

STARTING = "I just started and do not know the room members yet. Send your message again in one minute."

NOT_MEMBER = (f"The book is only for members of the private room {ROOM}. To join: "
              f"1) In your Soulseek app, allow invitations to private rooms "
              f"(Nicotine+: Preferences → Chats → Accept private room invitations). "
              f"2) Ask a moderator of {ROOM} to add you. 3) When you are in the room, send !help to me.")

HELP = (f"How to share your list: "
        f"1) Make {LIST_NAME} with run.command and the review page (button 'Save and make my list'). "
        f"Do not open and save it in Excel or Numbers: they change the format. "
        f"2) Put {LIST_NAME} in a shared folder whose 'Accessible To' is Buddies (Nicotine+: Preferences → Shares), and add me as a buddy. "
        f"3) Nicotine+: main menu → Rescan Shares. "
        f"4) Send !submit to me. A moderator checks the list; I tell you when it is in the book. "
        f"Other commands: !remove (delete your list from the book), !help. "
        f"Moderators: !pending, !approve <name>, !reject <name> <reason>, !remove <name>, !remove <email> (one person, for ever).")

NO_NAME = "Write the band name after {command}, for example: {command} Big Band. Send !pending to see the names."

UNKNOWN = "I do not know the command {command}. Send !help for the list of commands."

ASKING = (f"I ask your app for its list of shared files, to find {LIST_NAME}. "
          f"This takes up to 2 minutes. Keep your app open.")

NO_FILE_LIST = ("Your app did not send me its list of shared files in 2 minutes. Check: "
                "1) your Soulseek app is open and online; "
                "2) you did not block or ignore me; "
                "3) Nicotine+: Preferences → Network → Check port status says 'open'. "
                "Then send !submit again.")

NOT_FOUND = (f"I see {{folders}} shared folders, but no file named exactly {LIST_NAME}. Check: "
             f"1) the name is {LIST_NAME} (not 'contacts (1).csv' or 'contacts.csv.txt'); "
             f"2) a folder shared only with buddies: you added me as a buddy; "
             f"3) Nicotine+: you did main menu → Rescan Shares after you added the file. Then send !submit again.")

TWO_FILES = (f"I found {{count}} files named {LIST_NAME} in your shares. I do not know which one is right. "
             f"Share only one, rescan your shares, and send !submit again.")

DOWNLOADING = ("I found {path}. The download starts now. I tell you when I have checked it.")

NO_DOWNLOAD = (f"I could not download {LIST_NAME} in 10 minutes. Common causes: "
               f"1) both our computers have a closed port, so Soulseek cannot connect us "
               f"(Nicotine+: Preferences → Network → Check port status; open the port in your router); "
               f"2) a VPN or a phone hotspot (they cannot open a port); "
               f"3) your upload queue is full or your app limits uploads to buddies, and I am not your buddy. "
               f"I keep trying. If nothing happens, fix the cause and send !submit again.")

NOT_ACCEPTED = (f"Your list is not accepted: {{problems}}. "
                f"Make {LIST_NAME} again with run.command (the review page, button 'Make the list') "
                f"and send !submit again.")

ACCEPTED = "Thank you. Your list ({rows} contacts) waits for a moderator. I send you a message when it is in the book."

NEW_LIST = "New list from {band} ({rows} contacts). Send !pending to see all, then !approve {band} or !reject {band} <reason>."

APPROVED = ("Your list is in the book. To see it, browse my shared files. "
            "Send !remove if you want to take it out again.")

REJECTED = "A moderator did not accept your list. Reason: {reason}. Fix it and send !submit again."

REMOVED_BY_MODERATOR = "A moderator removed your list from the book. Ask in the room why."
