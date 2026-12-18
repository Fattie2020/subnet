# Subnet

<img src="assets/subnet_banner.png" alt="Subnet: a fish in a net" width="100%">

A peer-to-peer network for sharing booking contacts between DIY bands, labels and venues, hosted on Soulseek.

## What it is

Every DIY band, label and venue has an inbox full of people who book, play, print, record and write
about music. This knowledge is built through years of work, but it stays locked in one inbox.
A new band starts from zero, and writes to the same wrong addresses that others already tried.

Subnet lets the scene share this knowledge without a company in the middle:

1. **On your own computer**, a set of small scripts reads your mail export and makes a list of your
   work contacts: venues, festivals, labels, promoters, studios, press. A small AI model runs on your
   own computer, so no email leaves it.
2. **You check every contact** on a simple page in your browser, and you decide what to share.
   Friends, family and anything private stay out.
3. **You send the list to the admin** on Soulseek: an automatic account in the private room `SUBNET`.
   A moderator (a person) checks it, and the admin files it into the shared contact book.
4. **Members browse and search the book** with the normal Soulseek tools, the same way they find music.
   The book is made only of the members' lists. The admin writes nothing in it: it puts the lists in
   order, as a folder tree `continent / country / city / category / company`, and keeps a copy online.
   Each contact names the member who gave it, so members browse each other's contributions.

```
 your inbox ──► scripts on your computer ──► your list ──► admin on Soulseek ──► the shared book
                (AI runs locally)            (you check it)  (a moderator approves)   (members browse it)
```

**Give a list, get the book.** You share your contacts, and in return you see the contacts of every
other member. A band on its first tour finds the venues that other bands already played.

**Only want your own contacts in order?** Run the scripts, skip the sharing, and keep `contacts.csv`
for yourself. Ten years of inbox, sorted in one evening, and nobody else sees it. This works for anyone
who works in music: a band, a label, a venue, a booker, a sound engineer. The categories are music
categories, so other jobs do not fit.

## Why Soulseek

- Underground musicians already use it. Most members have nothing new to install.
- It is peer-to-peer: the lists come from the members' computers, and the admin keeps the ordered copy.
  No company's server is involved.
- It already has private rooms, buddy lists and folders that only trusted people can see.
  Subnet uses these parts.
