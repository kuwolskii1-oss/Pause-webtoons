"""
Episode 1, "The Good Chair": shot list (draft 10: rebuilt from watching Smiling Friends, see series/comedy-notes.md), the master for the animatic,
the visual rough and later the keyframes.

Each shot: (id, scene, framing, what we see, events)
Events, played in order:
  ("K", text)            Kolurin says it          ("W" Kuwolskii, "O" Mr. Odeh,
  ("K", text, opts)        with options            "B" barber, "M" old man)
  ("hold", seconds)      silent action
Line options: e = expression for the close-up (see EXPRESSIONS in rough.py),
              ov = seconds this line starts BEFORE the previous one ends (talking over),
              gap = pause after the line (default: a short natural breath).
A "|" splits what is shown on screen from what the temp voice says when they differ.
Framing decides the picture: WIDE, TWO-SHOT, MS/MCU/CU <name>, INSERT, TITLE, PAUSE, MONTAGE.
CAST overrides who is in frame when the framing alone doesn't say.
"""

STUDIO, Y1974, INSERT = "studio", "1974", "insert"

SHOTS = [
    # ---------------------------------------------------------------- COLD OPEN
    ("01", STUDIO, "WIDE", "The studio, morning. Static. Kolurin at his desk. Kuwolskii in the next chair, eating rice out of a lunchbox.",
     [("hold", 1.4)]),
    ("02", STUDIO, "MCU Kolurin", "Kolurin turns. Clocks it.",
     [("K", "So u just casually eating from a lunchbox with Kolurin written on it.|So you just casually eating from a lunchbox with Kolurin written on it.", {"e": "glare"})]),
    ("03", STUDIO, "MCU Kuwolskii", "He keeps chewing. Too long. Then:",
     [("hold", 1.0), ("W", "Hmm?", {"e": "smirk"})]),
    ("04", INSERT, "INSERT lunchbox lid", "The lid: KOLURIN in big marker letters. Underlined twice.",
     [("hold", 0.9)]),
    ("05", STUDIO, "MCU Kuwolskii", "Still chewing.",
     [("W", "Wym. That could be anyone.|Whatchu mean. That could be anyone.", {"e": "serious"})]),
    ("06", STUDIO, "MCU Kolurin", "To the empty room, like there's a jury. He nearly swears, then swerves.",
     [("K", "Who the fu— fiddlesticks is anyone. Niggas can't even have lunch round here.|Who the fuck~ // Fiddlesticks is anyone. Niggas can't even have lunch round here.", {"e": "glare"})]),
    ("07", STUDIO, "MCU Kuwolskii", "Another bite. Gentle.",
     [("W", "Yuh, u gotta clear ur head bro. It's all in the mind.|Yuh, you gotta clear your head bro. It's all in the mind.", {"e": "grin"})]),
    ("08", STUDIO, "CU Kolurin", "He genuinely thinks about it.",
     [("hold", 0.7), ("K", "...is it?", {"e": "focused"})]),
    ("09", STUDIO, "MCU Kuwolskii", "Shrugs. Chews. Nobody says anything for way too long.",
     [("W", "Hmm? I dunno.", {"e": "smirk", "gap": 2.6})]),
    ("10", STUDIO, "CU Kolurin", "",
     [("K", "...u still chewing.|You still chewing.", {"e": "frown"}), ("W", "It's a lot of rice.")]),
    ("11", STUDIO, "WIDE door", "The door opens. MR. ODEH, 60s, barber, neat as a pin, holding an old photo in a ziplock bag with both hands.",
     [("hold", 1.4)]),
    ("12", INSERT, "TITLE", "PAUSE  ·  THE GOOD CHAIR",
     [("hold", 1.8)]),

    # ---------------------------------------------------------------- THE CLIENT (one static wide, cut-ins)
    ("13", STUDIO, "WIDE", "Kuwolskii is already up, arm around Mr. Odeh, steering him straight to Kolurin's chair.",
     [("W", "My guy. Sit. Take the good chair."), ("K", "That's MY chair.|That's my chair.", {"ov": 0.3})]),
    ("14", STUDIO, "MS Kuwolskii", "Calm. Like it's a normal thing to say.",
     [("W", "One time I said \"that's my chair\". Turned around, chair rolled into a lift. Doors closed. Never saw it again. No cap.|One time I said, that's my chair. Turned around, chair rolled into a lift. Doors closed. Never saw it again. No cap.", {"e": "serious"})]),
    ("15", STUDIO, "CU Kolurin", "",
     [("hold", 0.6), ("K", "...which floor?", {"e": "surprised"}), ("W", "Hmm?")]),
    ("16", STUDIO, "WIDE", "Mr. Odeh is in the chair. He has reclined it all the way back. He is horizontal. He stays like this the whole scene. Nobody mentions it.",
     [("hold", 1.6), ("O", "I need a website."), ("K", "Cool. For the shop?"), ("O", "For Dennis.", {"gap": 0.9})]),
    ("17", INSERT, "INSERT photo", "The photo in its ziplock: the barbershop, 1974. His father mid-laugh with the clippers. On the waiting bench, a man in a cardigan, eating.",
     [("O", "That's Dennis.", {"gap": 0.6})]),
    ("18", STUDIO, "MCU Mr. Odeh", "From horizontal. Very calm.",
     [("O", "Dennis sat on that bench thirty years. Never paid for a haircut. Never got one. Just sat there."),
      ("O", "He's in every photo we have."),
      ("O", "My wedding photo. He's in it. I didn't invite him.", {"gap": 0.4})]),
    ("19", STUDIO, "TWO-SHOT", "Both of them. Blank.",
     [("hold", 1.6)]),
    ("20", STUDIO, "MCU Mr. Odeh", "",
     [("O", "I want the website to have this photo."), ("hold", 0.5), ("O", "Without Dennis.")]),
    ("21", STUDIO, "CU Kolurin", "",
     [("K", "So like... crop him?", {"e": "focused"})]),
    ("22", STUDIO, "MCU Mr. Odeh", "",
     [("O", "No. I want him to not be there."), ("O", "Like he never came.", {"gap": 0.5})]),
    ("23", STUDIO, "MCU Kuwolskii", "Instantly, cheerfully.",
     [("W", "Bet.", {"e": "grin", "gap": 0.2}), ("W", "Yeah we can do that.", {"e": "grin"})]),
    ("24", STUDIO, "CU Kolurin", "Looks at Kuwolskii. Looks at the client. Looks at Kuwolskii.",
     [("hold", 1.2)]),
    ("25", STUDIO, "WIDE", "Mr. Odeh un-reclines the chair. It takes a very long time. It creaks the whole way. Nobody helps. He leaves. The door shuts.",
     [("hold", 3.4)]),
    ("26", STUDIO, "TWO-SHOT", "",
     [("K", "We can't do that."),
      ("W", "One time I removed a guy from a group photo. Just asked him to leave. Before the photo.", {"e": "serious"}),
      ("K", "That's not removing him, that's just—|That's not removing him, that's just, uh~", {"ov": 0.1}),
      ("W", "Worked though.", {"ov": 0.15})]),
    ("27", INSERT, "INSERT photo", "Kuwolskii slides the photo out of the ziplock and draws the pause mark on it with a marker: two bars, a line.",
     [("hold", 1.2)]),
    ("28", STUDIO, "TWO-SHOT", "Kolurin, very official.",
     [("K", "Rules. Don't touch nothing. Don't talk to nobody. Back before the flash."),
      ("W", "What flash.", {"ov": 0.2}),
      ("K", "The... flash. There's always a flash."),
      ("W", "Why."),
      ("K", "I dunno, it's a photo.")]),
    ("29", INSERT, "INSERT finger on the mark", "Kuwolskii presses the mark. The photo's warm, grainy colour spreads over the desk, the walls, them.",
     [("hold", 1.6)]),

    # ---------------------------------------------------------------- 1974
    ("30", Y1974, "WIDE street", "1974. Grain, warm colour, everything frozen: a man mid-sneeze, a bird hanging in the air. They're the only things moving.",
     [("hold", 1.8)]),
    ("31", Y1974, "TWO-SHOT", "Kuwolskii pokes the frozen sneezing man in the cheek. Again.",
     [("K", "Stop poking the man."), ("W", "He's not gonna remember.", {"ov": 0.1}), ("K", "HE'S IN A PHOTO.|He's in a photo!")]),
    ("32", Y1974, "INT barbershop", "Inside. The barber frozen mid-laugh. DENNIS on the bench, frozen mid-bite. Cardigan. At peace.",
     [("hold", 1.0), ("K", "Okay. We just move him.")]),
    ("33", Y1974, "INT barbershop", "They each take an arm and lift. Dennis does not move. At all. They strain. Kuwolskii gives up first and sits down in the barber chair to rest.",
     [("hold", 2.2)]),
    ("34", Y1974, "INT barbershop", "The world lurches. Unpaused. Clippers buzz, a radio, the street. The barber finishes his laugh, sees a customer, sweeps a cape around Kuwolskii's neck.",
     [("B", "Cap off."), ("W", "Just a little off the top.")]),
    ("35", Y1974, "TWO-SHOT bench", "Dennis, unfrozen, looks at Kolurin, who is still holding his arm.",
     [("M", "You here for a cut?"), ("K", "No. I'm here to remove you."), ("hold", 0.5), ("M", "Oh."), ("M", "Okay.", {"gap": 1.2})]),
    ("36", Y1974, "TWO-SHOT bench", "Dennis does not move. Kolurin sits down next to him. Takes the lunchbox from his own pocket. Eats.",
     [("M", "Thirty years I've been coming here. Never needed a haircut."),
      ("K", "Then why are you here."),
      ("M", "My wife thinks I'm at work."),
      ("hold", 0.5),
      ("M", "I got fired in 1951.", {"gap": 0.6}),
      ("K", "That's brazy."),
      ("M", "It's Dennis.", {"gap": 0.6}),
      ("K", "...okay.")]),
    ("37", Y1974, "CU Kolurin", "He thinks. Says the honest thing.",
     [("hold", 0.8), ("K", "You could just go home and tell her.|You could just... go home. And tell her.", {"e": "focused"})]),
    ("38", Y1974, "TWO-SHOT bench", "",
     [("hold", 0.9), ("M", "Huh."), ("M", "Never thought of that."), ("hold", 0.4), ("M", "Okay. Bye.")]),
    ("39", Y1974, "WIDE door", "Dennis leaves. Thirty years, gone in two seconds. Kolurin is alone on the bench, eating.",
     [("hold", 1.6)]),
    ("40", Y1974, "WIDE street", "Across the street, a photographer raises a camera.",
     [("W", "Yo. Flash.", {"gap": 0.3}), ("K", "Flash. There IS a flash. I was right. I'm never right."), ("hold", 0.4)]),
    ("41", INSERT, "FLASH", "White.",
     [("hold", 0.7)]),

    # ---------------------------------------------------------------- BACK
    ("42", INSERT, "INSERT photo", "Back on the desk. The photo has changed. No Dennis. On the bench, mid-bite, Kolurin. In the chair, in a cape, half a haircut, Kuwolskii.",
     [("hold", 2.2)]),
    ("43", STUDIO, "TWO-SHOT", "",
     [("K", "We're in it."), ("W", "Dennis isn't.", {"gap": 0.8}),
      ("K", "So what did we learn."),
      ("W", "Haircuts are free if u leave fast.|Haircuts are free if you leave fast."),
      ("K", "Yah but ur timing has to be elite.|Yah but your timing has to be elite.", {"e": "frown"})]),
    ("44", STUDIO, "WIDE door", "The door opens: Mr. Odeh, back early. Both freeze.",
     [("hold", 1.0)]),
    ("45", STUDIO, "MCU Mr. Odeh", "He looks at the photo for a long time.",
     [("hold", 2.2), ("O", "Dennis is gone."), ("W", "Yeah."), ("O", "Where did he go?"), ("K", "He went home.", {"gap": 1.0})]),
    ("46", STUDIO, "MCU Mr. Odeh", "Quietly, to the photo.",
     [("O", "He came to my father's funeral. Sat on the bench at the back."),
      ("hold", 0.6),
      ("O", "Only one who brought food.", {"gap": 2.4})]),
    ("47", STUDIO, "TWO-SHOT", "Blank stares.",
     [("W", "So... crop him or?"), ("hold", 1.2)]),
    ("48", STUDIO, "MCU Mr. Odeh", "",
     [("O", "...put him back.")]),
    ("49", STUDIO, "CU Kolurin", "",
     [("K", "We can't put him back.", {"gap": 0.3}), ("hold", 1.0), ("K", "Use the wedding photo. He's in that one.", {"e": "focused"})]),
    ("50", STUDIO, "MCU Mr. Odeh", "",
     [("hold", 0.8), ("O", "...yes.|Mm. Yes.")]),
    ("51", INSERT, "INSERT the screen", "The site. Hero image: the wedding photo, Dennis in the back, eating. One line: \"Odeh's. Since 1974. Everyone welcome. Even Dennis.\"",
     [("hold", 2.6)]),
    ("52", STUDIO, "WIDE", "Mr. Odeh looks at it for a long time. Says nothing. Puts a hand on each of their shoulders. Leaves. The door shuts.",
     [("hold", 3.0)]),
    ("53", STUDIO, "TWO-SHOT", "",
     [("K", "How did we do that."), ("W", "It's all in the mind, bro."), ("hold", 0.5), ("K", "...yeah. Yeah, it is.")]),

    # ---------------------------------------------------------------- TAG
    ("54", STUDIO, "MCU Kolurin", "He reaches for his lunchbox. It isn't there.",
     [("K", "Where's my lunchbox.", {"e": "frown"}), ("W", "Hmm?")]),
    ("55", INSERT, "INSERT photo", "In the photo, on the bench: Kolurin, eating from it.",
     [("hold", 1.4)]),
    ("56", STUDIO, "CU Kolurin", "",
     [("K", "...I ate it.", {"e": "surprised"}), ("W", "Could be anyone.", {"gap": 0.8})]),
    ("57", STUDIO, "TWO-SHOT", "Kuwolskii still has the barber's cape on. He lifts his cap. We only see Kolurin's face. A very long silence.",
     [("hold", 2.4), ("K", "...put it back.", {"e": "surprised"}), ("hold", 0.4)]),
    ("58", INSERT, "PAUSE", "The pause button hits. PAUSED. End card.",
     [("hold", 2.4)]),
]

