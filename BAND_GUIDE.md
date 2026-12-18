# Guide — put your contacts in the Subnet book

<img src="assets/subnet.png" alt="Subnet: a fish in a net" width="240">

This guide is for a DIY band, label or venue that wants to share its work contacts (venues, bookers, labels, press)
with the other members of Subnet. It takes about one evening. Most of it is waiting.

**What leaves your computer:** only `contacts.csv` — name, job, company, email, category and city of the
contacts you approve on the review page. Your emails never leave your computer. The AI runs on your Mac.
Friends, spam and unknown contacts stay private.

## What you need
- A Mac with an Apple chip (M1 or newer). The AI step does not run on an older Mac, on Windows or on Linux.
- About 6 GB of free disk space, and internet for the first run (the AI model is about 4 GB).
- An export of the band's mailbox: a folder or an `.mbox` file (for example Google Takeout, or Apple Mail:
  Mailbox → Export Mailbox). The export must include the Sent folder.
- Nicotine+ (a Soulseek app): https://nicotine-plus.org

## Part 1 — Make the list on your Mac
1. Install uv (it runs our Python scripts). Open Terminal and paste:
   `curl -LsSf https://astral.sh/uv/install.sh | sh`
   Then close Terminal and open it again.
2. Put the Subnet folder somewhere you can find it, for example on the Desktop.
3. Double-click `run.command`.
   - If macOS says it cannot open the file (unknown developer, or no permission): open Terminal, type
     `bash ` (with a space), drag `run.command` into the window, and press Enter. This always works.
   - Or: System Settings → Privacy & Security → scroll down → Open Anyway.
4. Answer the five questions. To give the mail export, drag it from the Finder into the window.
   Your answers go in `band.txt`. Next time you can keep them.
5. Wait. The AI step can take one hour. Keep the Mac on power; the script keeps it awake.
6. The review page opens in your browser. Check the categories. Mark friends as `friend`: they stay private.
   Click **Save** often. Click **Save and make my list** at the end.
   The page shows the contacts that will be shared, and the next steps.

If something goes wrong, the window says what to do and stays open. Your work in `data/out/` is kept.
Fix the problem and double-click `run.command` again.

## Part 2 — Set up Nicotine+ (once)
1. Make a Soulseek account in Nicotine+ (the first start asks for a name and a password).
2. Preferences → Chats → turn on **Accept private room invitations**.
3. Ask a Subnet moderator to add you to the private room **SUBNET**. The admin is the user **SUBNET** (the same name as the room).
4. Preferences → Network → **Check Port Status**. "Open" is best. If it is closed, downloads can still work
   when the other side is open, but a VPN or a phone hotspot often blocks them.

## Part 3 — Send the list to the admin
1. Make a folder only for the book, for example `Subnet share`. Put `data/out/contacts.csv` in it.
   Do **not** open and save it in Excel or Numbers: they change the format.
2. Preferences → Shares → add the folder. Set **Accessible To** to **Buddies**.
3. Add the admin as a buddy (Buddies tab, type its name).
4. Main menu → **Rescan Shares**.
5. Send the admin the private message `!submit`. Keep Nicotine+ open. The admin tells you each step:
   it asks for your file list, downloads the file, checks it, and tells you when a moderator approved it.

## Messages from the admin and what to do
| The admin says | Do this |
|---|---|
| The book is only for members | Do Part 2, steps 2 and 3. |
| I just started | Wait one minute, send again. |
| Your app did not send me its list | Nicotine+ open and online? You did not block the admin? Check Port Status. |
| No file named exactly contacts.csv | Check the name, "Accessible To: Buddies", the admin is a buddy, Rescan Shares. |
| I see 2 files named contacts.csv | Share only one. Rescan Shares. `!submit` again. |
| I could not download in 10 minutes | Port closed on both sides, VPN, hotspot, or a full upload queue. Try from another network. |
| Your list was not accepted | Read the reasons. Make the list again with the review page, do not edit it in a spreadsheet. |
| A moderator did not accept your list | Read the reason, fix it, `!submit` again. |

Other commands: `!help` (the steps), `!remove` (take your list out of the book).
To update your list later: run `run.command` again, replace `contacts.csv`, Rescan Shares, `!submit`.
