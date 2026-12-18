# Evolution of the project

The story of D-GUME, step by step: what we did, what we decided, and why.
We use it to explain the project in the exam.

Each entry has a date and these parts:
- **What:** what we did.
- **Why:** the reason.
- **Choices:** other options and why we did not take them (if any).
- **Open:** questions that are still open (if any).

---

## 2026-12-17 — The idea

**What:** We started a project to help underground musicians, self-booked artists and small labels
find bookers, venues and labels. The source is about 7 GB of email (JSON) from our band.
The plan: read the emails, find the contacts, make a CSV, and show the contacts on an interactive map.
Other musicians can ask for access by giving their own contacts in a fixed format.

**Why:** In the underground scene, booking knowledge is in private inboxes. Each band must learn it again.
Sharing it is a form of mutual aid.

**Open:**
- Privacy (GDPR): the bookers in the emails did not agree to be on a shared site. Options: show only
  venues and organisations in public, keep names and numbers for approved members, or ask each contact for consent.
- This is also a subject for the exam: informal economies, gatekeeping, and who owns the scene's knowledge.

## 2026-12-17 — Look at the data first

**What:** We decided to look at the email data before we choose tools or write code.

**Why:** The structure of the data (one file or many, which fields) decides how the code must work.
Choosing tools first is guessing.

## 2026-12-17 — The repository

**What:** We made a git repository with four folders: `data/raw/` (the emails), `data/out/` (results),
`scripts/` (Python) and `site/` (the map).

**Why:** Git keeps the history of every change. Separate folders keep the input, the code and the results apart.

**Choices:** Git ignores all data (`data/`, `.json`, `.csv`). The emails are private personal data;
they must never be on GitHub.

## 2026-12-17 — Rules for the AI assistant (CLAUDE.md)

**What:** We wrote `CLAUDE.md`: rules that Claude (the AI coding assistant) reads at the start of each session.

**Why:** We must understand and explain every line. So the rules ask for: small scripts with one job each,
plain names, simple loops, no frameworks, a result file after each step, and an explanation after each step.

## 2026-12-17 — Learning from another project

**What:** We looked at how a larger project (Manque) organises its work with Claude: rules, a decision log,
skills, hooks and a test command.

**Why:** To copy what works and leave what is too complex.

**Choices:** We kept the decision log (this file). We left out skills, hooks, roadmaps and parallel agents:
they add parts we would have to explain, and they do not help a small project.

## 2026-12-17 — Research question, glossary, Python setup

**What:** We wrote a draft research question in `README.md`, started `GLOSSARY.md`, and fixed how scripts run
(`uv run --no-project python scripts/<name>.py`).

**Why:** The exam is in anthropology, so the code is a method that serves a question, not the goal.
The glossary gives plain meanings for the technical words we must use in the exam.
One fixed way to run scripts means they work the same every time.

**Open:**
- The research question is a draft. The student must rewrite it in their own words.
- Ask the supervisor if the project needs ethics approval or a data plan (personal data).
- Ask the other band members for permission to use the shared inbox.

## 2026-12-17 — First look at the data

**What:** We looked at the export without changing it. It is a Proton Mail export, not one big JSON file:
1,696 emails, each as two files: an `.eml` (the full email) and a `.metadata.json` (sender, recipients,
subject, time). 924 MB unpacked (not 7 GB). Dates: Nov 2021 to Sep 2025, most in 2023–2024.
612 emails were sent by the band. There are 545 other email addresses at 192 domains (organisations).

**Why it matters:** The names and addresses are already structured in the JSON. We do not need an AI to find them.
An AI is only useful for what is in the email text: role (booker, venue, label), city, phone.
545 addresses is a small number: we can classify per contact, not per email. This is cheaper and simpler.

**Open:**
- The download is named `...-1-001.zip`. Google Drive splits big downloads into parts, so there may be more parts (7 GB?).
- Proton stores folder names separately; the export only has label numbers.

## 2026-12-17 — The download is incomplete

**What:** We checked if each email has both of its files. Only 714 emails have both the `.eml` and the
`.metadata.json`. 990 have only the `.eml`, and 982 have only the metadata. So there are about 2,686 different
emails, but most are half there. The loose file from Drive was already in the folder (a copy).
We also found `labels.json`, which gives the band's own folder names: tour names, a record release and
a print job.

**Why it matters:** The broken pairs show that the download is one part of a bigger set. Google Drive splits
large folders into several zip files. The 7 GB is probably real.
The folder names are useful for the research: they show how the band organised its work (tours, releases).

**Choices:** We can work with what we have: the contacts are in the metadata *or* in the `.eml` headers
(Python can read both). But the full download gives a more complete picture, so we try to get it first.

**Open:** Download the other zip parts from Drive.

## 2026-12-17 — Correction: the download is complete

**What:** We connected to Google Drive (read-only, with the tool `rclone`) and measured the shared folder.
It holds 3,406 files and 924 MB: the same as our local copy. So our download is complete.
The earlier guess (more zip parts, 7 GB) was wrong.

**Why it matters:** The broken pairs (`.eml` without metadata, and the opposite) are in the source itself,
probably from the Proton export. We work with what exists: about 2,686 emails, read from the metadata
when it exists and from the `.eml` headers when not.

**Open:** Is there a larger export elsewhere (the 7 GB)? Only the sibling can answer this.

## 2026-12-17 — Step 1: extract.py (all contacts in one table)

**What:** `scripts/extract.py` reads all 2,686 emails in about 2 seconds and writes `data/out/contacts_raw.csv`:
one row per email address, with name, domain, emails from them, emails to them, first and last date.
Result: 383 contacts. 182 wrote in both directions, 147 only wrote to the band, 54 only received from the band.

**Why:** This uses only the Python standard library (`json`, `email`, `csv`). No AI, no cost.
The two-direction count is a first signal: a real working contact writes back; a newsletter does not.

**Choices:**
- If an email has a metadata file, we read it. If not, we read the `.eml` headers. So the broken pairs lose nothing.
- From emails the band received, we count only the sender. People in CC of those emails are not counted.
  This is why we find 383 contacts, not the 545 addresses we counted earlier.
- The table still has noise (PayPal, Bandcamp). Removing it is the next step (`filter.py`).

## 2026-12-17 — Study sheets for the exam

**What:** A printable sheet for each script: code on the left, a plain-English note on the same row on the right.
`study/make_sheet.py` builds it from the script and a notes file (`study/extract.notes.txt`).

**Why:** We want to study the code on paper, line by line.

**Choices:** We first thought of see-through overlay paper. We chose one landscape page with code and notes
side by side: a printer often scales a page a little, so an overlay would not line up with the code.

## 2026-12-17 — Study sheet on one A3 page

**What:** The study sheet is now A3 portrait, so all 100 lines of `extract.py` fit on one page (font 7.5 pt).

**Why:** One page shows the whole script at once, so we can see how the parts connect.

## 2026-12-17 — Colors on the study sheet

**What:** The code on the study sheet now has the same colors as in a code editor (the light theme of
VS Code), with a legend at the top: blue = Python words, red = text, green = comments, black = our names.

**Why:** The colors help the eye find the structure: where a comment is, where text is, where Python's own words are.

**Choices:** We used the library Pygments, which code editors and websites use for this. Writing our own
coloring code would be longer and harder to explain. It is only used for the study sheet, not for the project.

## 2026-12-17 — extract.py keeps the people in CC

**What:** When someone writes to the band, the other people on that email are now kept too, marked as "cc".
Two new columns: `found_as` (direct or cc) and `in_group_email` (yes if the email went to 5 or more people).
Result: 610 contacts. 383 direct (62 of them also on group emails), 227 cc (196 of them on group emails).

**Why:** We checked who the CC people are. Only 7 are clear colleagues of the sender (same organisation domain).
Most are on group emails from festivals and labels (four festivals and labels): probably other bands
on the same bill or label. They are not bookers, but they show the band's network of peers.

