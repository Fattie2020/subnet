"""
__init__.py — a plugin for Nicotine+. It connects Soulseek events to our scripts.

In:  Nicotine+ events: room members change, a band's file list arrives, a download finishes,
     a private message
Out: trusted buddies = room members; lists in pending/ and approved/; the book folder; answers

Why: Nicotine+ requires one class named Plugin. This is the only class in the project.
It does no work itself: members.py, check.py, commands.py and tree.py do the work; guide.py has the texts.
Every step answers the band, and a step that can hang (a file list, a download) has a timer,
so a band never waits without news. Setup: see plugin/README.md.
"""

import os

from pynicotine.events import events
from pynicotine.pluginsystem import BasePlugin

import check
import commands
import guide
import members
import tree

ADMIN_FOLDER = os.path.join(os.path.expanduser("~"), "Subnet admin")
FILE_LIST_SECONDS = 120
DOWNLOAD_SECONDS = 600
ROOM_EVENTS = ["private-room-users", "private-room-add-user", "private-room-remove-user",
               "private-room-operators", "private-room-operator-added", "private-room-operator-removed"]


class Plugin(BasePlugin):

    def init(self):
        # The scripts use folders relative to the project; here they live in the admin folder.
        check.PENDING_FOLDER = os.path.join(ADMIN_FOLDER, "pending")
        tree.APPROVED_FOLDER = os.path.join(ADMIN_FOLDER, "approved")
        tree.BOOK_FOLDER = os.path.join(ADMIN_FOLDER, "Subnet book")
        tree.CITIES_FILE = os.path.join(self.path, "cities.csv")
        tree.IDS_FILE = os.path.join(ADMIN_FOLDER, "member_ids.csv")
        tree.DO_NOT_LIST_FILE = os.path.join(ADMIN_FOLDER, "do_not_list.txt")
        tree.book_map.LEAFLET_FOLDER = os.path.join(self.path, "leaflet")
        os.makedirs(tree.APPROVED_FOLDER, exist_ok=True)
        for event_name in ROOM_EVENTS:
            events.connect(event_name, self.room_changed)
        events.connect("shared-file-list-response", self.shares_arrived)
        self.asked = {}        # band -> timer: we wait for its file list
        self.downloading = {}  # band -> timer: we wait for its contacts.csv
        self.welcomed = set()  # people who got the welcome text (only once, so two programs never loop)

    def disable(self):
        for event_name in ROOM_EVENTS:
            events.disconnect(event_name, self.room_changed)
        events.disconnect("shared-file-list-response", self.shares_arrived)

    def tell(self, user, text):
        self.send_private(user, text, show_ui=False)

    def room_changed(self, *_message):
        # Any change in the room: make the trusted buddies equal to the members again.
        for name in members.sync(self.core, guide.ROOM):
            self.log("%s left the room and lost trust. A moderator can !remove %s.", (name, name))

    def submit(self, user):
        # SoulseekQt cannot push a file, so the admin asks for the band's file list.
        self.asked[user] = events.schedule(FILE_LIST_SECONDS, self.no_file_list, callback_args=(user,))
        self.core.userbrowse.request_user_shares(user)
        self.tell(user, guide.ASKING)

    def no_file_list(self, user):
        if self.asked.pop(user, None) is not None:
            self.tell(user, guide.NO_FILE_LIST)

    def no_download(self, user):
        if self.downloading.pop(user, None) is not None:
            self.tell(user, guide.NO_DOWNLOAD)

    def shares_arrived(self, message):
        # A file list arrived. If the band asked, download its contacts.csv.
        user = message.username
        if user not in self.asked:
            return
        events.cancel_scheduled(self.asked.pop(user))
        found = []
        for folder, files in message.list + message.privatelist:
            for file_info in files:
                if file_info[1].lower() == guide.LIST_NAME:
                    found.append((folder + "\\" + file_info[1], file_info[2]))
        if len(found) == 0:
            self.tell(user, guide.NOT_FOUND.format(folders=len(message.list) + len(message.privatelist)))
        elif len(found) > 1:
            self.tell(user, guide.TWO_FILES.format(count=len(found)))
        else:
            path, size = found[0]
            self.core.downloads.enqueue_download(user, path, os.path.join(ADMIN_FOLDER, "incoming"), size)
            self.downloading[user] = events.schedule(DOWNLOAD_SECONDS, self.no_download, callback_args=(user,))
            self.tell(user, guide.DOWNLOADING.format(path=path))

    def download_finished_notification(self, user, virtual_path, real_path):
        # A band "uploaded to us"; for Nicotine+ this is a finished download. Only lists we asked for.
        if user not in self.downloading or not virtual_path.lower().endswith(guide.LIST_NAME):
            return
        events.cancel_scheduled(self.downloading.pop(user))
        problems = check.accept(real_path, user)
        if len(problems) > 0:
            self.tell(user, guide.NOT_ACCEPTED.format(problems="; ".join(problems)))
            return
        rows = check.count_rows(real_path)
        self.tell(user, guide.ACCEPTED.format(rows=rows))
        for moderator in members.moderators(self.core, guide.ROOM):
            self.tell(moderator, guide.NEW_LIST.format(band=user, rows=rows))

    def incoming_private_chat_notification(self, user, line):
        # Plain text gets the welcome once; a "!" command always gets an answer.
        if not line.startswith("!"):
            if user not in self.welcomed:
                self.welcomed.add(user)
                self.tell(user, guide.WELCOME)
        elif not members.room_known(self.core, guide.ROOM):
            self.tell(user, guide.STARTING)
        elif user not in members.room_members(self.core, guide.ROOM):
            self.tell(user, guide.NOT_MEMBER)
        elif line.split()[0].lower() == "!submit":
            self.submit(user)
        else:
            self.command(user, line)

    def command(self, user, line):
        answer, changed, messages = commands.handle(user, line, members.is_moderator(self.core, guide.ROOM, user))
        self.tell(user, answer)
        for name, text in messages:
            self.tell(name, text)
        if changed:
            # Nicotine+ reads the shared folders again, so search finds the new files.
            self.core.shares.rescan_shares()
