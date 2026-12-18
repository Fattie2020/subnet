# Architecture

How the project fits together: from one band's inbox to a contact book that member bands share.
Decided 2026-12-17. See `EVOLUTION.md` for why and what we rejected.

## The idea in one paragraph

Every band has an inbox full of people who book, press, print and play: knowledge it built through its
own work. Our scripts turn that inbox into a list of work contacts, on the band's own computer.
Bands that share their list join a network. An "admin" program on Soulseek holds the combined book.
Each member band uploads its own list to the admin. The admin turns every contact into a small file
in a folder tree (continent / country / city / category / company), so members find contacts with the normal Soulseek
browse and search, the same way they find music. Non-members cannot see the folder.

```
 band's inbox (.eml)                                 Soulseek: private room "SUBNET"
        │                                      ┌─────────────────────────────────────────┐
        ▼  on the band's own computer          │ admin (Nicotine+ headless + plugin)    │
 extract → filter → bodies → classify → export │  received/<band>/contacts.csv           │
                                 contacts.csv ─┼─► upload ─► plugin checks, builds:      │
                                               │  Subnet book/Europe/France/Lyon/venue/  │
                                               │    Club Example · club.example · SN-4F7K  │
                                               └───────────────▲─────────────────────────┘
                                                               │ browse folders or room search
                                                        member bands (room members)
```

## Part 1 — Scripts (one band, one computer)

Each script does one job and writes its result to `data/out/`, so you can look between steps.

| Script | In | Out | Job |
|---|---|---|---|
| `settings.py` | the band's answers | `band.txt` | band name, address, mail export, member names and addresses |
| `extract.py` | mail export (Proton folder or .mbox) | `contacts_raw.csv` | read senders and receivers, mark newsletters |
| `filter.py` | `contacts_raw.csv` | `contacts_kept.csv` | remove noise, robots, band members |
| `bodies.py` | mail export + kept list | `bodies.json` | email text per contact, without quoted replies |
| `classify.py` | kept list + bodies | `contacts_classified.csv` | local AI says category, city, company, job title, is_person |
| `colleagues.py` | classified list | `contacts_prepared.csv` | fill a missing city or company from colleagues; add `group` |
| `review_server.py` | prepared list + bodies | `corrections.csv` | the band checks and corrects every contact in one table in the browser |
| `export.py` | prepared list + corrections | `contacts.csv` | keep only work contacts; this is what the band shares |

`band.py` and `messages.py` are helpers that other scripts use: they read `band.txt` and the two mail formats.
`run.command` runs all steps with a double-click.

**AI model:** runs on the band's computer, so no email text leaves it. Outlines forces a fixed answer
form. The model may say "unknown", and must not guess. Model size depends on the laptop:
every band uses Gemma 4 E4B (about 4 GB), so it runs on any Apple-silicon Mac. The larger models we tested
are in `EVOLUTION.md`.

**A person checks before sharing.** On the review page the band corrects any cell, then reads `contacts.csv` before it shares.
The machine suggests; the band decides.

## Part 2 — What is shared

Only **work contacts**: musician, venue, festival, label, agent, promoter, studio, press, service.
Never `friend`, `spam`, `unknown` or a blank category.

`contacts.csv` columns: `name, job_title, company, email, category, city, added_by, date_added`.
`added_by` becomes the band's SN code in the book: members see that bands give, not which band gave what.

## Part 3 — The admin (Soulseek)

Changed 2026-12-17: the book is a folder tree, not a chat command. See `EVOLUTION.md`.

**Why Soulseek:** underground musicians already use it. Nothing new to install for most members.

**Why Nicotine+, not the official Soulseek app:** Nicotine+ is open source, written in Python, has
plugins and runs headless (`nicotine --headless`, no windows). So it can run all day on a small
computer as a service. The official app cannot do this. Members can use either app.

**Soulseek already has most of what we need** (checked in the Soulseek protocol notes and the
Nicotine+ 3.3.11 source):

| Soulseek feature | Our use |
|---|---|
| Private room: 1 owner, operators, members | The room is the network. Room members are member bands. Operators are the moderators. No `members.txt`. |
| Upload permission "trusted buddies only" | Only member bands can send a file to the admin. |
| Received files go to `received/<sender>/` | Each band gets its own folder, named by its Soulseek account. A band cannot write into another band's folder. |
| Share a folder with buddies only | Only members can browse and search the book. |
| Browse a user's folders; search by words | Members find contacts like music. |

**How a band adds or changes its list:**
1. An operator adds the band to the private room. The plugin makes the band a trusted buddy
   (`private_room_member_added_notification`).
2. The band uploads its `contacts.csv` to the admin ("upload to user" in the app).
3. The plugin reacts (`download_finished_notification`): it checks the columns, then puts the list in
   `pending/<band>/`. A moderator checks it and sends `!approve <band>` (or `!reject <band> <reason>`).
4. The plugin builds the folder tree again and asks Nicotine+ to rescan the share.
5. A new upload replaces the band's old list, so each band manages its own part.
6. `!remove` from a band deletes its list. A band that leaves the room loses its trusted-buddy status
   and its list (`private_room_member_removed_notification`).