- It is not a platform. A website has an owner, and the owner keeps what the members build: the data,
  the rules, and the price when it is sold. On Soulseek, nobody can sell the book. For now it is a
  pool of the members' lists, put in order by an admin. Each member controls their own part:
  `!remove` takes it out at once.
  The aim is a commons, owned and governed by its members; more commands can move power from the
  admin to the room. The argument, and its weak points, are in
  [ARCHITECTURE.md](ARCHITECTURE.md#why-not-a-website).

<p>
  <img src="assets/soulseek.png" alt="Soulseek logo" height="64">
  &nbsp;&nbsp;
  <img src="assets/nicotine.png" alt="Nicotine+ logo" height="64">
</p>

**Soulseek and Nicotine+.** Soulseek is the network. To use it, you need an app. The official app is
SoulseekQt. [Nicotine+](https://nicotine-plus.org) is a second app: free, open source and written in Python.
Members can use either app. The admin account runs on Nicotine+, because Nicotine+ accepts plugins
(small extra programs) and can run all day without a window. Subnet adds one plugin: it receives the
lists, checks them and builds the book.

## Languages

Emails can be in any language. The AI model (Gemma 4) reads more than 35 languages well, so a mailbox
in French, Dutch, German, Spanish, Italian, Portuguese or Polish works the same as one in English.
Two smaller parts are written for a fixed set of languages:

- Old quoted replies are cut in English, French, Dutch, German, Spanish, Italian, Portuguese and Polish.
  In other languages the old text stays in; the result is still usable, but less exact.
- City names in their local, English and French forms (Köln, Cologne; Praha, Prague) go into one folder
  in the book. A city that is not in the list (`plugin/cities.csv`) gets its own folder.

The texts that you read (the guides, the review page, the admin's messages) are in English for now.

## Big mailboxes

Big mailboxes (100,000 emails or more) work. Google Takeout gives the export in many `.zip` or `.tgz` parts.

**Do not unpack the zips.** Put all the parts in one folder and give that folder. Subnet reads inside the
archives, one email at a time, so it needs no extra disk space and little memory.

**It takes as long as it takes.** On our test mailbox (2,686 emails, 323 contacts after filtering) the full run took about 12 minutes on a Mac Studio (M1 Ultra), on 2026-12-18: reading the mail took 15 seconds, the AI took 11 minutes (about 2 seconds for each contact). The AI model comes in the kit, so nothing is downloaded. Your time depends
on the size of the mailbox and on the speed of your computer's GPU, which runs the AI model.
After each run, `data/out/times.txt` shows how long each step took.

**A stopped run is not lost.** Each AI answer is saved at once. If the run stops, start it again: the AI
continues where it stopped. A later run asks the AI only about new or changed contacts, so it is much faster.

## Why a local AI model

We chose an AI model that runs on your own computer. Your emails do not go to the cloud or to an AI
company. Nothing leaves your computer until you submit your checked list.

## Who can join

DIY bands, small labels, venues, promoters and collectives that book their own shows.
Only members of the private room `SUBNET` can send a list or see the book. A moderator adds new members.

## Privacy and the people in the book

- The emails never leave your computer. Only the list that you check and approve is shared.
- Only work contacts are shared, never friends, spam or unknown people.
- Each contact shows an ID code ("Shared by SN-4F7K"), not a band name. A booker cannot see which
  band shared their address. Only the admin keeps the list of names and codes, so a moderator can still
  remove a list or answer a removal request.
- A member can remove their list at any time (`!remove`), and a moderator can remove any person for ever (`!remove <email>`).
- The people in the book did not ask to be in it. Anyone can ask to be removed, and a moderator
  removes them from the book.
- Email addresses are personal data (GDPR). Subnet shares them on the basis of "legitimate interest":
  these addresses exist to receive booking requests. In return, every person in the book is told that
  they are in it, by whom, and how to leave. Role addresses (`booking@…`) come before named people.
  The ethical choices are written in `EVOLUTION.md`.

## Limits

- The ordered copy lives on one computer. If that computer is off, nobody can browse the book.
- Soulseek has one central server. If it stops, the room stops, but the data stays.
- A member can copy the whole book. Trust between members protects it, not a technical lock.

## What members see in Nicotine+

Members browse the shared folder of the admin account `SUBNET`: continent, country, city, category,
company, then one small text file per contact.

![The book in Nicotine+: a placeholder picture with example contacts.](docs/images/book_in_nicotine.png)

## The map

The book also comes as one map page, `map.html`, in the book folder. Download it from the admin like the
rest of the book and open it in your browser: a dot for each city, click it to see the contacts, filter by
category. It is made from the same approved lists as the folders, so the two always agree. There is no
website, no server and no login: who can download the book can see the map. The map pictures come from
OpenStreetMap; the contacts stay inside the file. The map library (Leaflet) is in the book folder too,
so the page does not depend on another website.

![The map with Paris opened. The names are placeholders, not real contacts.](docs/images/map_example.png)

The same contacts are also in `book.geojson`, the open standard file for map data. Other map tools
(QGIS, uMap, Google My Maps) and a later website can read it directly.

## Get started

Everything happens in Soulseek (or Nicotine+):

1. **Get the kit from the admin.** In Soulseek, look up the admin user `SUBNET`, browse its shared
   files, and download the folder `Subnet kit`. Do not search for the file: other users may share
   changed copies under the same name. The kit holds the scripts, the AI model (about 5 GB) and the instructions. Open `START_HERE.html` first.
2. **Run it.** Double-click `run.command`. It asks five short questions (who you are, where your mail
   export is), then reads your mail and sorts your contacts. This takes 15 to 60 minutes; nothing leaves
   your computer. At the end a page opens in your browser: you check every contact, mark friends as
   private, and save your list as `contacts.csv`.
3. **Apply with your list.** In Nicotine+, share `contacts.csv` with the admin and send it the message
   `!submit`. The admin downloads the list, checks it, and tells you each step. A moderator approves it,
   and you are a member: you can browse the whole book. Send `!remove` at any time to take your list out.

You need a Mac with an Apple chip (M1 or newer), about 6 GB of free disk space, and an export of your
mailbox with the Sent folder. Step by step: [BAND_GUIDE.md](BAND_GUIDE.md).

**Running the plugin:** read [plugin/README.md](plugin/README.md).

## Having issues?

Read [HAVING_ISSUES.md](HAVING_ISSUES.md): fixes for the kit, the mail export, the AI model, closed
ports and router problems, and the messages from the admin.

## How the project is built

| Folder or file | What it holds |
|---|---|
| `run.command` | Runs every step with a double-click. |
| `scripts/` | The steps on a member's computer. One script = one job, each writes a file to `data/out/`. |
| `plugin/` | A plugin for Nicotine+ (an open-source Soulseek app). |
| `study/` | A study sheet for every script: each line of code with a note. |
| `assets/` | The logo and the terminal banner. |
| `data/` | Your mail export (`raw/`) and the results (`out/`). Private: git never stores it. |

The steps on your computer, in order:

| Script | Job |
|---|---|
| `settings.py` | Ask who you are and where your mail export is (saved in `band.txt`). |
| `extract.py` | Read every sender and receiver from the mail export. |
| `filter.py` | Remove robots, newsletters and your own people. |
| `bodies.py` | Collect a few email texts for each contact. |
| `classify.py` | The local AI reads them: category, city, company, job title. |
| `colleagues.py` | Fill a missing city or company from colleagues at the same place. |
| `review_server.py` | The page in your browser where you check and correct every contact. |
| `export.py` | Make `contacts.csv`: only work contacts, ready to share. |

Run one step alone from the terminal:

    uv run --no-project python scripts/<name>.py

For the full design, read [ARCHITECTURE.md](ARCHITECTURE.md).

## Research

Subnet is also a research project in digital anthropology. The code is kept simple on purpose:
every line must be easy to read and explain.

**Research question (draft):**
How does booking knowledge move in the underground music scene, and what changes
when this private, inbox-held knowledge becomes shared infrastructure?

- Who are the gatekeepers (bookers, venues, labels), and where are they?
- What does an inbox show about how a DIY career is built?
- What is gained and what is risked (privacy, trust, power) when this knowledge is shared?

## Documents

- [ARCHITECTURE.md](ARCHITECTURE.md) — how the parts fit together, and the limits.
- [EVOLUTION.md](EVOLUTION.md) — every step, decision and dead end, with the reasons.
- [GLOSSARY.md](GLOSSARY.md) — the technical words, in plain English.
- [study/tools_overview.md](study/tools_overview.md) — the plugin and the review page, in one page.
- [CLAUDE.md](CLAUDE.md) — the rules for the AI assistant that helps write the code.