**Choices:** We keep them but mark them. The booking map can use only `direct`; a network view can use `cc`.
The limit of 5 people for a group email is our choice (`GROUP_SIZE`), not a fact.

## 2026-12-17 — Step 2: filter.py removes the noise

**What:** `filter.py` reads `contacts_raw.csv` and applies four rules, in order:
1. only in cc, 2. automatic sender (noreply etc.), 3. service company (PayPal, Ryanair, Bandcamp…),
4. the band never wrote to them. Result: 610 in, **228 kept**, 382 dropped
(227 cc, 92 never written to, 33 automatic, 30 services). Dropped rows go to `contacts_dropped.csv` with the reason.

**Why:** The map must show people who book and host shows, not shops and newsletters. Rules are cheap,
clear and free; no AI is needed for this part.

**Choices:** Rule 4 is a strong choice. It removes promotion mail, but also some real organisations
the band only received mail from (e.g. a Portuguese festival, 13 emails). We save the dropped rows so we can check by hand.
The word lists come from reading the domain list once; they fit this inbox, not every inbox.

**Open:** Check `contacts_dropped.csv` by hand. Maybe keep rule-4 contacts with 3 or more emails.

## 2026-12-17 — filter.py: rule 4 removed, Proton bug fixed

**What:** We checked `contacts_dropped.csv` by hand. Two problems:
1. The word "proton" removed real people with a private `protonmail.com` address. Now we match `proton.me` only.
2. Rule 4 ("the band never wrote to them") removed real bookers. Example: the booker of a Portuguese festival
   (Oct 2023) wrote 13 emails. The band answered the partner organisation and the agent
   (luff.ch) in the same thread, never her address. We removed rule 4.
Result: 610 in, **326 kept**, 284 dropped (227 cc, 33 automatic, 24 services).

**Why:** A booking has several people: festival, partner, agent. The band replies to one of them.
"No reply from the band" does not mean "not a contact". This is a finding for the research question:
booking knowledge moves through chains of people, not one-to-one.

**Choices:** About 25 spam/scam senders are now kept. The AI step will mark them. We prefer to keep
a spammer by mistake over losing a booker.

## 2026-12-17 — extract.py: sends_newsletter column from standard headers

**What:** New column `sends_newsletter`. It is "yes" if the person sent an email with a standard
newsletter header line (RFC 2369: List-Unsubscribe, List-Id, Precedence: bulk/list).
All 1,696 metadata files have the full headers in the field "Headers". 34 kept contacts send newsletters.

**Why:** We wanted a rule from a standard, not from our own word list.

**Finding:** The header marks the TYPE OF MESSAGE, not the TYPE OF PERSON. Real venues (five clubs
and festivals in four countries) send their programme as a newsletter.
So we do NOT filter on it. It is a hint: "has a public programme, probably a venue".
Also: 52 band emails carry "Auto-Submitted: auto-replied" (an automatic holiday answer).

**Tested and rejected:** Proton's IsReplied flag (did the band reply?). The band replied to 126 of 266
senders, but 0 of 8 emails from the Portuguese festival: the same problem as old rule 4.

**Open:** extract.py is now 124 lines, over the ~100 rule. Maybe move reading into its own script later.

## 2026-12-17 — Local AI model, and a hand-labelled test set (sample.py)

**What:** We will classify contacts with an open model that runs on this Mac: Qwen3.8-27B (4-bit, MLX),
with "thinking" turned off. New script `sample.py` picks 30 random contacts (seed 2026) into
`data/out/labels_by_hand.csv`. A person fills in role, city and is_person. Then classify.py runs and we
compare its answers with the person's answers.

**Why:** A local model means no email text leaves the machine (GDPR, consent of band members). It costs
nothing. Claude Sonnet 5.5 would cost about $0.55–$1.10 and send private text to a company.
A first test with one made-up contact: 1–2 seconds per contact, 16 GB of memory, correct answer.
With "thinking" on, the model reasoned for a long time and then invented facts (a city). With it off,
it wrote "null" when it did not know.

**Choices:** We send email text plus metadata (safe now that the model is local). Most emails are HTML
only (about 1,411 of 1,704), so we first need a step that turns HTML into plain text.
Rejected: Qwen3-Coder-Next (a coding model, 42 GB, removed to free disk space).

**Open:** Is the local model good enough? The 30 hand labels answer this. If not, we test Sonnet.

## 2026-12-17 — Architecture: a contact keeper on Soulseek

**What:** New file `ARCHITECTURE.md`. Each band makes its own `contacts.csv` (work contacts only) with
our scripts. Bands that share their list, or people who apply by email, become members. A "keeper"
(Nicotine+ running headless with a small Python plugin) holds the combined book and answers members'
chat questions like `!find festival Lyon` with at most 5 contacts.

**Why:** Sharing contacts between bands is the core idea. Underground musicians already use Soulseek.
Nicotine+ is open source, Python, has plugins and runs without windows; the official Soulseek app does not.
Access rule chosen by us: "only bands that share their own or apply by email" (reciprocity).

**Choices:** Rejected: a public map of contacts (GDPR, spam), IPFS (data cannot be deleted), WhatsApp
(no third-party mini apps), AT Protocol Spaces and Keyhive (alpha), maps inside the chat (text answers
are more useful). Delta Chat with webxdc mini apps is the second option.

**Open:** Soulseek depends on one central server. The plugin interface is not formally documented.

## 2026-12-17 — Admins approve every shared list

**What:** A band's shared `contacts.csv` waits in `pending/` until an admin approves it with `!approve`.
Only approved lists go into the searchable book. Admins also decide on email applications.

**Why:** The band's own check can miss private people or errors. One bad list harms everyone.

**Open:** Who chooses the admins and how they are replaced. The members must decide this.

## 2026-12-17 — Email text (bodies.py), Outlines, band members, and the model comparison

**What:**
- `bodies.py` (new): the text of each contact's emails, without quoted older replies, own emails first.
- `filter.py`: drops the three band members' own addresses (to be confirmed by the band).
- `classify.py`: uses the library Outlines, so the answer must fit a fixed form (role from a list of
  ten, with "unknown"). Rules in the "system" turn, emails in the "user" turn. New test mode.
- Libraries are allowed now (decision by us: they are not hard to explain).

