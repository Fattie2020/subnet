__BANNER__
                      booking contacts

Hello, and welcome.

Subnet turns your band's emails into a contact list of venues, festivals,
labels and the people who helped you play. You check the list yourself, then
you can share it with other bands, and see theirs in return.

The nicest way to read this is START_HERE.html (double-click it).


WHAT WE PROMISE YOU
  - Your emails never leave your computer. The AI runs on your Mac.
  - You see every contact before you share anything.
  - Friends and family stay private, and are never shared.
  - You can take your list out at any time with !remove.

YOU NEED
  - A Mac with an Apple chip (M1 or newer) and about 6 GB of free space.
  - An export of your mailbox, WITH the Sent folder. Do not unpack the zips.
  - About 15 to 60 minutes.

FOUR STEPS
  1. Check that the kit is the real one. Open Terminal, type "cd ", drag this folder in, press
     Enter, then type
         shasum -a 256 -c SHA256SUMS.txt
     Every line must say OK. If one says FAILED, download the kit again,
     only from the user SUBNET.
  2. Double-click run.command. Answer five short questions. Wait.
  3. A page opens in your browser. Check every contact, mark friends as
     private, and save. The file is contacts.csv.
  4. In Nicotine+, share contacts.csv with the user SUBNET and send it the
     message !submit.

IF SOMETHING GOES WRONG
  Nothing is lost: your work stays in data/out/. Read HAVING_ISSUES.md, fix
  the problem, and double-click run.command again. Or ask in the room SUBNET,
  or send the admin !help. We were all new once.

The AI model in model/ is Gemma 4 E4B by Google, under the Apache 2.0
licence (model/LICENSE.txt).

Made with care, shared for free. Play loud, book kindly.
