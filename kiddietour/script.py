"""Episode script: "Rio and Mia Learn A to Z | ABC Alphabet Adventure for Kids!"

The script is a flat list of steps. build_timeline.py turns it into timed
audio + visual events.

Step forms:
    ("seg", kind, data)          start a new visual segment
    ("say", who, text, gap)      who: "rio" | "mia" | "both"; gap = silence after (s)
    ("act", name)                instant visual/sfx cue at the current time
    ("wait", seconds)            silence
"""

TITLE = "Rio and Mia Learn A to Z"
SUBTITLE = "ABC Alphabet Adventure for Kids!"
CHANNEL = "KiddieTour"

# letter, word, art, animation, fun line (Rio)
# art: ("svg", twemoji codepoint) or ("draw", name)
LETTERS = [
    ("A", "Apple", ("svg", "1f34e"), "shine", "Crunchy and yummy!"),
    ("B", "Ball", ("draw", "ball"), "bounce", "Bounce, bounce, bounce!"),
    ("C", "Cat", ("svg", "1f431"), "wiggle", "Meow! Meow!"),
    ("D", "Dog", ("svg", "1f436"), "wiggle", "Woof! Woof!"),
    ("E", "Elephant", ("svg", "1f418"), "float", "It has a long trunk!"),
    ("F", "Fish", ("svg", "1f420"), "swim", "Swish, swish! It swims!"),
    ("G", "Giraffe", ("svg", "1f992"), "float", "Such a long neck!"),
    ("H", "House", ("svg", "1f3e0"), "shine", "A cosy little home!"),
    ("I", "Ice Cream", ("svg", "1f366"), "wiggle", "Cold and yummy!"),
    ("J", "Juice", ("draw", "juice"), "shine", "Sip, sip! So fresh!"),
    ("K", "Kite", ("svg", "1fa81"), "fly", "Up, up in the sky!"),
    ("L", "Lion", ("svg", "1f981"), "wiggle", "A little roar! Rawr!"),
    ("M", "Monkey", ("svg", "1f412"), "swing", "Ooh ooh, ah ah!"),
    ("N", "Nest", ("svg", "1faba"), "float", "Little eggs inside!"),
    ("O", "Orange", ("svg", "1f34a"), "shine", "Round and juicy!"),
    ("P", "Penguin", ("svg", "1f427"), "waddle", "Waddle, waddle!"),
    ("Q", "Queen", ("svg", "1f478"), "shine", "She wears a shiny crown!"),
    ("R", "Rabbit", ("svg", "1f407"), "hop", "Hop, hop, hop!"),
    ("S", "Sun", ("svg", "1f31e"), "spin", "Bright and warm!"),
    ("T", "Tiger", ("svg", "1f42f"), "wiggle", "Orange with stripes!"),
    ("U", "Umbrella", ("svg", "2614"), "rain", "Drip, drop, rain!"),
    ("V", "Van", ("svg", "1f690"), "drive", "Beep beep! Vroom!"),
    ("W", "Watermelon", ("svg", "1f349"), "shine", "Sweet and juicy!"),
    ("X", "Xylophone", ("draw", "xylophone"), "wiggle", "Ding, ding, ding!"),
    ("Y", "Yo-Yo", ("svg", "1fa80"), "yoyo", "Up and down!"),
    ("Z", "Zebra", ("svg", "1f993"), "hop", "Black and white stripes!"),
]

YOUR_TURN = [
    ("mia", "Your turn! Say {w}!"),
    ("rio", "Can you say {w}?"),
    ("mia", "Now you try! {w}!"),
    ("rio", "Say it with us! {w}!"),
]
PRAISE = ["Great job!", "Well done!", "Super!", "Yay! Awesome!", "Brilliant!", "Fantastic!"]

REPEAT_PAUSE = 3.0  # silent time for children to repeat the word


def steps():
    s = []
    # ---------------- Title card ----------------
    s += [("seg", "title", {}), ("act", "chime"), ("wait", 4.5)]

    # ---------------- Introduction ----------------
    s += [
        ("seg", "intro", {}),
        ("act", "enter"),
        ("wait", 1.6),
        ("say", "rio", "Hello, little friends!", 0.4),
        ("say", "mia", "Welcome to KiddieTour!", 0.4),
        ("say", "rio", "Are you ready for an amazing alphabet adventure?", 0.4),
        ("say", "mia", "Let's learn all 26 letters together!", 0.5),
        ("act", "jump"),
        ("say", "both", "A, B, C, D... Let's go!", 1.0),
    ]

    # ---------------- A to Z ----------------
    for i, (L, word, art, anim, fun) in enumerate(LETTERS):
        who_turn, turn_line = YOUR_TURN[i % len(YOUR_TURN)]
        s += [
            ("seg", "letter", {"i": i}),
            ("act", "whoosh"),
            ("wait", 0.5),
            ("act", "letter_in"),
            ("wait", 0.9),
            ("say", "rio", f"{L}!", 0.5),
            ("act", "object_in"),
            ("wait", 0.8),
            ("say", "mia", f"{L} for {word}!", 0.4),
            ("say", "rio", fun, 0.5),
            ("act", "jump"),
            ("say", "both", f"{L}! {L} for {word}!", 0.5),
            ("act", "your_turn"),
            ("say", who_turn, turn_line.format(w=word), REPEAT_PAUSE),
            ("act", "praise"),
            ("say", "mia" if who_turn == "rio" else "rio", PRAISE[i % len(PRAISE)], 0.9),
        ]

    # ---------------- Revision game ----------------
    s += [
        ("seg", "review", {}),
        ("act", "blocks_in"),
        ("wait", 1.5),
        ("say", "rio", "Wow! We learned so many letters!", 0.4),
        ("say", "mia", "Let's remember them together!", 0.6),
    ]
    for L, *_ in LETTERS:
        s += [("act", f"hl:{L}"), ("say", "both", f"{L}!", 0.35)]
    s += [
        ("act", "hl:none"),
        ("wait", 0.6),
        ("act", "hl:ABC"),
        ("say", "rio", "Can you say A, B, C?", REPEAT_PAUSE),
        ("act", "praise"),
        ("say", "mia", "Amazing! Keep going!", 0.6),
    ]
    for L, *_ in LETTERS[3:]:
        s += [("act", f"hl:{L}"), ("say", "both", f"{L}!", 0.3)]
    s += [
        ("act", "hl:all"),
        ("act", "jump"),
        ("act", "fanfare"),
        ("say", "both", "We learned the whole alphabet, A to Z!", 1.0),
    ]

    # ---------------- Happy ending ----------------
    s += [
        ("seg", "ending", {}),
        ("act", "fanfare"),
        ("wait", 1.2),
        ("say", "rio", "You did an amazing job, little friends!", 0.4),
        ("say", "mia", "Now you know all 26 letters!", 0.4),
        ("say", "rio", "Keep practising every day!", 0.4),
        ("act", "subscribe"),
        ("say", "mia", "Don't forget to subscribe to KiddieTour!", 0.6),
        ("act", "wave"),
        ("say", "both", "Bye-bye! See you on our next adventure!", 3.5),
    ]
    return s