**The folder tree: the path is the data.** Soulseek search reads only folder and file names, not tags
and not the text inside files (checked in `pynicotine/shares.py`: the word index is built from the path;
audio tags are read only for bitrate and length). So the plugin writes one small file per contact:

```
Subnet book/
  Europe/
    France/
      Lyon/
        venue/
          Club Example/Ann Lee · booker · ann@club.example .txt   ← the file holds the full card
        festival/
          Fest Example/Bo Kim · bo@fest.example .txt
    Switzerland/
      Bern/venue/Hall Example/Info · info@hall.example .txt
  _no city/
    label/…
```

- **Browse:** open Europe → France → Lyon → venue. The file name already shows the contact.
- **Search:** each level is a word: `lyon venue`, `france label`, `europe festival`, or an email address.
- **Country and continent** come from a city list in the plugin (`Lyon → France → Europe`): exact, no
  guessing by the model. A city not in the list goes to `_unknown country/`, and a moderator adds it.
- **Clean names:** no `/` in names; long names are cut, so the path stays under about 200 characters
  (Windows and some clients refuse longer paths). Search reads `@` and `.` as spaces, so the file name
  shows `booking club.example`; the full address is inside the file.
- **Who shared it:** the card inside the file says "Shared by SN-4F7K", a random code per band, never the band
  name. One person shared by several bands is one file that lists every code. Only the admin's
  `member_ids.csv` links codes to bands.
- **Do-not-list:** `!remove <email>` puts a person on `do_not_list.txt`; `tree.py` leaves them out of every
  list, also lists sent later.

**Notes on a contact (planned):** Soulseek cannot change a file on another computer. So a band
downloads a contact's `.txt` file, writes new lines under `notes:`, and uploads it back to the admin.
The plugin finds the contact by the file name, keeps only the new lines, and saves them with the band's
name and the date (`- 2026-12 [bandB] paid on time, good sound`). The moderator check applies, like for lists.
`tree.py` writes all notes inside the contact's file, and `(2 notes)` in its name. Moderators can delete a
note. Rule for members: notes are about work (fee, sound, organisation), never private life. A note about
a named person is personal data (GDPR): that person can ask to see or correct it.

**Room tickers (no code):** each member sets 1 short line that the whole room sees, for example
"on tour in March, need Lyon". Good for requests and news; notes are for knowledge about a contact.

**The plugin** must use only the Python standard library: Nicotine+ for Mac and Windows has its own
closed Python. It must be `class Plugin(BasePlugin)`: Nicotine+ requires a class, an exception to our
"no classes" rule. Commands: `!approve`, `!reject`, `!pending` (moderators), `!remove` (bands).

**Option, not decided:** the small model on the admin's computer could mark rows that look like
private people in a new upload, to help the moderator. It reads only the CSV rows, never email text. It must
run as a separate local server (`mlx_lm.server`), because the plugin cannot load it.

## Part 3b — The public kit folder (Soulseek)

The admin also shares one **public** folder. Any Soulseek user can browse and download it, also a
band that is not a member yet. This is how a new band gets everything it needs to make its own list.

```
Subnet kit/
  START_HERE.html     the welcome page, with the logo: promises, four steps, help
  README.txt          the same in plain text, with the banner
  run.command         starts everything
  scripts/            the scripts a band runs (no study helpers, no plugin, no baseline.py)
  assets/             banner and logos
  model/              gemma-4-e4b-it-4bit (about 4.8 GB) + LICENSE.txt (Apache 2.0)
  BAND_GUIDE.md, HAVING_ISSUES.md
  SHA256SUMS.txt      the hash of every file, to check that nobody changed them
```

- **Why public:** the tool travels like the music, from peer to peer, without a company's website.
  A band can work offline after the download.
- **Never in this folder:** any contact list, email text or log. Contact lists stay in the members-only
  book folder.
- **Hash check:** a peer can share a changed copy (for example weights that label contacts wrongly).
  The band compares the hashes with the list that the admin posts. `.safetensors` files cannot run code.
- **Licence:** Gemma 4 is under Apache 2.0, which allows sharing if the licence text goes with the model.
- **Built by** `kit/make_kit.py` (admin, 2026-12-18). It prints the hash of `SHA256SUMS.txt`; the admin posts
  it in the room, so a band can check the list itself.
- **The scripts point to the local model folder**, so `classify.py` does not need Hugging Face.

## Why not a website

The practical reasons for Soulseek are in Part 3. This is the political reason, in two readings.

**Marx: who owns the means of distribution.**
- A contact list is the product of labour: years of unpaid emails, shows and favours. Today one band
  keeps it, or a few gatekeepers (bookers, agencies) keep it and others pay to reach them. That access
  works like a rent.
- A website is a platform. The owner of the server owns the network: the data, the rules and the value.
  The members do the work; the owner keeps what it produces ("platform capitalism", Srnicek 2016).
  The usual end is fees, ads, data sales or a sale. Bandcamp, built by and for independent music, was
  sold to Epic Games in 2022 and to Songtradr in 2023.
