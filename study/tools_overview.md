# The tools around the method — what to know for the exam

The data scripts (`settings` → `export`) are the method; study them line by line with their sheets.
The parts below are tools around the method. You need to say **what they do and where the data goes**,
not how each line works. Their study sheets exist as extra reading.

## run.command — the start button
Runs the data scripts in order for the band, so nobody types commands. Stops at the first error and keeps
the window open with advice. Checks first: an Apple chip (the AI needs it), 6 GB free disk.

## review_server.py + review_page.html — the human check
A small web page that runs **only on the band's own computer** (address 127.0.0.1: no other computer can open it).
The band corrects the AI's answers and marks friends as private. "Save and make my list" runs `export.py`.
Why: the AI makes mistakes; a person decides what leaves the computer. This is our main ethical safeguard.

## kit/make_kit.py — the gift for a new band
- The admin runs it once after each change. It copies the band scripts, the guides, the logos and the AI model
  (from the Hugging Face cache) into `kit/Subnet kit/`, and writes `SHA256SUMS.txt`.
- It starts from an empty folder each time, so no private file (band.txt, data/out) can slip in.
- `START_HERE.html` and `README.txt` welcome the band: what we promise, four steps, where to get help.
- `classify.py` uses `model/` when it exists, so a band works offline after the download.

## plugin/ — a plugin for Nicotine+
A program on one computer in the Soulseek network. It holds the combined book.
- Only members of the private room SUBNET can send it a list or see the book.
- A band sends `!submit`; the admin downloads `contacts.csv` from the band's buddy-only share.
- `check.py` checks the form (columns, email addresses, no private categories). A moderator checks the content
  (`!approve` / `!reject`). Only then does `tree.py` (with `book_map.py` for map.html) put each contact in a folder tree
  (continent / country / city / category / company) that members can browse and search.
- A band can take its list out at any time with `!remove`.
- `guide.py` holds every message the admin sends, so a band always knows the next step.

## Where the data goes (the GDPR answer)
| Data | Where it stays |
|---|---|
| Emails, mail export | Only on the band's computer. Never sent anywhere. |
| AI model work | On the band's computer (the model runs locally). |
| Friends, spam, unknown | Only on the band's computer (`contacts_not_shared.csv`). |
| Work contacts the band approved | `contacts.csv` → the admin → visible to room members only. |

## Questions to expect
- *Why not a website?* No server to pay for or to secure; Soulseek already has rooms, buddies and sharing.
- *Who can remove a contact?* The band that added it (`!remove`) and the moderators (`!remove <band>` for a list, `!remove <email>` for one person, for ever).
- *What if the AI is wrong?* The band corrects it on the review page, and a moderator checks before it is shared.
