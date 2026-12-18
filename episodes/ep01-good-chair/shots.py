"""
Episode 1, "The Good Chair": shot list, the master for the animatic and keyframes.

Each shot: (id, scene, framing, what we see, events)
Events, played in order:
  ("K", text)            Kolurin says it
  ("W", text)            Kuwolskii says it
  ("O", text)            Mr. Odeh   ("B" barber, "M" old man)
  ("hold", seconds)      silent action
Text in [brackets] is shown on screen but not spoken; a "|" splits what is
shown from what the temp voice says when they differ ("Wym|What you mean").
Lines come from series/ep01-script.md (draft 7).
"""

STUDIO, Y1974, INSERT = "studio", "1974", "insert"

SHOTS = [
    # ---------------------------------------------------------------- COLD OPEN
    ("01", STUDIO, "WIDE", "The studio, morning. Kolurin at his desk, frowning at a screensaver. Kuwolskii spins slowly in his chair, eating from a lunchbox.",
     [("hold", 2.6)]),
    ("02", STUDIO, "MCU Kolurin", "Kolurin turns. Clocks it.",
     [("K", "So u just casually eating from a lunchbox with Kolurin written on it.|So you just casually eating from a lunchbox with Kolurin written on it.")]),
    ("03", STUDIO, "MCU Kuwolskii", "Mouth full. Peaceful.",
     [("W", "Hmm?")]),
    ("04", INSERT, "INSERT lunchbox lid", "Kolurin's finger jabs the lid: KOLURIN in big marker letters.",
     [("hold", 1.3)]),
    ("05", STUDIO, "MCU Kuwolskii", "Still chewing.",
     [("W", "Wym. That could be anyone.|What you mean. That could be anyone.")]),
    ("06", STUDIO, "MS Kolurin", "To the empty room, like there's a jury.",
     [("K", "Who the fiddlesticks is anyone. Niggas can't even have lunch round here.")]),
    ("07", STUDIO, "MCU Kuwolskii", "Another bite. Gentle.",
     [("W", "Yuh, u gotta clear ur head bro. It's all in the mind.|Yuh, you gotta clear your head bro. It's all in the mind.")]),
    ("08", STUDIO, "CU Kolurin", "He genuinely thinks about it.",
     [("hold", 0.8), ("K", "...is it?")]),
    ("09", STUDIO, "MCU Kuwolskii", "Shrugs.",
     [("W", "Hmm? I dunno."), ("hold", 0.6)]),
    ("10", STUDIO, "WIDE door", "The door opens. MR. ODEH, 60s, a barber, neat as a pin, holding an old photo like it could break.",
     [("hold", 2.2)]),
    ("11", INSERT, "TITLE", "PAUSE  ·  THE GOOD CHAIR",
     [("hold", 2.6)]),

    # ---------------------------------------------------------------- SCENE 1: THE CLIENT
    ("12", STUDIO, "WIDE", "Kuwolskii is already up, arm around Mr. Odeh, steering him to Kolurin's chair.",
     [("W", "My guy. Sit. Take the good chair.")]),
    ("13", STUDIO, "MCU Kolurin", "",
     [("K", "That's my chair.")]),
    ("14", STUDIO, "MS Kuwolskii", "Flat, like it's normal.",
     [("W", "One time I said that's my chair about a chair. Turned around, it had rolled into a lift. Doors closed. Went up without me. Never claimed a chair again.")]),
    ("15", STUDIO, "CU Kolurin", "Lost.",
     [("hold", 0.6), ("K", "...which floor?")]),
    ("16", STUDIO, "MCU Kuwolskii", "",
     [("W", "Hmm?")]),
    ("17", STUDIO, "WIDE", "The chair is gone anyway: Mr. Odeh is sitting in it, hands folded.",
     [("hold", 1.6)]),
    ("18", INSERT, "INSERT photo", "The photo on the desk: a small barbershop, 1974. A young barber, his father, mid-laugh, clippers in hand. A hand-painted sign above the door.",
     [("hold", 2.4)]),
    ("19", STUDIO, "MCU Mr. Odeh", "",
     [("O", "My father's shop. I took it over. People say I need a website."), ("hold", 0.7),
      ("O", "I don't want a website. I want this.")]),
    ("20", STUDIO, "TWO-SHOT over the photo", "Both stare at the photo. For one moment they look like professionals.",
     [("hold", 2.0)]),
    ("21", STUDIO, "CU Kolurin", "Quiet, for once.",
     [("K", "Who painted the sign?")]),
    ("22", STUDIO, "MCU Mr. Odeh", "",
     [("O", "He did. One afternoon. Everyone on the street knew where to go.")]),
    ("23", STUDIO, "MCU Kuwolskii", "Gently.",
     [("W", "Then that's what we build. Somewhere everyone knows to go.")]),
    ("24", STUDIO, "WIDE door", "Mr. Odeh nods, moved. He leaves. The door shuts.",
     [("hold", 2.0)]),
    ("25", STUDIO, "TWO-SHOT", "",
     [("K", "What does that mean."), ("W", "No idea. Sounded good though.")]),

    # ---------------------------------------------------------------- SCENE 2: STEPPING IN
    ("26", INSERT, "INSERT photo", "Kuwolskii draws the pause mark on the photo with a marker: two bars, a line.",
     [("hold", 1.6)]),
    ("27", STUDIO, "TWO-SHOT", "Kolurin, very official.",
     [("K", "Rules. Don't touch nothing. Don't talk to nobody. Back before the flash."),
      ("W", "What flash."), ("K", "The... flash. There's always a flash."), ("W", "Why."),
      ("K", "I dunno, it's a photo.")]),
    ("28", STUDIO, "TWO-SHOT", "They both nod. Good enough.",
     [("hold", 1.0)]),
    ("29", INSERT, "INSERT finger on the mark", "Kuwolskii presses the mark. The photo's warm, grainy colour spreads over the desk, the walls, them.",
     [("hold", 2.6)]),

    # ---------------------------------------------------------------- SCENE 3: 1974
    ("30", Y1974, "WIDE street", "1974. Soft grain, warm colour, everything frozen: a man mid-step, a bird hanging in the air. They're the only things moving.",
     [("hold", 2.8)]),
    ("31", Y1974, "LOW ANGLE the sign", "Brush strokes. Three colours. The letters aren't even.",
     [("K", "It's crooked."), ("W", "So fix it.")]),
    ("32", Y1974, "MS Kolurin", "He reaches up and pushes one end of the sign. Now it's much more crooked. They look at it.",
     [("hold", 1.6), ("K", "That's better."), ("W", "Way better.")]),
    ("33", Y1974, "INT barbershop", "The barber, frozen mid-laugh. The chair is empty. Kuwolskii looks at the chair.",
     [("hold", 1.6)]),
    ("34", Y1974, "Kolurin through the window", "",
     [("K", "Don't sit in the chair."), ("W", "I'm not gonna sit in the chair.")]),
    ("35", Y1974, "MS Kuwolskii", "He sits in the chair.",
     [("hold", 1.0),
      ("W", "One time I didn't sit down when I had the chance. A pigeon took the seat. Whole bus ride, standing, looking at this pigeon. Never again.")]),
    ("36", Y1974, "INT barbershop", "The world lurches. Unpaused. Clippers, a radio, the street. The barber finishes his laugh, sees a customer, sweeps the cape around Kuwolskii's neck.",
     [("hold", 1.4), ("B", "Cap off."), ("W", "Just a little off the top.")]),
    ("37", Y1974, "WIDE door", "Kolurin runs in to drag him out, trips on the doorstep, lands on the waiting bench between two old men, who shift over like he's a regular.",
     [("hold", 3.0)]),
    ("38", Y1974, "MONTAGE", "Quick cuts: a sweet from the jar somehow in Kolurin's hand. The barber greeting everyone who passes by name. A kid. An old man in no hurry. Nobody selling anything.",
     [("hold", 4.4)]),
    ("39", Y1974, "TWO-SHOT bench", "The old man nods at the barber.",
     [("M", "Thirty years. Never once asked my name twice."), ("K", "That's crazy.")]),
    ("40", Y1974, "EXT the sign", "The sign, hanging by one end since Kolurin \"fixed\" it, swings down and lands upright in the doorway at street level. Everyone walking past reads it and comes in. The shop fills up.",
     [("hold", 3.6)]),
    ("41", Y1974, "MS Kuwolskii in the chair", "",
     [("W", "See. Way better.")]),
    ("42", Y1974, "POV across the street", "A photographer raises a camera.",
     [("hold", 1.0), ("K", "Flash. There IS a flash. I was right. I'm never right.")]),
    ("43", Y1974, "WIDE", "They run, Kuwolskii mid-haircut, cape still on. Kolurin goes back for a second sweet. FLASH. White.",
     [("hold", 2.6)]),

    # ---------------------------------------------------------------- SCENE 4: BACK AT BASE
    ("44", INSERT, "INSERT photo", "Back on the desk. The photo has changed: the sign leans in the doorway, the shop is full, and at the edge of the frame there's a blur in a cape.",
     [("hold", 2.2)]),
    ("45", STUDIO, "TWO-SHOT", "",
     [("K", "We changed the photo."), ("W", "We improved the photo.")]),
    ("46", STUDIO, "TWO-SHOT at the computer", "They sit. Neither of them types.",
     [("hold", 1.2), ("K", "So what did we learn."), ("W", "Haircuts are free if u leave fast.|Haircuts are free if you leave fast.")]),
    ("47", STUDIO, "CU Kolurin", "Flat, playing along.",
     [("K", "Yah but ur timing has to be elite.|Yah but your timing has to be elite.")]),
    ("48", STUDIO, "MCU Kuwolskii", "Dead serious.",
     [("W", "Facts. One time I left a barber halfway. One side done. Walked around like that three weeks. People only talked to my left side.")]),
    ("49", STUDIO, "CU Kolurin", "",
     [("K", "Elite."), ("hold", 1.4)]),
    ("50", STUDIO, "WIDE door", "The door opens: Mr. Odeh, back early. Both panic. The screen is blank.",
     [("hold", 1.2), ("O", "Well?")]),
    ("51", STUDIO, "CU Kolurin", "Silence. He looks at the photo. Something actually lines up in his head.",
     [("hold", 1.3), ("K", "Ur dad never asked nobody's name twice.|Your dad never asked nobody's name twice.")]),
    ("52", STUDIO, "MCU Mr. Odeh", "He stops.",
     [("hold", 1.0)]),
    ("53", STUDIO, "MCU Kuwolskii", "Catching it.",
     [("W", "So the site don't sell nothing. It's the sign, big, his letters. And one line.")]),
    ("54", INSERT, "INSERT the screen", "Two-finger typing. Under the hand-painted sign: \"Come in. We'll know your name by the second visit.\"",
     [("hold", 3.2)]),
    ("55", STUDIO, "WIDE", "Mr. Odeh looks at it for a long time. Says nothing. Puts a hand on each of their shoulders. Leaves. The door shuts.",
     [("hold", 4.0)]),
    ("56", STUDIO, "TWO-SHOT", "",
     [("K", "How did we do that."), ("W", "It's all in the mind, bro."), ("hold", 0.6), ("K", "...yeah. Yeah, it is.")]),

    # ---------------------------------------------------------------- TAG
    ("57", STUDIO, "MCU Kolurin", "He opens his lunchbox. Empty.",
     [("hold", 0.9), ("K", "Fiddlesticks.")]),
    ("58", STUDIO, "TWO-SHOT", "Kuwolskii still has the barber's cape on. Something under his cap is clearly a different shape now.",
     [("K", "Show me the haircut."), ("W", "Hmm?"), ("hold", 0.8)]),
    ("59", INSERT, "PAUSE", "The pause button hits. PAUSED. End card.",
     [("hold", 3.0)]),
]

# Temp voices (Kokoro, free and local). Placeholders until the team's own voices.
VOICES = {
    "K": ("am_fenrir", 1.06),   # Kolurin: loud kind of stupid
    "W": ("am_echo", 0.94),     # Kuwolskii: calm kind of stupid
    "O": ("bm_daniel", 0.86),   # Mr. Odeh
    "B": ("am_onyx", 1.0),      # the barber
    "M": ("bm_lewis", 0.88),    # the old man
}
NAMES = {"K": "KOLURIN", "W": "KUWOLSKII", "O": "MR. ODEH", "B": "BARBER", "M": "OLD MAN"}