- On Soulseek, files go from computer to computer. The users keep the means of distribution. Nobody
  owns the book as a product, so nobody can sell it. The knowledge moves from enclosure to commons.

**Mauss: why people share at all.**
- Marx explains why not a website. He does not explain why a band gives its list away. Mauss does: on
  Soulseek, sharing makes obligations and status, not payment. "Give a list, get the book" is a gift
  exchange. The SN code on each contact marks the gift, but hides the giver: a booker should not know which band shared them.

**Weak points (say these in the exam).**
- Soulseek is not pure: one person runs its central server. The admin also runs on one computer. This
  is less central than a website, but it is still central.
- The moderators are new gatekeepers. Subnet moves power; it does not remove it.
- The people in the book are workers too. A booker at a venue becomes a shared resource without being
  asked. This is why the GDPR rules (tell every person, one way out) are part of the argument, not an
  extra.
- Free is not fair. A band with a big inbox gives much more than a new band gets back. A gift economy
  can also make debts and status differences.
- It is not a commons yet. A commons needs shared rules, made by its users (Ostrom). Today the book is
  made of the members' lists, but the admin keeps the ordered copy and the moderators decide. What the members already control is their own part:
  `!remove` deletes their list at once, with no person involved, and the book is built again without it.

**From a pool to a commons (future work).**
- The right to leave and a full commons pull apart. A commons stays when a member leaves; GDPR and
  `!remove` need one place where a record can be deleted. Copies that members already downloaded cannot
  be deleted by any script: removal there is a promise, not a guarantee.
- More commands can move power from the admin to the room, one at a time. Ideas:
  - delete a member's list when they leave the room (now only logged, for a moderator to act on);
  - `!vote approve <band>`: the room approves a new list, not one moderator;
  - `!vote moderator <name>`: the room chooses its moderators;
  - `!rules`: show the rules the room agreed on.
- More than one admin: several members each run a copy and share the work of removal.
- A data cooperative: an association that the members own, which is the GDPR controller. This makes
  the ownership legal, not only technical.

## Part 4 — Who can join

1. **Share your own:** a band runs the scripts and sends its `contacts.csv` to the admin. It waits in
   `pending/` until a moderator approves it. Then the band is a member.
2. **Apply by email:** a person writes to the network's address; a moderator decides.

## Rules that protect people

| Rule | Why |
|---|---|
| A moderator approves every shared list | One bad list harms all members and the people in it. |
| Only work contacts | Work addresses are published to be found by bands (GDPR legitimate interest). Private people are never shared. |
| Only room members can see the book | Non-members cannot browse or search it. (A member can still copy all of it; the old "5 answers" limit is gone. Trust between members replaces it.) |
| `SN-` code on every card | Members see that a contact was shared, not which band shared it. |
| Remove on request | One line in `contact_book.csv`. The admin is the one place to delete; tell members to delete local copies. |
| Email text never leaves the band's computer | The AI model is local. |
| Tell every person in the book | GDPR Article 14: the data did not come from them, so they must be told within one month. When a contact first enters the book, the admin sends one short email: "you are in Subnet, a contact book shared by DIY bands, labels and venues; run by [controller]; reply STOP to be removed". |
| One way out | A reply STOP, or a mail to the network address, removes the person (right to object). The address goes on a block list, so another list cannot add it again. |
| Role addresses first | `booking@venue` before `marie@venue`. A named person only when the company has no role address (data minimisation). |
| Written balance test | A one-page "legitimate interest assessment": our interest, why it is needed, the person's expectations, the safeguards above. Kept with `EVOLUTION.md`. |

## Limits (say these in the exam)

- Soulseek has one central server run by a small team. If it stops, the admin stops. The data stays.
- The admin runs on one computer. If it is off, nobody can browse or search the book.
- Soulseek stores no files on its server; files go from computer to computer. That is why the admin
  holds one copy: without it, a band's list is only there when that band is online.
- Nicotine+'s plugin interface is not formally documented; updates may need small fixes.
- Soulseek is linked with music piracy. We share only our own contact files.
- Moderators hold power over who joins. Who chooses the moderators, and how they are replaced, is a decision for
  the members, not for us. Write it down as a short rule before the network starts.
- The AI makes errors, for example a city taken from a train ticket. The band's check before sharing is
  the safety net.

## Not chosen (details in `EVOLUTION.md`)

Public map with personal contacts (GDPR, spam) · IPFS (cannot delete) · WhatsApp (no third-party
mini apps) · AT Protocol Spaces and Keyhive (still alpha) · maps inside the chat (the admin's text
answers are more useful for booking a tour). Delta Chat + webxdc is a good second option if Soulseek
fails.

## Build order

1. Finish the scripts: `export.py`.
2. Plugin: room hooks, upload check, `pending/`, moderator commands, folder tree builder, city list.
   Test with one member and one non-member account.
3. Run the admin headless on a small always-on computer.
4. Later, maybe: welcome message when a band joins the room; room tickers ("on tour in March, need
   Lyon"); Soulseek interests as genre tags.