# Who is in frame when the framing alone doesn't say (default: WIDE/TWO-SHOT = both).
CAST = {"11": "KWO", "13": "KWO", "16": "KWO", "25": "KWO", "32": "KWBM", "33": "KWBM", "34": "KWBM",
        "35": "KM", "36": "KM", "38": "KM", "39": "K", "44": "KWO", "52": "KWO"}

# Temp voices. Chatterbox (free, local, expressive) speaks every line in the timbre of
# a reference clip in voice/ref/ (made from the old Kokoro takes, all synthetic):
# (reference, exaggeration, cfg). Higher exaggeration = more energy; lower cfg = faster,
# looser delivery. Placeholders until the team records their own voices (with consent).
TAKES = {
    "K": ("K", 0.75, 0.35),     # Kolurin: loud, quick, irritated
    "W": ("W", 0.45, 0.45),     # Kuwolskii: unbothered, a beat slower
    "O": ("O", 0.4, 0.5),       # Mr. Odeh: gentle
    "B": ("B", 0.55, 0.4),      # the barber
    "M": ("M", 0.35, 0.5),      # the old man
}
# Old Kokoro voices, kept so build.py --kokoro can still do a quick draft.
VOICES = {
    "K": ("am_fenrir", 1.08),   # Kolurin: loud kind of stupid
    "W": ("am_echo", 0.96),     # Kuwolskii: calm kind of stupid
    "O": ("bm_daniel", 0.9),    # Mr. Odeh
    "B": ("am_onyx", 1.0),      # the barber
    "M": ("bm_lewis", 0.9),     # the old man
}
NAMES = {"K": "KOLURIN", "W": "KUWOLSKII", "O": "MR. ODEH", "B": "BARBER", "M": "DENNIS"}
