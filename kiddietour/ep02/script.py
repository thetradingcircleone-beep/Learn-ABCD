"""KiddieTour Episode 2 - Elly's Colourful Adventure: the script as data.

Beat kinds
  ("L", who, text[, tts])  spoken line (who: elly rio mia leo gigi all)
  ("W", secs)              hold
  ("Q", secs)              answer pause for the viewer (countdown on screen)
  ("E", name, *args)       visual event at the current time
  ("S", sfx)               sound effect at the current time
"""

CAST = ['elly', 'rio', 'mia', 'leo', 'gigi']
NAMES = {'elly': 'Elly', 'rio': 'Rio', 'mia': 'Mia', 'leo': 'Leo', 'gigi': 'Gigi', 'all': 'Everyone'}

COL = {'red': '#e3262e', 'blue': '#2f7de1', 'yellow': '#ffc81a', 'green': '#36b23a'}


def colour_scene(cname, items, lines_a, count_obj, spell_who, spell_text, ask_who):
    b = [("E", "arrive"), ("S", "whoosh"), ("W", 2.2)]
    for it in items:
        b += [("E", "pop", it), ("S", "pop"), ("W", 0.7)]
    b += [("W", 0.6)]
    b += lines_a
    b += [("W", 0.6), ("L", ask_who[1], f"Let's count the {count_obj}!"),
          ("E", "count", 1), ("S", "ding"), ("L", "all", "One!"), ("W", 0.3),
          ("E", "count", 2), ("S", "ding"), ("L", "all", "Two!"), ("W", 0.3),
          ("E", "count", 3), ("S", "ding"), ("L", "all", "Three!"), ("W", 0.4),
          ("L", ask_who[1], f"Three {cname} {count_obj}!"), ("W", 0.8),
          ("E", "spell", cname), ("L", spell_who, spell_text), ("W", 0.8),
          ("L", ask_who[0], f"Can you say {cname}?"), ("Q", 2.8),
          ("E", "word", cname), ("S", "sparkle"), ("L", "all", cname.upper() + "!", cname + "!"),
          ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"), ("W", 2.4),
          ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]
    return b


