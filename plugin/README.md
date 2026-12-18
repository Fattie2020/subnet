# The plugin — setup

## The computer that runs the plugin
1. Nicotine+ 3.3.11 or newer, with its **own** Soulseek account (not a moderator's account:
   the plugin cannot read messages that the admin sends to itself).
2. The listening port (2234) must be **open**. Check: Preferences → Network → Check Port Status.
   - Router: forward TCP 2234 to this computer; give the computer a fixed address (DHCP reservation).
   - macOS firewall: allow incoming connections for Nicotine+.
   - Not on a VPN or a phone hotspot: they cannot open a port.
3. Link this folder into Nicotine+'s plugin folder, then restart Nicotine+:
   `ln -s "$PWD/plugin" ~/.local/share/nicotine/plugins/subnet`
4. Preferences → Plugins: switch on "Subnet admin".
5. Preferences → Chats: accept private room invitations.
6. Preferences → Shares: add `~/Subnet admin/Subnet book` with **Trusted buddies** access.
   The admin must share something, or some bands' apps hide their files from it.
7. Create the private room `SUBNET`. Add moderators as operators.

## A member (band, label or venue)
1. Allow private room invitations in the Soulseek app, then ask a moderator to add you to `SUBNET`.
2. Put your `contacts.csv` in a folder shared only with a group (or buddies) that has the admin in it.
3. Send the private message `!submit` to the admin. A moderator then approves the list.
4. `!remove` deletes your list again.

Send `!help` to the admin for the full steps. All admin texts are in `guide.py`.
