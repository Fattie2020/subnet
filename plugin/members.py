"""
members.py — who is in the private room, and who is a moderator. Part of the plugin.

In:  the private room as Nicotine+ knows it (owner, operators, members)
Out: the buddy list: room members are "trusted buddies", everyone else is not

Why: the room is the member list, so we never keep a second list by hand.
Only trusted buddies may upload to the admin and see the book (Nicotine+ settings).
"""


def room_members(core, room):
    # Owner, operators and members together. Empty if the room is not known yet.
    private_room = core.chatrooms.private_rooms.get(room)
    if private_room is None:
        return set()
    names = set(private_room.members) | set(private_room.operators)
    if private_room.owner:
        names.add(private_room.owner)
    return names


def is_moderator(core, room, user):
    # Moderators are the room's owner and operators.
    private_room = core.chatrooms.private_rooms.get(room)
    if private_room is None:
        return False
    return user == private_room.owner or user in private_room.operators


def sync(core, room):
    # Make the trusted buddies equal to the room members. Return who lost trust.
    members = room_members(core, room)
    if len(members) == 0:
        # Room not loaded yet (just after login): change nothing, or we would remove everyone.
        return []
    for name in members:
        core.buddies.add_buddy(name)
        if not core.buddies.users[name].is_trusted:
            core.buddies.set_buddy_trusted(name, True)
    removed = []
    for name, buddy in list(core.buddies.users.items()):
        if buddy.is_trusted and name not in members:
            core.buddies.set_buddy_trusted(name, False)
            removed.append(name)
    return removed


def moderators(core, room):
    # The owner and the operators, to tell them that a new list waits.
    private_room = core.chatrooms.private_rooms.get(room)
    if private_room is None:
        return []
    names = list(private_room.operators)
    if private_room.owner and private_room.owner not in names:
        names.append(private_room.owner)
    return names


def room_known(core, room):
    # False just after login: Nicotine+ has not received the room from the server yet.
    return core.chatrooms.private_rooms.get(room) is not None
