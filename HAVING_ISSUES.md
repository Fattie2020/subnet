# Having issues?

Find your problem below. If nothing helps, ask in the room `SUBNET`, or send the admin `!help`.
Your work in `data/out/` is always kept: fix the problem and double-click `run.command` again.

## Getting the kit

| Problem | What to do |
|---|---|
| I cannot find the user `SUBNET` | Type the name exactly, in capitals. Use "Browse files" on the user, not a file search. |
| The download stays "queued" | The admin shares with many people. Keep your app open; the download starts when a slot is free. |
| The download stops or fails | Often a closed port on your side, see "Connections" below. Retry the download; it continues where it stopped. |
| I found `Subnet kit` from another user | Do not use it. It may be changed. Download only from the user `SUBNET`. |

## Starting `run.command`

| Problem | What to do |
|---|---|
| "run.command" does not exist | Double-click `Start Subnet.zip` first. It makes `run.command`. |
| "cannot be opened because it is from an unidentified developer" | Click Done. Open System Settings → Privacy & Security, scroll down, click Open Anyway. Double-click `run.command` again. |
| "permission denied" | Same as above: `bash ` + drag the file. |
| "uv is not installed" | Double-click `run.command` again and type `y` when it offers to install uv. |
| "This computer has no Apple chip" | The AI step needs an M1 Mac or newer. Ask someone in your group with a newer Mac. |
| The window closes at once | Open Terminal, type `bash `, drag `run.command` in, press Enter. Now the message stays visible. |

## The mail export

| Problem | What to do |
|---|---|
| "Read 0 emails" | The path is wrong, or the export is empty. Drag the export folder or `.mbox` file into the window again. |
| "no email in the export was sent from …" | The address in `band.txt` is wrong, or the Sent folder is missing. Export again and include **Sent**. |
| Gmail: Google Takeout gives many `.zip` or `.tgz` files | Do not unpack them. Put them all in one folder and give that folder. Subnet reads inside them. |
| Apple Mail: only one mailbox | Export the inbox and the Sent mailbox (Mailbox → Export Mailbox), put both in one folder. |
| Outlook, Thunderbird, other apps | Export as `.mbox` if the app can. Thunderbird keeps mbox files in its profile folder. |
| Very few contacts | The export may cover only a short time. Check the date range in your mail app. |

## The AI model

| Problem | What to do |
|---|---|
| "Could not load the AI model" | The first run downloads about 4 GB. Stay online, free at least 6 GB, start again. |
| The download is very slow or stops | Try another network. A VPN or a phone hotspot can be slow; the download continues on the next start. |
| "Only … GB is free" | Empty the trash, delete large files, start again. |
| The AI step is very slow | Normal: up to one hour. Keep the Mac on power. Close large apps (browsers, video, games) to free memory. |
| The Mac gets hot and loud | Normal during the AI step. Keep it on a hard surface. |
| The Mac went to sleep | The script keeps it awake, but closing the lid stops it. Start again: finished steps are kept. |
| The answers look wrong | You correct them on the review page. That is what the page is for. |
| "Killed", or the Mac freezes | Too little memory (8 GB Macs). Close every other app and start again. |

## The review page

| Problem | What to do |
|---|---|
| The page does not open | Open your browser at `http://127.0.0.1:8765`. |
| "Address already in use" | The page is already open in another window. Close the old Terminal window, start again. |
| I lost my changes | Click **Save** often. Saved work is kept even when you run the AI again. |
| `contacts.csv` looks broken in Excel | Do not open and save it in Excel or Numbers: they change the format. Make it again with the page. |

## Connections (Soulseek and Nicotine+)

Soulseek sends files directly between computers. For this, one side must accept incoming connections
through a **listening port**. Nicotine+ shows its port in Preferences → Network. If both sides have a
closed port, no file can move.

| Problem | What to do |
|---|---|
| Check Port Status says "closed" | Turn on **UPnP** in Nicotine+ (Preferences → Network) and in your router. Or open the port in the router by hand ("port forwarding" to this computer, TCP). |
| The router has no UPnP or port forwarding | Some internet providers share one public address between many homes (called CGNAT). Then no port can open. Ask the provider for a public IP address, or use another network. |
| It works at home but not elsewhere | Public Wi-Fi (university, café) often blocks incoming connections. Use home internet. |
| VPN | Most VPNs block incoming connections. Turn the VPN off, or use a VPN with port forwarding. |
| Phone hotspot | Mobile networks almost always block incoming connections. Use another network. |
| The macOS firewall asks about Nicotine+ | Click **Allow**. If you clicked Deny: System Settings → Network → Firewall → Options → allow Nicotine+. |
| Many downloads at once fail | Your router may limit connections. Download one folder at a time. |

## Sending your list to the admin

| The admin says | Do this |
|---|---|
| The book is only for members | Ask a moderator to add you to the room `SUBNET`. |
| I just started | Wait one minute, send `!submit` again. |
| Your app did not send me its list | Nicotine+ open and online? You did not block `SUBNET`? Check Port Status. |
| No file named exactly contacts.csv | Check the name, "Accessible To: Buddies", `SUBNET` is your buddy, then Rescan Shares. |
| I see 2 files named contacts.csv | Share only one. Rescan Shares. `!submit` again. |
| I could not download in 10 minutes | Ports closed on both sides, VPN, hotspot, or a full upload queue. See "Connections". |
| Your list was not accepted | Read the reasons. Make the list again with the review page. |
| A moderator did not accept your list | Read the reason, fix it, `!submit` again. |
| The admin does not answer | The admin's computer may be off. Try later, or ask in the room. |

## Browsing the book

| Problem | What to do |
|---|---|
| I cannot see the book | You must be in the room and approved. Ask a moderator. |
| The book is empty or gone | The admin's computer is off. Try later. |
| A contact is wrong or out of date | Tell the member named in `added_by`, or a moderator. |
| I am in the book and want out | Reply STOP to the notice email, or ask a moderator. You are removed. |