**Results (judged by Claude reading the emails; one person's judgement, the band must check):**
- Full run, 323 contacts, Qwen3.8-27B. On the 30 random test contacts: 28 roles right, 2 arguable,
  0 wrong; 1 wrong city (a Paris venue → "Marseille", taken from a train ticket).
- The rule "do not use cities from travel details" did not fix this. We stop tuning here.
- Small models, same 30 contacts: Qwen3.5-4B 8 role errors (rejected); Gemma 4 E4B 2 errors, no wrong city.
- 14 hard contacts (picked from earlier errors, so not a fair score): 27B 0 role errors; Gemma 12B 3;
  Gemma E4B 2 and no wrong city; Gemma E2B 9 and 3 invented cities (rejected).
- Decision: 16 GB of memory → Qwen3.8-27B. Less → Gemma 4 E4B (about 4 GB).

**Ethics:** To check the answers, Claude (Anthropic, a remote AI) read the email text of these 30 and
14 contacts. We agreed to this ("you go and check"). The local model itself sends nothing.

**Open:** The test set overlaps the first contacts used to tune the question. Is one contact (a person's name)
(luff.ch) a band member? Next: `review.py` sends "unknown" answers to a person.

## 2026-12-17 — review.py: a person checks only the "unknown" contacts

**What:** `review.py` writes every contact with role "unknown" to `data/out/to_review.csv`, with up to
5 subject lines and two empty columns (person_role, person_city). Result: 64 of 323 contacts.

**Why:** The machine does the easy contacts; a person does the hard ones. The model says "unknown"
instead of guessing, so these rows are where it was not sure.

**Choices:** Only "unknown" for now. Rejected for now: confidence scores (the model's probability for
each answer), because it is more code and harder to explain.

**Open:** Confidence scores could also catch wrong answers (e.g. a promoter labelled "press").
export.py must use the person's answer first.

## 2026-12-17 — IBM Granite 4.1 3B tested and rejected

**What:** A Reddit thread suggested IBM Granite for small extraction tasks. We tested Granite 4.1 3B
(about 3.5 GB) with the same question, on the 14 hard contacts and the 30 test contacts.

**Result (compared with the 27B answers, checked by hand):** on the 30 contacts, about 8 clear role
errors (e.g. the press contact at a music magazine became "friend"). It often says "friend" when the 27B model
says "unknown", so it guesses instead of saying "I don't know". Two invented cities
(a festival → "Paris", a person → a city in Portugal).

**Decision:** rejected. Gemma 4 E4B stays the choice for small laptops.

**Why it matters:** a model that guesses "friend" hides contacts from review.py, because
review.py only sends "unknown" rows to a person.

## 2026-12-17 — lift (Datalab) tested; not chosen

**What:** lift is Qwen3.5-9B trained by Datalab to fill a JSON form from PDFs and images. We used the
4-bit MLX version (5.6 GB) with our text, the same question and Outlines. Licence: modified OpenRAIL-M,
free for research (our use), a paid licence for commercial self-hosting.

**Result (30 test contacts, against the 27B answers, checked by hand):** about 3 role errors
(a venue → "service", a spam → "service", an "unknown" contact guessed as "venue").
City errors: a venue name given as a city, and a festival → "Paris".
It found one city the 27B model missed (a label in Marseille; the emails name it).

**Decision:** not chosen. It is bigger than Gemma 4 E4B (5.6 GB against about 4 GB) and not better.
It is made to read documents (pages, layout); our emails are plain text, so this strength does not help.

**Also:** we deleted the rejected models from the computer (Qwen3.5-4B, Gemma E2B, Gemma 12B,
Granite): about 20 GB.

## 2026-12-17 — LFM2-350M-Extract (Liquid AI) tested and rejected

**What:** a very small model (350 million parameters, about 0.7 GB), trained to extract data into JSON.
Same question, same Outlines form.

**Result:** on the 14 hard contacts, all 14 roles differ from the 27B answers, and almost all are
clearly wrong (a music magazine → "musician", a Japanese spam → "agent"). The city field got phone numbers,
email addresses and names. On the 30 test contacts it stopped with an error: a city answer was so
long that it passed the 100-token limit, so the JSON was not complete.

**Decision:** rejected. It is made to copy fields that a text states (dates, sums, names); our task
needs it to judge who a contact is, and this needs a bigger model. Deleted from the computer.

## 2026-12-17 — Gemma 4 E4B becomes the default; "sure" field tried and removed; public kit folder

**What:** `classify.py` now uses Gemma 4 E4B by default (about 4 GB). The 27B model stays as a test option.
**Why:** small enough for most band laptops and to share over Soulseek; almost as good on our tests.

**Dead end — "sure: yes/no":** we asked the model to also say if it was sure, so review.py could send
doubtful answers to a person. Result on all 323 contacts: Gemma's role differed from the 27B model's for
120 contacts, but only 13 of these were marked "not sure" or "unknown". The model was "sure" when wrong,
and the extra field made its answers worse (about 8 errors on the 30 test contacts instead of 2).
Removed. Lesson: a small model cannot judge its own answers.

**Now:** review.py sends 55 "unknown" contacts of 323 to a person. Many wrong answers are not caught.
**Open:** a better doubt signal — ask twice with the roles in another order, or read the model's
probability for the role word.

**Public kit folder (ARCHITECTURE.md, Part 3b):** the keeper shares the scripts, instructions and the
model in a public Soulseek folder, with a hash list. Never any contact data in it.

## 2026-12-17 — "Ask twice" tested

**What:** we ran Gemma 4 E4B a second time on all 323 contacts, with the list of roles in reverse order.
A contact goes to a person if the two answers differ or one is "unknown". (Test script only, not yet
in classify.py.) We compare with the 27B answers; the 27B model is not always right, so this is a rough measure.

**Result:**
| Rule | Sent to a person | Gemma ≠ 27B caught (of 125) | Sent though Gemma = 27B |
|---|---|---|---|
| Only "unknown" | 55 | 17 (14%) | 38 |
| Ask twice | 145 (45%) | 73 (58%) | 72 |

The two runs gave different roles for 91 contacts: the order of the list changes Gemma's answer often.
On the 30 test contacts it caught 9 of 12 differences; it missed 3 where both runs gave the same answer
(one contact → "agent" twice, which may even be right).

**Trade-off:** it catches many more errors, but a person must check almost half the list, and half of
those were already right. **Open:** we decide whether this is worth the work for a band.

## 2026-12-17 — Clues per role, bigger models, and a Sonnet baseline

**What:** we added "Clues:" to each role in the question (`classify.py`), for example "venue: … talks
about the stage, sound check, fee, rider". We ran Gemma 4 E4B and Gemma 4 12B with the clues. To have a
better reference than our own model, we asked Claude Sonnet 5.5 (Anthropic, remote) the same question with
the same email text (`baseline.py`). We also tried 2 "MoE" models (see GLOSSARY).

**Ethics:** for the baseline, the email text of all 323 contacts went to Anthropic. We agreed to this
first ("go ahead"). Cost: about $2. Sonnet's answers are a measuring tool only; they never go into the
shared book. The bands' own runs stay local.

**Result, all 323 contacts, same answer as Sonnet:**
| Model | Size | Role | City |
|---|---|---|---|
| Gemma 4 E4B, clues | 4 GB | 226 (70%) | 261 (81%) |
| Gemma 4 12B, clues | 7 GB | 231 (72%) | 286 (89%) |
| Qwen3.8-27B, no clues | 16 GB | 238 (74%) | 272 (84%) |
| Qwen3.6-35B-A3B (MoE), clues | 20 GB | 238 (74%) | 273 (85%) |

**Result, the 30 test contacts** (reference: the 27B answers that Claude checked; a venue name = Paris):
Sonnet 3 role differences and 1 invented city (isola records → "Marseille"); Gemma E4B 5, mostly
"unknown"; Gemma 12B 5, 3 of them wrong roles; Qwen3.6 MoE 4, no wrong city. For one contact all models
say "venue" and only the reference says "unknown", so the reference is probably wrong there.

**What it means:** a bigger model helps only a little. Sonnet is a bit better but not perfect. Many
differences come from contacts with unclear roles, not from bad models. With 30 contacts, a difference
of 2 is not a sure difference. The clues cut E4B's differences from the 27B answers from 125 to 99.

**Decision:** keep Gemma 4 E4B as the default for the kit. Sonnet stays a measuring tool.

**Dead end:** Qwen4-35B-A3B could not run: `mlx-lm` 0.32.2 does not know its model type yet (only an open
pull request). We do not use unreleased code. The disk was full during the tests; we deleted unused
models from other work (GLM-4.7-Flash, 47 GB).

**Open:** our 30 "hand labels" (`labels_by_hand.csv`) are still empty. A band member should fill them,
so that we measure against a person, not against a model.

## 2026-12-17 — The keeper becomes a folder tree on Soulseek

**What:** the keeper no longer answers `!find` in chat. Each member band uploads its `contacts.csv` to
the keeper. After an admin approves it, the plugin writes one small file per contact in a folder tree:
`D-GUME book/Europe/France/Lyon/venue/Club Example - booking club.example [bandA].txt`. Members browse the
folders or use the normal Soulseek search (`lyon venue`). The private room is the member list.

**Why:**
- It uses what Soulseek already has: private rooms (owner, operators, members), uploads only from trusted
  buddies, one received folder per sender, shares for buddies only, browse and search. Less of our own code.
- Musicians find contacts the same way they find music. This matters for the research question: the tool
  follows the scene's own habits of peer-to-peer sharing.
- Each band manages its own part: a new upload replaces its old list; `!remove` deletes it.

**Facts we checked** (Soulseek protocol notes and Nicotine+ 3.3.11 source): search reads only folder and
file names, not tags or file content, so "the path is the data". Received files go to
`received/<sender>/`. Upload permission can be "trusted buddies". A plugin can use only the Python
standard library on Mac and Windows.

**Choices:**
- Country and continent from a city list in the plugin, not from the model: exact and easy to explain.
- Admin check stays (`pending/`, `!approve`).
- One central copy (the keeper), not only each band's own share: Soulseek stores no files, so a list
  shared only by its band is gone when that band is offline.

**Lost:** the "5 answers per question" limit. A member can browse and copy all of the book. Trust
between members replaces this rule.

**Open:** who are the admins (operators), and how are they chosen? Does the small model check new uploads
for private people? A welcome message, room tickers, Soulseek interests as genre tags.

## 2026-12-17 — Who builds the folder tree

**What:** the band uploads one `contacts.csv`; only the keeper builds the folder tree (`tree.py` in the plugin).
**Why:** one transfer instead of hundreds (Soulseek sends each file separately); the admin checks one
table, not many file names; one city list in one place, so all bands' contacts land in the same folders;
a new upload simply replaces the old list.
**Choices:** the band builds the tree itself (rejected for the reasons above); a preview copy of
`tree.py` in the kit (not needed now).

## 2026-12-17 — export.py: what the band shares

**What:** `export.py` makes `contacts.csv` (name, email, role, city, added_by, date_added). A person's
answer in `to_review.csv` wins over the model. Roles friend, spam and unknown are kept back, in
`contacts_not_shared.csv`, so a person can see what stays private and why.
**Result (our band, review not filled in yet):** 246 shared, 77 kept back (55 unknown, 16 friend, 6 spam).
**Choices:** we dropped the planned `organisation` column, because no step finds it; the email domain
shows it in most cases. "service" (55, e.g. printers, mastering) is shared for now.
**Open:** should "service" contacts be shared? Should is_person=false addresses (shared systems) be kept back?

## 2026-12-17 — tree.py and cities.csv: the keeper builds the book

**What:** `plugin/tree.py` reads every approved list in `data/keeper/approved/` and writes one small
file per contact: `D-GUME book/Europe/France/Lyon/venue/<name> - <email> [<band>].txt`. The file holds
the full row. `plugin/cities.csv` gives each city name as written its city, country and continent.
**Test:** Our band's 246 shared contacts → 246 files, 49 cities in 14 countries, longest path 119
characters. 126 contacts have no city and go to `_no city/<role>/`.
**Choices:**
- The city list also joins spellings and names: Bruxelles = Brussels, Antwerpen = Antwerp,
  Milano = Milan, DC = Washington. Venue names the model gave as a city are put right: a Swiss club → its village,
  a Paris club → Paris. "Poland" (a country) goes to `Europe/Poland/_no city`.
- A city not in the list goes to `_unknown country/<city>/`, so nothing is lost; an admin adds it.
- `data/keeper/` is private data on the keeper's computer: not committed.
- `make_sheet.py` can now make study sheets for scripts in `plugin/` too.
**Open:** "Freiburg" is in the list as Germany, but it can be the German name of Fribourg (Switzerland).
A band member should check this contact. Half of the shared contacts have no city: filling in
`to_review.csv` will help.

## 2026-12-17 — Email only, no phone numbers

**Decision:** the book shares the email address as the only way to reach a contact. No phone numbers,
websites, socials or postal addresses from email signatures.
**Why:** email is how the scene already contacts venues and bookers; a signature phone number can be a
private mobile (GDPR: share only what is needed); and no new extraction step that can be wrong.
**Rejected:** a `signatures.py` step (regular expressions or the model) with a full card inside each file.

## 2026-12-17 — Notes in the contact file, and room tickers

**What:** members can add notes to a contact: they download its `.txt` file, add lines, and upload it
back; the plugin keeps the new lines with the band's name and date, after the admin check. Room tickers
(a Soulseek feature) carry requests like "on tour in March, need Lyon". See ARCHITECTURE.md, Part 3.
**Why:** Soulseek has no comments on files. The upload path already exists, so no new tool for members.
For the research question, notes record the scene's shared knowledge: tips, warnings, trust.
**Open:** notes about named persons (GDPR); how to handle an unfair note.

## 2026-12-17 — check.py: the upload check

**What:** `plugin/check.py` checks an uploaded list: exactly the 6 columns from export.py, only work roles
(no friend, spam or unknown), a valid-looking email in each row, no address twice, UTF-8 text, at most
1 MB and 5000 rows. A good list is copied to `data/keeper/pending/<band>.csv` for an admin; otherwise
the band gets at most 10 problems back.
**Test:** Our band's list → accepted. A list with a bad address, a "friend" row and a double address
→ 3 problems. A list with wrong columns → refused.
**Why:** the machine checks the form, a person checks the content. The band's Soulseek name is the file
name, so a new upload replaces the old one and a band cannot write over another band's list.

## 2026-12-17 — The keeper plugin (first version)

**What:** `plugin/__init__.py` (the Nicotine+ class), `members.py` (trusted buddies = room members,
admins = owner and operators), `commands.py` (`!remove`, and for admins `!pending`, `!approve`,
`!reject`, `!remove <band>`). `check.py` got an `accept()` function so the plugin can call it.
Setup steps in `plugin/README.md`.
**Facts checked in the Nicotine+ 3.3.11 source:** the plugin hooks have no private-room events, but
Nicotine+'s internal event board has them (`private-room-add-user` etc., chatrooms.py); the plugin
listens there. This is not the official plugin interface, so a new Nicotine+ version may change it.
Uploads to us arrive as `download_finished_notification`. The plugin folder is on the import path.
**Test:** without Soulseek, with a fake Nicotine+: sync, admin check, upload check, approve (246 files),
`../` in a band name refused, remove (0 files). Not yet tested in real Soulseek.
**Choice:** a band that leaves the room loses trust, but its list stays until an admin removes it.
A short server problem must not delete a band's list by itself.

## 2026-12-17 — First real test in Soulseek, and !submit

**What:** keeper = Fattie2020 in Nicotine+, test band = D-GUME in SoulseekQt, on the same Mac.
Works: room member → trusted buddy; private commands; help for normal members; admin commands for operators.
**Dead end:** SoulseekQt cannot send a file to a user. **Change:** new command `!submit`. The band shares
`contacts.csv` (for a group that has the keeper in it), sends `!submit`, and the keeper downloads it
(Nicotine+ 3.3.11 source: `request_user_shares`, event `shared-file-list-response`, `enqueue_download`).
**Not yet tested:** the file list never arrived. Browsing D-GUME by hand also failed ("listening ports are
closed"): two apps on one computer and one router cannot connect directly. Test again from another network.
**Learned for the band guide:** a band must allow private room invitations; the keeper account must not be
an admin's own account (the plugin cannot read messages from itself).
**Open:** if the file list never arrives, the band gets no answer. Add a time limit later.

## 2026-12-17 — The full route works in real Soulseek

**What:** a test band (SoulseekQt, another computer and router) sent `!submit`; the keeper downloaded its
`contacts.csv`, `check.py` accepted it, an admin approved it, and the keeper shares the book (142 folders).
**Problems found on the way (none in the plugin):** the keeper's port was closed by the router
(home router: port mapping added) and by the macOS firewall (Nicotine+ allowed); earlier tests
ran on a VPN and a hotspot, which cannot open a port. A band's app showed 0 folders while the keeper
shared nothing. All written in `plugin/README.md`.
**Ethics:** the debug line that wrote file names (= names and emails) into the log was removed.

## 2026-12-17 — Organisation name, and a readable contact file

**What:** a new column `organisation` (the venue, festival, label, agency or magazine). `classify.py` asks
the local model for it ("unknown" if the emails do not name it). `review.py` now also lists contacts with an
unknown organisation and shows the model's guess; the band fills in `person_organisation`, which wins in
`export.py`. `tree.py` writes the file name as `Name · Organisation · email.txt` and the file as a small card
("Venue · Vienna, Austria", "Shared by <band> on <date>") instead of raw column names.
**Why:** the first real book showed "<a person's name> … venue" with no venue name: a member cannot use
that. The data had no organisation at all, and a Gmail address gives no domain to guess from.
**Choices:** (1) model only — cheap, often "unknown"; (2) band types every name — correct, much work;
(3) model suggests, band corrects the unknown ones — chosen. A wrong guess by the model is not reviewed
(only "unknown" rows are); the band can still edit contacts.csv by hand before `!submit`.
**Open:** classify.py must run again (local, free, slow). Old lists without the column are refused by
check.py, so the test band must submit again.

## 2026-12-17 — The barrier: a band cannot do this alone

**What:** we tried the steps as a band would. Every step needed the terminal, paths written inside the code,
and CSV files to fill in a spreadsheet. A band without a programmer stops here. Also, when the AI ran again,
it wrote over the answers the band had typed in: work was lost.
**Why it matters:** a tool that only its makers can use does not test the research question. The network
needs bands to give contacts, so the effort for a band is part of the finding.

## 2026-12-17 — Easier for a band: one double-click (A) and a review page (B)

**What (A):** `run.command` runs all steps with a double-click. `settings.py` asks five questions once
(band name, band address, the mail export, member names, member addresses) and writes `band.txt`.
The band drags the mail folder into the window: no path to type. No script has private data in its code now.
`messages.py` reads a Proton folder or an `.mbox` file, so bands with Gmail or Apple Mail can join.
**What (B):** `review_server.py` shows all contacts on a page in the browser, on the band's own computer.
**Choices:** (1) keep CSV files — nothing to build, but bands get stuck; (2) a web app on the internet — easy,
but email data leaves the computer; (3) a page served by Python on the band's computer — chosen. It uses only
the standard library, and the server refuses a save from any other web site.
**Ethics:** `band.txt` holds addresses and is in `.gitignore`. The page runs on 127.0.0.1: nothing is sent.
`filter.py` now drops a member by address or by full name, so a member's private address is not shared.
**Tested:** with the new email reader, `bodies.json` is the same as before. extract.py now reads the emails
in a fixed order, so names no longer change between runs.
**Open:** extract.py is 142 lines (our limit is about 100).

## 2026-12-17 — The review page is one table, like a spreadsheet

**What:** one table of all contacts. Every cell can change. A blank cell (the AI did not know) is yellow.
Tick boxes show only the rows where a column is blank. Sort by any column; search; tick many rows and fill
one value into all of them. The band's changes go to `corrections.csv` (only the changed rows).
`colleagues.py` fills a missing city or company from a colleague with the same work domain: 43 gaps.
`review.py` and `organisations.py` (separate files to fill in) are removed.
**Why:** a list of questions per contact was slow, and the band could not see the whole picture. Colleagues
next to each other make the gaps easy to fill. A separate corrections file means a new AI run never deletes
the band's work.
**Choices:** (1) one question per contact — simple but slow; (2) a page per company — few questions, but
free-mail contacts have no company; (3) one table — chosen. Result: 238 shared, 85 kept back.

## 2026-12-17 — Clear names: job title, company, category

**What:** the columns `job`, `organisation` and `role` are now `job_title`, `company` and `category`,
in all code, files and pages. On the page: "Job title", "Company", "Category". Category is a drop-down menu.
Two new categories: `promoter` and `studio` (mastering moved there from service).
In the book, a file name ends in " .txt" (with a space), so the email does not run into the file type.
**Why:** the band found the old titles confusing: all three sounded like "what the person does".
"Category" says "choose from a list"; "job title" and "company" are words everyone knows.
**Open:** a list shared with the old column names is refused by check.py, so test bands must submit again.

## 2026-12-17 — The AI instruction uses the band's own name

**What:** `classify.py` read "A band (<our band's name>) exchanged emails…": our test band's name was in the code.
It now takes the name from `band.txt`.
**Why:** with another band, the model would read a wrong name and could mix up who is the band and who is
the contact. For our band the instruction is the same text as before, so the earlier results still hold.

## 2026-12-17 — extract.py is short again (142 → 75 lines)

**What:** the code that reads the Proton folder (metadata and .eml headers) moved from `extract.py` to
`messages.py`, next to the code that reads `.mbox` files. `extract.py` now only counts people.
**Why:** our limit is about 100 lines per script, so a person can read it in one sitting. Reading mail formats
and counting contacts are two jobs; now each file has one job.
**Choices:** (1) make extract.py shorter with denser code — harder to explain; (2) move whole functions — chosen.
`messages.py` is now 100 lines.
**Tested:** `contacts_raw.csv` is the same, byte for byte, as with the old code.

## 2026-12-17 — The keeper guides the band at every step
**What:** All keeper texts are now in `plugin/guide.py`. After `!submit`, the band gets a message at each step:
asking, found, downloading, checked, accepted or not, approved, rejected, removed. Two timers (2 min for the
file list, 10 min for the download) tell the band what to check when nothing happens. Admins get a message
when a new list waits. `!help` gives the full steps.
**Why:** Soulseek has no buttons and no screen of our own. A band that hears nothing does not know what is wrong.
**Edge cases handled:** plain text from a person (one welcome only, so two bots cannot talk forever); the room
not yet known just after login; not a member; no `contacts.csv`, or two of them; closed ports (no download);
band names with spaces ("Big Band"); upper-case commands; a list saved by Excel (hidden BOM mark, or ";"
between columns).
**Bug found:** `tree.py` could not read a list with the Excel BOM mark. It now reads with "utf-8-sig".
**Open:** `plugin/__init__.py` is 132 lines and `commands.py` is 105, over our ~100 limit. Not tested in a
real Nicotine+ yet.

## 2026-12-17 — Clear errors in the band's scripts
**What:** Each known failure now stops with one plain sentence and advice, not a Python error:
`run.command` keeps its window open after an error, and stops early on a Mac without an Apple chip or with
less than 6 GB free disk. `settings.py` asks again on an empty answer, a wrong address or a wrong path, repairs
an old band.txt, and stops cleanly on Ctrl+C. `band.py` says when band.txt is missing or not complete.
`extract.py` stops when it finds no contacts, and warns when the band's own address sent no email.
`classify.py` explains a failed model download. `review_server.py` explains a busy port, and after
"make my list" it shows the next steps in Soulseek. The review page says when its server is closed.
`export.py` warns when no contact is shared.
**Why:** A band runs this alone, once, for one hour. An unclear error at the end costs the whole evening.
**Open:** `classify.py` (137) and `review_server.py` (145) are over ~100 lines.

## 2026-12-17 — A written guide for bands
**What:** `BAND_GUIDE.md`: what a band needs, how to make the list, how to set up Nicotine+, how to send the
list, and a table of every keeper message with what to do. README links to it.
**Why:** The keeper answers only in Soulseek, and only after the band is set up. The first steps need a page.
**Checked:** the Nicotine+ menu names (Rescan Shares, Accessible To, Accept private room invitations,
Check Port Status) were read from the installed Nicotine+ 3.3.11. The keeper texts and the review page now use
the same names. SoulseekQt is not described: we did not check its menus.
**Open:** a real band has not tried the guide yet.

## 2026-12-17 — Two groups of files: the method and the tools
**What:** The data scripts are the method; the exam defends them line by line. They stay simple (under ~100
lines, a study sheet each). The tools around them (`run.command`, the review server and page, the keeper
plugin) may be longer; `study/tools_overview.md` explains them in one page: what they do, where the data goes.
To keep `classify.py` simple (137 → 101 lines): the words for the model moved to `prompt.py`, and the test of
other models moved to `test_model.py`. The model gets exactly the same text as before (checked).
**Why:** The research question is about the method. The tools need a different skill (web server, Nicotine+).
Understanding what they do and where the data goes is enough to defend them.
**Choices:** split the tools too (more files, little gain for the exam), or accept them longer (chosen).

## 2026-12-17 — The project is now called Subnet
**What:** D-GUME is renamed **Subnet**: in the texts, the guides, the keeper's messages and folders
(`~/Subnet keeper/Subnet book`). The private Soulseek room is now **SUBNET**. The folder on disk and old
entries in this file keep the old name.
**Why:** A subnet is a small network inside a larger one: exactly what the project is inside Soulseek.
"Sub" also says subculture, quietly. The keeper plays the role of a router between bands.
**Choices:** Tape Trade (too nostalgic), Routing / Router, Subway (a sandwich brand), Subseek, Catacombs
(too literal, "a bad metal record"), Via, Backchannel. Subnet: plain, true, not theatrical.
**Weak point:** "subnet" is a common IT word, so it is hard to find in a web search.

## 2026-12-17 — The keeper is now the admin; the people are moderators
**What:** The program that receives the lists and keeps the book was "the keeper". It is now **the admin**.
The people who approve or reject lists were "admins". They are now **moderators**. Subnet stays the name
of the project and of the room. The data folder is now `data/admin/`. Old entries keep the old words.
**Why:** The owners want the program called "admin". One word may have one meaning only, so the people needed
a new word. "Moderator" is the usual word in chat rooms for a person who keeps order.

## 2026-12-17 — The logo, and the name in terminal letters
**What:** The logo is a hand drawing: a fish in a net, with SUBNET in rough block letters (`assets/subnet.png`).
It is at the top of the README and the band guide. `run.command` now starts with the same word in terminal
characters (`assets/banner.txt`). We made that file once from the drawing: cut out the letters, make them
small (64 columns), and print each pair of pixels as one of four characters: █ ▀ ▄ or a space.
**Why:** "Net" is the fishing net and the network. The terminal look fits the project: plain text, no hidden
platform, tools that you can see. The banner keeps the shape of the hand-drawn letters.
**Choices:** typed block letters (clean, but not ours) or letters made from the drawing (chosen).
**Open:** the review page and the admin's messages in the same style.

## 2026-12-17 — Not only bands: DIY labels and venues too
**What:** Subnet is for DIY bands, small labels and venues. The texts that people read now say so: the
banner line, the questions in settings.py, the admin's messages, the guides. Code names (`band.txt`,
`band.py`) stay: they mean "your own settings", and renaming them changes many files for no gain.
**Open:** the instruction for the AI still says "A band (name) exchanged emails". For a venue's inbox this
is wrong: most of its contacts are bands, and its own staff are not "a venue". Changing the instruction
changes the answers, so it needs a new test on a venue's or label's mailbox before we decide.

## 2026-12-17 — A lighter, animated banner
**What:** The block letters were heavy. The banner now shows only the outline of the drawn letters, in
braille dots (each character holds 2 × 4 small dots, so the lines are thin). `run.command` draws it from
left to right in about one second. It uses only bash: a loop that prints a longer piece of each line,
then moves the cursor back up (the code `\033[9A`) and prints again.
**Why:** The owners found the block letters "ugly and bulky". Thin dots are closer to the pen lines of
the logo. The animation is a small welcome; it does not slow the work.
**Dead end:** `mapfile` does not exist in the bash of macOS (version 3.2), so the banner is read with a
plain `while read` loop.

## 2026-12-18 — Sharing contacts is legal only with safeguards
**What:** The README and `ARCHITECTURE.md` now name the legal basis (GDPR "legitimate interest") and four
safeguards: tell every person in the book (Article 14), one way out with a block list, role addresses
first, and a written balance test.
**Why:** The question came up whether sharing contacts is a "grey area" that Soulseek protects. It is not:
GDPR applies to whoever collects and shares the data, whatever the network. The person who runs the admin
is the "controller". Without the safeguards, sharing named work addresses with a network is likely
illegal; with them, it is defensible.
**Choices:** Do not present Soulseek as a way around the law. Say the legal cost openly: it is part of the
research question (private knowledge that becomes shared infrastructure).
**Open:** Who is the controller, by name? Which email address sends the notices and receives STOP?
The notice email is not built yet. Check the plan with the university's data protection officer.

## 2026-12-18 — The political reason for Soulseek
**What:** The README now says why Subnet is not a website: a platform's owner keeps what members build;
on Soulseek nobody owns the book. `ARCHITECTURE.md` has a new part, "Why not a website", with two
readings (Marx: who owns the means of distribution; Mauss: sharing as a gift) and four weak points.
**Why:** The reasons for Soulseek were only practical. The choice is also political, and that is central
to the research question.
**Choices:** Both Marx and Mauss: Marx explains why not a platform, Mauss explains why people share.
The weak points are named openly (central server, moderators as gatekeepers, the people in the book,
free is not fair), because an argument that names its limits is stronger.
**Open:** Read the sources before the exam (Marx, *Capital* vol. 1, on primitive accumulation and
enclosure; Mauss, *The Gift*; Srnicek, *Platform Capitalism*). Check the quotes against them.

## 2026-12-18 — Not a commons yet
**What:** The README no longer says the knowledge "becomes a commons". It says: a shared pool, run by an
admin for now, where each member controls their own part (`!remove`). `ARCHITECTURE.md` adds this as a
weak point and lists future work: more commands that move power to the room (delete on leaving the room,
`!vote approve`, `!vote moderator`, `!rules`), more than one admin, and a data cooperative.
**Why:** A commons needs shared governance, not only shared use. Today the admin holds the book and the
moderators decide. Also, the right to leave (GDPR, `!remove`) needs one place to delete, which a full
commons does not have.
**Choices:** Name the gap openly; the aim stays a commons. The commands are ideas, not built.
**Open:** Which command first? Delete-on-leave is about two lines in `room_changed`, but a member who
leaves by mistake or is kicked loses their list.

## 2026-12-18 — The README points to the starter kit
**What:** "Get started" now begins with where to find the kit: search Soulseek for `Subnet kit`, or
browse the admin account's shared files. The kit leads the user to the admin and the room.
**Open:** The admin account's Soulseek name is not chosen. The README shows a placeholder.

## 2026-12-18 — The admin's Soulseek name is `SUBNET`
**What:** The admin account is the Soulseek user `SUBNET`, the same name as the room, so there is one name to remember. Users get the kit by browsing that user's
shared files, not by a file search.
**Why:** A file search also shows changed copies that other users share under the same name. A user
name is unique on Soulseek, so the source is clear.

## 2026-12-18 — A file for problems
**What:** `HAVING_ISSUES.md` lists problems and fixes: getting the kit, starting `run.command`, the mail
export, the AI model, the review page, connections (listening port, UPnP, CGNAT, VPN, hotspot,
firewall), sending the list, and browsing the book.
**Why:** Most failures are not in our code but in the user's setup, above all closed ports: Soulseek
needs one side of each transfer to accept incoming connections.
**Open:** Test the advice with a real new user. The Outlook and Thunderbird rows are not tested.

## 2026-12-18 — More languages
**What:** `bodies.py` now also cuts old quoted replies in Spanish, Italian, Portuguese and Polish
("El … escribió:", "Il … ha scritto:", "Em … escreveu:", "W dniu … napisał"). `plugin/cities.csv` grew
from 55 to 160 rows: big European music cities, each with its local, English and French names
(Köln/Cologne, Praha/Prague, Warszawa/Varsovie), so one city gets one folder.
**Why:** The network should work across languages. The model (Gemma 4) supports 35+ languages out of
the box (Google model card), so reading is not the problem; our own rules were.
**Open:** Test the model on mailboxes in other languages (`test_model.py`). The texts users read are
still English only; French is wanted.

## 2026-12-18 — Read big exports inside their zips
**What:** `messages.py` reads a folder of `.zip` or `.tgz` files (Google Takeout parts) without
unpacking them. It reads each `.mbox` inside line by line and gives out one email at a time.
**Why:** Some artists have 100,000+ emails, hundreds of GB. Unpacking needs the same space again and
an extra step that users get wrong.
**Choices:** Standard library only (`zipfile`, `tarfile`). We wrote a small mbox splitter, because
`mailbox.mbox` must jump back in the file and a stream inside an archive cannot.
**Open:** Test on a real multi-part Takeout. We believe one `.mbox` never crosses two zip parts; not checked.
Hidden Mac files (`._name`) are skipped.

## 2026-12-18 — README: big mailboxes and the local model
**What:** New README sections "Big mailboxes" (do not unpack, ~29 minutes on our mailbox, depends on GPU)
and "Why a local AI model" (no email goes to the cloud or to AI companies).
**Why:** Users must know the wait is normal, and why we accept a slower local model.

## 2026-12-18 — Faster runs: step times and saved AI answers
**What:** `run.command` measures each step and writes `data/out/times.txt`. `classify.py` saves each AI
answer at once in `data/out/answers_saved.jsonl`, under a fingerprint (sha256) of model + full question.
**Why:** A full run took about 29 minutes. First we must see which step is slow. Saved answers mean a
stopped run continues, and a second run asks the model only about new or changed contacts.
**Choices:** The fingerprint covers the model, the instructions and the emails, so a changed question is
always asked again: a saved answer is never out of date. Tested with a fake model: run 1 = 2 calls,
run 2 = 0 calls, run 3 with one changed email = 1 call.
**Open:** Read `times.txt` after a real run, then decide on shorter texts, fewer AI calls, or one mail pass.

## 2026-12-18 — Measured: AI one by one vs in groups
**What:** On 48 of our contacts: one by one 2.2 s per contact; groups of 8 or 16 at once 1.1 s (2x faster).
Groups cannot use Outlines (mlx-lm has no forced answer form with groups), so the model is asked for JSON
in words. All 48 answers were valid JSON. The category matched the one-by-one answer for 41 of 48, the city 42 of 48.
**Why:** For 100,000 emails the AI step can take hours.
**Open:** Not built into classify.py yet. Which of the 7 differing answers is right needs hand labels.
Note: 2.2 s x 323 contacts = 12 minutes, so the AI was not all of the 29 minutes; times.txt will show the rest.

## 2026-12-18 — Bands shown as member numbers in the book
**What:** The book says "Shared by member 7", not the band name. `tree.py` gives each band a number
(kept in the admin's private `data/admin/member_ids.csv`) and ignores what the file says. `export.py` no
longer writes the band name into contacts.csv.
**Why:** A booker could be angry that a band shared their address. Privacy for the bands, and less conflict.
**Choices:** Numbers by order of arrival, not a code made from the name (a code from a name can be guessed
by trying names). A band keeps its number after a removal. The admin keeps the names, so moderators can
still remove a list or answer a removal request (GDPR).
**Open:** A booker in the network still sees which contacts appear; a small network can make a band guessable.

## 2026-12-18 — ID codes in place of member numbers; online map idea
**What:** The book shows a random ID code ("Shared by SN-4F7K") in place of "member 7". `tree.py` makes it
with `secrets` (standard library), checks it is not taken, and keeps it in `data/admin/member_ids.csv`.
**Why:** "Member 7" sounded wrong, and a number also shows the order in which bands joined.
**Later (idea, not built):** at onboarding the plugin sends each new member a user name and password,
which the member can change with a command; with these they log on to a website that shows the book on a map.
Open: where the site runs, how passwords are stored (hashed, never plain), and who controls it (GDPR).

## 2026-12-18 — The map, from the same book
**What:** `plugin/book_map.py` writes `Subnet book/map.html` each time `tree.py` builds the book: one file
with the contacts inside, a dot per city (Leaflet + OpenStreetMap), click for contacts, category filter.
`plugin/cities.csv` got `lat` and `lon` columns, filled from GeoNames (cities15000, CC-BY); five small
places by hand (four small towns in Switzerland and France).
**Why:** A map shows where the network reaches. Made from the same lists, it needs no second backend and
no login: Soulseek access is the access control. This replaces the online-map-with-passwords idea.
**Choices:** Leaflet (one JavaScript library, loaded by the browser, checked with an integrity hash) over a
self-drawn map: a real zoomable map for little code. Names are shown with textContent, so a name in a
list can never run as code. Module named `book_map`, not `map`, because `map` is a Python built-in.
**Open:** The browser loads map pictures from OpenStreetMap, so OSM sees the reader's internet address
(not the contacts). Cities outside cities.csv are not on the map (counted on the page).

## 2026-12-18 — Map: open data file and the library in the book
**What:** `book_map.py` also writes `book.geojson` (one point per contact) and copies Leaflet 1.9.4
(`plugin/leaflet/`, BSD licence, same files as the official release: checked by sha256) into the book.
**Why:** GeoJSON makes the data usable by any map tool or a later website, not only our page. With the
library in the book, the map works when the library's website (unpkg) is gone. Only map pictures still come from OSM.
**Open:** Group nearby dots (marker cluster) when the book has thousands of contacts.

## 2026-12-18 — Map opens on all dots
**What:** map.html zooms to fit every dot at the start (fitBounds), not a fixed view of Europe.
**Why:** Contacts in New York and Dubai were outside the first view.

## 2026-12-18 — Pictures in the README
**What:** docs/images/map_example.png (map of Europe) and book_in_nicotine.png (the book as members browse it).
**Why:** Readers see the result before they read the steps.
**Choices:** Both pictures use made-up contacts (example.org), never our data. The Nicotine+ picture is a drawn placeholder, not a real screenshot, so we do not change the Nicotine+ shares on this computer.

## 2026-12-18 — End-to-end test with a made-up mailbox
**What:** We ran every step (extract → filter → bodies → classify → colleagues → review page → export →
check → tree → chat commands) on a made-up mailbox of 18 emails with hard cases: a bad Date line, no sender,
"bob" as an address, an unknown charset, HTML only, an attachment only, a 150-letter Cyrillic name,
a name "../../etc", emoji names, a company "..", short CSV rows, a half-written saved AI answer.
We fixed what broke:
- messages.py: a Date line that is not a date stopped extract.py. Now the email counts without a date.
- filter.py: "bob" (no @) was kept as a contact. New reason "not an email address". An empty table no longer stops it.
- bodies.py: an unknown charset gave no text; now we read it as UTF-8. Only MAX_TEXTS texts are kept in memory.
- classify.py: a half-written line in answers_saved.jsonl stopped every later run; now it is skipped.
  A cut-off model answer becomes "unknown" for a person to fix. No contacts: clear message.
- colleagues.py: clear message when there are no contacts.
- review_server.py: a bad request now gets an answer with the error, so the page never waits for ever.
- check.py: a row with too few columns crashed it; now it is a problem sent back to the band.
- tree.py: a company ".." put files one folder too high; leading dots are now removed. A long name cut the
  email off the file name; now only the name and job title are cut (40 characters each).
- plugin: member_ids.csv and the map library are now found from the admin and plugin folders.
- commands.py: "!reject" without a name now shows the right form.
**Why:** A real mailbox of ten years has every strange case. One crash stops the band at the first step.
**Choices:** We test on made-up emails, never on real ones. The real data gives the same bodies.json as before.
The newsletter sender stays a contact (decided earlier: venues send their programme as a newsletter).
**Open:** The test mailbox is not in the repository; it is easy to make again.

## 2026-12-18 — Public repository, without real names

**What:** We replaced real names (our band, venues, festivals, people, a magazine) in EVOLUTION.md,
ARCHITECTURE.md and two notes files with general words ("a Portuguese festival", "Club Example").
We removed the AI hand-off notes from the repository. Then we published a new public repository from the
clean files, with one fresh commit.
**Why:** Open code fits the commons idea, and others can check and reuse it. The contacts did not agree to be
named in a public log of our inbox (GDPR, ethics). The old private repository keeps the history with the names,
so the public copy starts with a new history.
**Choices:** keep all private; publish the old history (no: the names stay in old commits); new clean copy (chosen).
**Open:** Check with the school that publishing before the exam is allowed. Keep both repositories in step.

## 2026-12-18 — Fixes from an outside review

**What:** Someone read the code and found gaps. We fixed the first three:
1. **Do-not-list.** `!remove <email>` (moderators) puts one person on `do_not_list.txt`. `tree.py` leaves
   them out every time it builds the book, so a band that shares them later cannot bring them back.
2. **One person, one file.** Before, two bands that shared the same person made two map dots, and the last
   band overwrote the file. Now `tree.py` keeps the first band's row and adds every band's code to the card.
3. **Small fixes.** The review page now checks the Host line (protects against DNS rebinding). The free-mail
   list has the scene's providers (riseup, posteo, disroot, autistici, tutanota and more). ARCHITECTURE.md
   no longer recommends the 27B model and no longer shows band names in file names.
**Why:** The README promised that "a moderator can remove any contact". Without the do-not-list, this promise
was false. For GDPR, a person must be able to leave the book and stay out.
**Choices:** When two bands give the same person in different categories, the first band (by name order) wins.
Simple and predictable; a moderator can still fix it.
**Open (from the review, not done yet):** plugin refuses to start if its share is not buddies-only; checksums
for the kit; telling people that they are in the book; stale contacts (last email date); contacts only in cc
are dropped; tested on one mailbox only; contacts may get too many emails (needs community rules, a theme
for the ethics chapter).

## 2026-12-18 — Simplify pass on the review fixes

**What:** Four review agents read the new code (reuse, simplification, efficiency, altitude). We changed:
`read_contacts` in tree.py is less deep (if/elif instead of two `continue`); `read_do_not_list` cleans each line
once; `!remove` first checks for a band list with that name, because a Soulseek name may contain "@".
**Why:** Shorter code is easier to defend in the exam; the "@" case would have put a band on the do-not-list.
**Skipped:** a data file for the free-mail list (a list in code is fine at this size); a shared email-cleaning
helper (one line, used twice); empty emails in the merge (check.py already refuses them).

## 2026-12-18 — Clean-up of all code (four reviews: reuse, simplicity, speed, depth)
**What:**
1. **Less memory, more speed.** `messages.py` now gives every email one at a time, also for a folder of .eml
   files (before: the full mailbox in a list). A single .mbox file is read in one pass, not two. `bodies.py`
   decodes the text of an email only when a kept contact still needs a text (most emails are skipped).
2. **One rule in one place.** One `parse()` helper replaces four copies; one `ARCHIVE_ENDINGS` constant; the
   band-name-to-file-path rule is only in `check.list_file` (commands.py used a copy).
3. **Small fixes.** `extract.py` counts sent emails in its main loop (no second pass). `check.py` skips the
   twice-check for a broken row, and uses a set for speed. `review_server.py` refuses an unknown path before
   it saves. `sample.py` has the current category list (it had "other" and missed promoter and studio).
   Files that were opened without `with` are now closed.
**Why:** The tool must work on a band laptop with a mailbox of 100,000 emails. Copies of the same rule drift
apart (the sample list already had).
**Choices (not done, on purpose):** six small CSV-write blocks stay in their scripts (one script = one job,
easier to read alone). "unknown" stays a model answer; a `!block` command was not added. extract.py and
bodies.py each still read the export once: two passes, but each is simple to explain.
**Open:** the review page builds the full table again on each key press; slow only with thousands of contacts.

## 2026-12-18 — New time measurement after the clean-up
**What:** A full fresh run (no saved AI answers) on the test mailbox: extract 4 s, filter 0 s, bodies 11 s,
classify 11 min 15 s, colleagues 0 s. Total about 12 minutes (the earlier README said 29 minutes).
**Why:** The README tells bands how long to wait. The clean-up made reading faster, so the old number was wrong.
**Choices:** The time does not include the first model download. The AI step is almost all of the time.
**Open:** measured on one fast computer only; a laptop with less GPU will be slower.

## 2026-12-18 — The kit exists: model inside, welcome page, fingerprints
**What:** `kit/make_kit.py` builds `kit/Subnet kit/` (about 4.8 GB): the band scripts, `run.command`, the
guides, the logos, the AI model with its licence, a welcome page `START_HERE.html` (logo and colours of the
fish) and `README.txt` (with the banner), and `SHA256SUMS.txt`. `classify.py` now loads the model from
`model/` when it is there, so nothing is downloaded. `run.command` makes `data/out/` itself, because
Soulseek does not share empty folders. Tested: all fingerprints OK; the model loads with the internet off.
**Why:** The README promised a kit with the model, but it did not exist, and classify.py still downloaded
4 GB from Hugging Face. A tool that travels "like the music" should not need a company's server.
**Choices:** Gemma 4 is Apache 2.0 (since April 2026), so sharing is allowed with the licence text
(`model/LICENSE.txt`); the old note about "Gemma use rules" is gone. The welcome text speaks to the band
as a person: what we promise, what they need, four steps, "we were all new once". baseline.py (paid API),
the study helpers and the plugin stay out of the kit.
**Open:** not yet tested on a band's own laptop; the admin's upload bandwidth for 5 GB per band.

## 2026-12-18 — The kit without Terminal
**What:** The kit no longer asks anyone to open Terminal. `run.command` comes inside `Start Subnet.zip`;
one double-click on the zip gives a `run.command` that opens with a double-click. `run.command` now checks
the fingerprints itself (about 15 seconds, once) and offers to install uv (type `y`). The welcome texts
explain the "cannot be opened" message of macOS (Open Anyway) and speak to small bands *and* DIY labels.
**Why:** The mailbox of our test case is a small DIY label, and its people are not technical. A step
that needs Terminal frightens people and loses them. Every step must be given or nudged.
**Choices:** A zip, because Soulseek loses the "can run" mark of a file and a zip keeps it (tested with
`ditto`). The welcome page now warns: share only `contacts.csv`, never the whole `data/out` folder.
**Open:** test a real download through Nicotine+ on a second Mac (Gatekeeper behaviour, the uv install).

## 2026-12-18 — Buttons instead of typing; plainer welcome text
**What:** settings.py asks its questions in small Mac windows (text boxes, buttons, the file picker for
the mail export) through `osascript`. The uv install question in run.command is a window with
"Not now" / "Install". The welcome texts are shorter and plainer.
**Why:** The owner of the test mailbox found typing in a text window frightening, and the first welcome
text "too AI". People click buttons; they do not type answers into Terminal.
**Choices:** osascript, not a Python window library: it comes with every Mac, so nothing new to install
or explain. A quote in an old answer is removed, because it would break the Mac script.
**Open:** the windows were checked to compile, not clicked through on a second Mac yet.

## 2026-12-18 — A Desktop folder that says what is public and what is private
**What:** `~/Desktop/Subnet/` has three folders: "1 PUBLIC - share this on Soulseek" (the kit, built
there by make_kit.py), "2 PRIVATE - never share, never upload" (shortcuts to the raw mail, the results,
the moderator files and band.txt), "3 CODE" (a shortcut to the project). A "READ ME FIRST.txt" explains it.
**Why:** The private emails and the public kit lived side by side in one project folder. A wrong click in
Nicotine+ could share real people's data. Now the folder names say it.
**Choices:** Shortcuts (symbolic links), not moved files, so the scripts keep their paths.

## 2026-12-18 — Where the contacts stay, for years
**What:** export.py copies the list and the corrections to `My contacts/`, plus a dated copy in
`My contacts/old versions/` that is never overwritten. In a kit, run.command works in
`Documents/Subnet` (shortcuts to the kit's scripts, model and logos), not inside the kit.
The welcome page and the Desktop READ ME say where the list is and how to keep it (Time Machine).
**Why:** The list was one file among 20 work files in data/out, inside the kit folder. Three risks:
the kit folder is shared on Soulseek (private files would be shared), a new kit replaced the folder
(hours of review lost), and a new run overwrote contacts.csv. Now the human work has one home that
outlives the kit, and old versions stay.
**Choices:** Plain CSV, because it will still open in 20 years. Copies, not a database. Documents,
because people know it and Time Machine copies it. Symbolic links, so no script path changes.
**Open:** the admin book (plugin, ~/Subnet admin) needs the same care when it runs for real.
