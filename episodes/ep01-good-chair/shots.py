"""
Episode 1, "The Good Chair": shot list (draft 9, Smiling Friends pass), the master for the animatic,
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
    ("01", STUDIO, "WIDE", "The studio, morning. Kolurin at his desk, frowning at a screensaver. Kuwolskii spins slowly in his chair, eating from a lunchbox.",
     [("hold", 1.6)]),
    ("02", STUDIO, "MCU Kolurin", "Kolurin turns. Clocks it.",
     [("K", "So u just casually eating from a lunchbox with Kolurin written on it.|So you just casually eating from a lunchbox with Kolurin written on it.", {"e": "glare"})]),
    ("03", STUDIO, "MCU Kuwolskii", "He keeps chewing. Too long. Then:",
     [("hold", 0.9), ("W", "Hmm?", {"e": "smirk", "gap": 0.35})]),
    ("04", INSERT, "INSERT lunchbox lid", "Kolurin's finger jabs the lid: KOLURIN in big marker letters. Underlined twice.",
     [("hold", 1.0)]),
    ("05", STUDIO, "MCU Kuwolskii", "Still chewing.",
     [("W", "Wym. That could be anyone.|Whatchu mean. That could be anyone.", {"e": "serious"})]),
    ("06", STUDIO, "MCU Kolurin", "To the empty room, like there's a jury. He nearly swears, then swerves.",
     [("K", "Who the fu— fiddlesticks is anyone. Niggas can't even have lunch round here.|Who the fuck~ // Fiddlesticks is anyone. Niggas can't even have lunch round here.", {"e": "glare"})]),
    ("07", STUDIO, "MCU Kuwolskii", "Another bite. Gentle.",
     [("W", "Yuh, u gotta clear ur head bro. It's all in the mind.|Yuh, you gotta clear your head bro. It's all in the mind.", {"e": "grin"})]),
    ("08", STUDIO, "CU Kolurin", "He genuinely thinks about it.",
     [("hold", 0.7), ("K", "...is it?", {"e": "focused", "gap": 0.5})]),
    ("09", STUDIO, "MCU Kuwolskii", "Shrugs. Keeps chewing. Nobody says anything for way too long.",
     [("W", "Hmm? I dunno.", {"e": "smirk", "gap": 1.5})]),
    ("10", STUDIO, "CU Kolurin", "",
     [("K", "...u still chewing.|You still chewing.", {"e": "frown"}), ("W", "It's a lot of rice.")]),
    ("11", STUDIO, "WIDE door", "The door opens. MR. ODEH, 60s, a barber, neat as a pin, holding an old photo in a ziplock bag with both hands.",
     [("hold", 1.6)]),
    ("12", INSERT, "TITLE", "PAUSE  ·  THE GOOD CHAIR",
     [("hold", 2.0)]),

    # ---------------------------------------------------------------- SCENE 1: THE CLIENT
    ("13", STUDIO, "WIDE", "Kuwolskii is already up, arm around Mr. Odeh, steering him straight to Kolurin's chair.",
     [("W", "My guy. Sit. Take the good chair.", {"gap": 0.05})]),
    ("14", STUDIO, "MCU Kolurin", "",
     [("K", "That's MY chair.|That's my chair.", {"e": "glare", "ov": 0.35})]),
    ("15", STUDIO, "MS Kuwolskii", "Flat, like it's normal.",
     [("W", "One time I said \"that's my chair\". Turned around, chair rolled into a lift. Doors closed. Never saw it again. No cap.|One time I said, that's my chair. Turned around, chair rolled into a lift. Doors closed. Never saw it again. No cap.", {"e": "serious"})]),
    ("16", STUDIO, "CU Kolurin", "Lost.",
     [("hold", 0.5), ("K", "...which floor?", {"e": "surprised"})]),
    ("17", STUDIO, "MCU Kuwolskii", "",
     [("W", "Hmm?", {"e": "smirk", "gap": 0.4})]),
    ("18", STUDIO, "WIDE", "Mr. Odeh is already in the chair. He has reclined it all the way back. He is almost horizontal. Nobody mentions it.",
     [("hold", 1.8)]),
    ("19", INSERT, "INSERT photo", "The photo, still in its ziplock: a small barbershop, 1974. A young barber, his father, mid-laugh, clippers in hand. A hand-painted sign above the door.",
     [("hold", 1.8)]),
    ("20", STUDIO, "MCU Mr. Odeh", "Very calm. From almost horizontal.",
     [("O", "I've kept it in a ziplock for forty years."), ("hold", 0.6),
      ("O", "My father's shop. People say I need a website."), ("hold", 0.5),
      ("O", "I don't want a website. I want this.", {"gap": 0.4})]),
    ("21", STUDIO, "TWO-SHOT over the photo", "Both stare at the photo. For one moment they look like professionals.",
     [("hold", 1.4)]),
    ("22", STUDIO, "CU Kolurin", "Quiet, for once.",
     [("K", "Who painted the sign?", {"e": "focused"})]),
    ("23", STUDIO, "MCU Mr. Odeh", "",
     [("O", "He did. One afternoon. Everyone on the street knew where to go.", {"gap": 0.3})]),
    ("24", STUDIO, "MCU Kuwolskii", "Gently.",
     [("W", "Then that's what we build. Somewhere everyone knows to go.", {"e": "grin"})]),
    ("25", STUDIO, "WIDE", "Mr. Odeh nods, moved. He un-reclines the chair. It takes a very long time. It creaks the whole way. Nobody helps. He leaves. The door shuts.",
     [("hold", 3.2)]),
    ("26", STUDIO, "TWO-SHOT", "",
     [("K", "What does that mean.", {"gap": 0.15}), ("W", "No idea. Sounded hard though.")]),

    # ---------------------------------------------------------------- SCENE 2: STEPPING IN
    ("27", INSERT, "INSERT photo", "Kuwolskii slides the photo out of the ziplock and draws the pause mark on it with a marker: two bars, a line.",
     [("hold", 1.2)]),
    ("28", STUDIO, "TWO-SHOT", "Kolurin, very official.",
     [("K", "Rules. Don't touch nothing. Don't talk to nobody. Back before the flash."),
      ("W", "What flash.", {"ov": 0.25}), ("K", "The... flash. There's always a flash."), ("W", "Why."),
      ("K", "I dunno, it's a photo.", {"gap": 0.3})]),
    ("29", STUDIO, "TWO-SHOT", "They both nod. Good enough.",
     [("hold", 0.8)]),
    ("30", INSERT, "INSERT finger on the mark", "Kuwolskii presses the mark. The photo's warm, grainy colour spreads over the desk, the walls, them.",
     [("hold", 2.0)]),

    # ---------------------------------------------------------------- SCENE 3: 1974
    ("31", Y1974, "WIDE street", "1974. Soft grain, warm colour, everything frozen: a man mid-sneeze, a bird hanging in the air. They're the only things moving.",
     [("hold", 2.0)]),
    ("32", Y1974, "MS Kuwolskii", "He pokes the frozen sneezing man in the cheek. Nothing. Pokes him again.",
     [("hold", 1.2)]),
    ("33", Y1974, "TWO-SHOT", "",
     [("K", "Stop poking the man."), ("W", "He's not gonna remember.", {"ov": 0.1}), ("K", "HE'S IN A PHOTO.|He's in a photo!", {"gap": 0.4})]),
    ("34", Y1974, "WIDE the sign", "Brush strokes. Three colours. The letters aren't even.",
     [("K", "It's crooked.", {"gap": 0.15}), ("W", "So fix it.")]),
    ("35", Y1974, "MS Kolurin", "He reaches up and pushes one end of the sign. Now it's much more crooked. They look at it.",
     [("hold", 1.3), ("K", "That's better.", {"e": "focused", "gap": 0.1}), ("W", "Way better.")]),
    ("36", Y1974, "INT barbershop", "The barber, frozen mid-laugh. The chair is empty. Kuwolskii looks at the chair.",
     [("hold", 1.2)]),
    ("37", Y1974, "TWO-SHOT through the window", "Kolurin outside the window, Kuwolskii inside next to the chair.",
     [("K", "Don't sit in the chair."), ("W", "I'm not gonna sit in the chair.", {"ov": 0.15})]),
    ("38", Y1974, "MS Kuwolskii", "He sits in the chair.",
     [("hold", 0.8),
      ("W", "One time I didn't sit down. Pigeon took the seat. Whole bus ride, me and this pigeon, eye contact. Never again.", {"e": "serious"})]),
    ("39", Y1974, "INT barbershop", "The world lurches. Unpaused. Clippers, a radio, the street. The barber finishes his laugh, sees a customer, sweeps the cape around Kuwolskii's neck.",
     [("hold", 1.0), ("B", "Cap off."), ("W", "Just a little off the top.")]),
    ("40", Y1974, "WIDE door", "Kolurin runs in to drag him out, trips on the doorstep, lands on the waiting bench between two old men, who shift over like he's a regular.",
     [("hold", 2.2)]),
    ("41", Y1974, "MONTAGE", "Quick cuts: a sweet from the jar somehow in Kolurin's hand. The barber greeting everyone who passes by name. A kid. An old man in no hurry. Nobody selling anything.",
     [("hold", 3.2)]),
    ("42", Y1974, "TWO-SHOT bench", "The old man nods at the barber.",
     [("M", "Thirty years. Never once asked my name twice.", {"gap": 0.2}), ("K", "That's brazy."),
      ("M", "It's Dennis.", {"gap": 0.6}), ("K", "...okay."), ("M", "Now you'll never have to ask.", {"gap": 1.4})]),
    ("43", Y1974, "WIDE the sign", "The sign, hanging by one end since Kolurin \"fixed\" it, falls and lands upright in the doorway, flat on a man walking past. He gets up. Reads it. Goes in. So does everyone else. The shop fills up.",
     [("hold", 3.2)]),
    ("44", Y1974, "MS Kuwolskii", "In the chair, cape on, mid-haircut.",
     [("W", "See. Way better.", {"e": "grin"})]),
    ("45", Y1974, "WIDE street", "Across the street, a photographer raises a camera.",
     [("hold", 0.8), ("K", "Flash. There IS a flash. I was right. I'm never right.")]),
    ("46", Y1974, "WIDE street", "They run, Kuwolskii mid-haircut, cape still on. Kolurin goes back for a second sweet. FLASH. White.",
     [("hold", 2.0)]),

    # ---------------------------------------------------------------- SCENE 4: BACK AT BASE
    ("47", INSERT, "INSERT photo", "Back on the desk. The photo has changed: the sign leans in the doorway, a man is flattened under it, the shop is full, and at the edge of the frame there's a blur in a cape.",
     [("hold", 1.8)]),
    ("48", STUDIO, "TWO-SHOT", "",
     [("K", "We changed the photo.", {"gap": 0.05}), ("W", "We improved the photo.", {"ov": 0.1})]),
    ("49", STUDIO, "TWO-SHOT at the computer", "They sit. Neither of them types.",
     [("hold", 1.0), ("K", "So what did we learn."), ("W", "Haircuts are free if u leave fast.|Haircuts are free if you leave fast.")]),
    ("50", STUDIO, "CU Kolurin", "Flat, playing along.",
     [("K", "Yah but ur timing has to be elite.|Yah but your timing has to be elite.", {"e": "frown"})]),
    ("51", STUDIO, "MCU Kuwolskii", "Dead serious.",
     [("W", "Facts. One time I left a barber halfway. One side done. Three weeks, people only talked to my left side.", {"e": "serious"})]),
    ("52", STUDIO, "CU Kolurin", "",
     [("K", "Elite, bro.", {"e": "frown"}), ("hold", 1.0)]),
    ("53", STUDIO, "WIDE door", "The door opens: Mr. Odeh, back early. Both panic. The screen is blank.",
     [("hold", 1.0), ("O", "Well?")]),
    ("54", STUDIO, "CU Kolurin", "Silence. He looks at the photo. Something actually lines up in his head.",
     [("hold", 1.1), ("K", "Ur dad never asked nobody's name twice.|Your dad never asked nobody's name twice.", {"e": "focused"})]),
    ("55", STUDIO, "MCU Mr. Odeh", "He stops.",
     [("hold", 0.9)]),
    ("56", STUDIO, "MCU Kuwolskii", "Catching it.",
     [("W", "So the site don't sell nothing. It's the sign, big, his letters. And one line.", {"e": "grin"})]),
    ("57", INSERT, "INSERT the screen", "Two-finger typing. Under the hand-painted sign: \"Come in. We'll know your name by the second visit.\"",
     [("hold", 2.8)]),
    ("58", STUDIO, "WIDE", "Mr. Odeh looks at it for a long time. Says nothing. Puts a hand on each of their shoulders. Leaves. The door shuts.",
     [("hold", 3.0)]),
    ("59", STUDIO, "TWO-SHOT", "",
     [("K", "How did we do that."), ("W", "It's all in the mind, bro."), ("hold", 0.5), ("K", "...yeah. Yeah, it is.")]),

    # ---------------------------------------------------------------- TAG
    ("60", STUDIO, "MCU Kolurin", "He opens his new lunchbox. Empty. Again.",
     [("hold", 0.8), ("K", "Bro ate it twice.", {"e": "glare"})]),
    ("61", STUDIO, "TWO-SHOT", "Kuwolskii still has the barber's cape on. Something under his cap is clearly a different shape now.",
     [("K", "Show me the haircut."), ("W", "Hmm?", {"gap": 0.6})]),
    ("62", STUDIO, "CU Kolurin", "Kuwolskii lifts the cap. We only see Kolurin's face. A very long silence.",
     [("hold", 2.2), ("K", "...put it back.", {"e": "surprised", "gap": 0.3})]),
    ("63", INSERT, "PAUSE", "The pause button hits. PAUSED. End card.",
     [("hold", 2.4)]),
]

# Who is in frame when the framing alone doesn't say (default: WIDE/TWO-SHOT = both).
CAST = {"11": "KWO", "13": "KWO", "18": "KWO", "20": "O", "23": "O", "25": "KWO", "36": "WB",
        "39": "WB", "40": "KWM", "42": "KM", "53": "KWO", "55": "O", "58": "KWO"}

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
NAMES = {"K": "KOLURIN", "W": "KUWOLSKII", "O": "MR. ODEH", "B": "BARBER", "M": "OLD MAN"}