SCENES = [
    dict(id='intro', bg='intro', beats=[
        ("E", "logo_in"), ("S", "logo"), ("W", 5.5), ("E", "logo_out"), ("W", 0.6),
        ("E", "enter", "elly"), ("S", "trumpet"), ("W", 2.6),
        ("L", "elly", "Hello, little explorers!"),
        ("L", "elly", "Are you ready for a colourful adventure?"), ("W", 0.6),
        ("E", "enter", "rio"), ("S", "boing"), ("W", 1.4), ("L", "rio", "Hi! I'm Rio!"),
        ("E", "enter", "mia"), ("S", "boing"), ("W", 1.4), ("L", "mia", "Hello! I'm Mia!"),
        ("E", "enter", "leo"), ("S", "roar"), ("W", 1.6), ("L", "leo", "I'm Leo! Roar!"),
        ("E", "enter", "gigi"), ("S", "boing"), ("W", 1.4), ("L", "gigi", "And I'm Gigi! Hee hee!"),
        ("W", 0.4), ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"),
        ("L", "all", "Yaaaaay!", "Yaaay!"), ("W", 1.6),
        ("L", "elly", "Today, we are going to learn about colours!"),
        ("L", "mia", "Colours are everywhere!"),
        ("L", "leo", "I love colours!"), ("W", 0.6),
        ("E", "title"), ("S", "chime"), ("W", 5.0),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),

    dict(id='rainbow', bg='meadow', beats=[
        ("W", 1.5), ("E", "rainbow"), ("S", "magic"), ("W", 3.5),
        ("E", "point", "elly"), ("S", "trumpet"),
        ("L", "elly", "Wow! Look at that beautiful rainbow!"),
        ("L", "gigi", "Ooh! It's so pretty!"),
        ("L", "leo", "It has so many colours!"),
        ("L", "mia", "Let's discover all the colours!"),
        ("L", "rio", "Come on, friends! Let's go!"), ("W", 0.3),
        ("E", "run"), ("S", "whoosh"), ("W", 2.0),
        ("L", "all", "Let's go! Let's go!"), ("W", 4.5),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),

    dict(id='red', bg='red', beats=colour_scene(
        'red', ['apple', 'balloon', 'flower', 'car'],
        [("L", "elly", "Wow! Look, friends! So many things!"),
         ("E", "touch", "elly"), ("S", "boing"), ("W", 1.2),
         ("E", "word", "red"), ("S", "sparkle"),
         ("L", "elly", "Red! Red! This is RED!", "Red! Red! This is red!"), ("W", 0.6),
         ("E", "jump", "leo"), ("S", "roar"),
         ("L", "leo", "Red like an apple! Yum!"),
         ("L", "mia", "Look! A pretty red flower!"),
         ("E", "car_go"), ("S", "vroom"),
         ("L", "rio", "And a red toy car! Vroom, vroom!"), ("W", 1.0)],
        'balloons', 'gigi', "R, E, D. Red!", ('elly', 'mia'))),

    dict(id='blue', bg='ocean', beats=colour_scene(
        'blue', ['fish', 'butterfly', 'cloud', 'ball'],
        [("E", "word", "blue"), ("S", "sparkle"),
         ("L", "mia", "Look! Everything is BLUE!", "Look! Everything is blue!"), ("W", 0.6),
         ("E", "splash", "elly"), ("S", "splash"),
         ("L", "elly", "Splish! Splash! Hee hee!"), ("W", 0.6),
         ("L", "rio", "Blue like the ocean!"),
         ("E", "fish_jump"), ("S", "splash"),
         ("L", "gigi", "Blue fish! Swish, swish!"),
         ("L", "leo", "And a blue butterfly! Flutter, flutter!"),
         ("L", "mia", "Blue clouds, and a blue ball, too!"), ("W", 1.0)],
        'fish', 'rio', "B, L, U, E. Blue!", ('mia', 'gigi'))),

    dict(id='yellow', bg='yellow', beats=colour_scene(
        'yellow', ['sunflower', 'star', 'banana', 'balloon'],
        [("E", "jump", "gigi"), ("S", "boing"), ("E", "point", "gigi"),
         ("L", "gigi", "Yellow like the sunshine!"),
         ("E", "word", "yellow"), ("S", "sparkle"),
         ("L", "elly", "Yay! YELLOW!", "Yay! Yellow!"), ("S", "trumpet"), ("W", 1.0),
         ("L", "leo", "A yummy yellow banana!"),
         ("L", "mia", "And bright, twinkly yellow stars!"), ("S", "sparkle"),
         ("L", "rio", "Big yellow sunflowers, too!"), ("W", 1.0)],
        'stars', 'mia', "Y, E, L, L, O, W. Yellow!", ('rio', 'leo'))),

    dict(id='green', bg='forest', beats=colour_scene(
        'green', ['tree', 'leaf', 'frog', 'grass'],
        [("S", "birds"), ("E", "hops", "leo"), ("S", "boing"),
         ("L", "leo", "Wheee! Soft green grass!"), ("W", 0.5),
         ("E", "word", "green"), ("S", "sparkle"),
         ("L", "elly", "Green! Green! Green!"),
         ("L", "mia", "Green like the trees!"),
         ("E", "frog_hop"), ("S", "ribbit"),
         ("L", "rio", "Look! A little green frog! Ribbit, ribbit!"),
         ("L", "gigi", "And green leaves falling down!"), ("S", "birds"), ("W", 1.0)],
        'frogs', 'leo', "G, R, E, E, N. Green!", ('elly', 'rio'))),

    dict(id='game', bg='quiz', beats=[
        ("W", 1.0), ("L", "rio", "Now, let's play a colour game!"), ("S", "chime"),
        ("E", "cards"), ("S", "pop"), ("W", 1.5),
        ("L", "mia", "Look at these four things!"), ("W", 0.8),
        ("L", "rio", "Can you find something RED?", "Can you find something red?"),
        ("Q", 3.0), ("E", "answer", "apple"), ("S", "ding"),
        ("L", "mia", "That's right! The apple is RED!", "That's right! The apple is red!"),
        ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"), ("W", 2.2),
        ("E", "shuffle"), ("S", "whoosh"), ("W", 1.4),
        ("L", "mia", "Can you find something BLUE?", "Can you find something blue?"),
        ("Q", 3.0), ("E", "answer", "fish"), ("S", "ding"),
        ("L", "elly", "Yes! The fish is BLUE!", "Yes! The fish is blue!"),
        ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"), ("W", 2.2),
        ("E", "shuffle"), ("S", "whoosh"), ("W", 1.4),
        ("L", "leo", "Can you find something YELLOW?", "Can you find something yellow?"),
        ("Q", 3.0), ("E", "answer", "sun"), ("S", "ding"),
        ("L", "gigi", "Hooray! The sun is YELLOW!", "Hooray! The sun is yellow!"),
        ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"), ("W", 2.2),
        ("E", "shuffle"), ("S", "whoosh"), ("W", 1.4),
        ("L", "gigi", "Can you find something GREEN?", "Can you find something green?"),
        ("Q", 3.0), ("E", "answer", "frog"), ("S", "ding"),
        ("L", "rio", "Great job! The frog is GREEN!", "Great job! The frog is green!"),
        ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"), ("W", 2.0),
        ("L", "elly", "You are a colour superstar!"), ("E", "stars"), ("S", "sparkle"), ("W", 2.5),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),

    dict(id='rhyme', bg='stage', beats=[
        ("W", 1.0), ("E", "dance"), ("L", "elly", "It's rhyme time! Let's say a colour rhyme!"), ("S", "chime"), ("W", 0.8),
        ("E", "rhyme", "red"), ("L", "leo", "Red is an apple, crunchy and sweet!"), ("W", 0.6),
        ("E", "rhyme", "blue"), ("L", "mia", "Blue is the ocean, splashing my feet!"), ("W", 0.6),
        ("E", "rhyme", "yellow"), ("L", "gigi", "Yellow is the sunshine, warm and bright!"), ("W", 0.6),
        ("E", "rhyme", "green"), ("L", "rio", "Green is the grass, so soft and light!"), ("W", 0.6),
        ("E", "rhyme", "all"), ("S", "sparkle"), ("L", "all", "Colours, colours, everywhere!"), ("W", 1.0),
        ("L", "elly", "Now you say it with us!"), ("W", 0.6),
        ("E", "rhyme", "red"), ("L", "all", "Red is an apple, crunchy and sweet!"), ("W", 1.4),
        ("E", "rhyme", "blue"), ("L", "all", "Blue is the ocean, splashing my feet!"), ("W", 1.4),
        ("E", "rhyme", "yellow"), ("L", "all", "Yellow is the sunshine, warm and bright!"), ("W", 1.4),
        ("E", "rhyme", "green"), ("L", "all", "Green is the grass, so soft and light!"), ("W", 1.4),
        ("E", "rhyme", "all"), ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"),
        ("L", "all", "Colours, colours, everywhere!"), ("W", 2.0),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),

    dict(id='finale', bg='finale', beats=[
        ("W", 1.0), ("E", "rainbow"), ("S", "magic"), ("W", 2.5), ("E", "dance"),
        ("L", "elly", "We learned so many beautiful colours today!"), ("W", 0.5),
        ("E", "recap", "red"), ("L", "leo", "Red!"), ("W", 0.5),
        ("E", "recap", "blue"), ("L", "mia", "Blue!"), ("W", 0.5),
        ("E", "recap", "yellow"), ("L", "gigi", "Yellow!"), ("W", 0.5),
        ("E", "recap", "green"), ("L", "rio", "Green!"), ("W", 1.0),
        ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"),
        ("E", "fun"), ("L", "all", "Learning is FUN!", "Learning is fun!"), ("W", 2.5),
        ("L", "mia", "Thank you for playing with us!"),
        ("L", "elly", "See you next time, little explorers!"), ("S", "trumpet"),
        ("E", "wave"), ("L", "all", "Bye-bye!", "Bye bye!"), ("W", 0.8),
        ("E", "logo_end"), ("S", "logo"), ("E", "confetti"), ("W", 8.0)]),
]
