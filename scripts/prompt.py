"""
prompt.py — the words that classify.py sends to the AI model, with every email.

Why a separate file: this is the part a person reads and improves most (EVOLUTION.md lists each change).
It is text, not code, so it is easier to read here, alone. classify.py imports it.
The band's name is filled in, so the model knows whose emails these are.
"""

from band import read_band

BAND = read_band()["name"]

CATEGORIES = """musician: a musician or band. Clues: sends their own music, asks to play a concert, plays with us.
venue: a club, bar or concert hall, or the person who books it. Clues: offers or confirms a date in
       their place, talks about the stage, sound check, fee, rider, hotel or food for the evening.
festival: a festival, or the person who books it. Clues: the word festival, an edition or a year,
       several days, a line-up with many bands.
label: a record label or music publisher. Clues: releases, records, vinyl, pressing, distribution.
agent: a booking agent. Clues: sells tours or concerts for bands to venues, sends a roster or a list
       of bands, asks us for a fee to book us. A person who books bands for their own club is a venue.
promoter: a person or collective that organises concerts in places they do not own. Clues: a night
       or series with its own name, rents or uses different places, a door deal or a split.
studio: a recording or rehearsal studio, or its engineer. Clues: studio days, recording, mixing,
       rehearsal room, booking hours.
press: a journalist, magazine, radio or blog. Clues: review, interview, article, radio show, premiere.
friend: a private person, not about work. Clues: personal news, no concert, no business.
service: a company that does a paid job for the band. Clues: invoice, order, photos, printing,
       travel tickets, merch. A venue's own production office is part of the venue.
spam: advertising or a robot. Clues: offers to sell, no personal words, newsletter, unsubscribe link.
unknown: the emails do not show it"""


INSTRUCTION = f"""A band ({BAND}) exchanged emails with the contact below. Say who the contact is.
category: choose one:
{CATEGORIES}
city: the city of the venue, festival or office of this contact, as written in the emails.
      Write "unknown" if the emails do not name it. Do not guess from the name or the language.
      Do not use cities from train, flight or travel details.
company: the name of the venue, festival, label, agency or magazine this contact works for,
      as written in the emails. Write "unknown" if the emails do not name it.
job_title: the person's job there in 1 to 3 words (booker, production, press officer), from the signature
      or the emails. Write "unknown" if the emails do not show it.
is_person: true if a person writes from this address, false if it is a robot or a shared system."""
