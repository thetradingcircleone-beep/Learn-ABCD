"""Character lock text: the single source of truth for how each character looks.

Paste these blocks UNCHANGED into every image / video prompt. Changing even one
word between shots is the most common cause of a character drifting.
"""

STYLE = ('Premium 3D animated preschool TV series style, soft rounded shapes, toy-like glossy materials, '
         'soft global illumination, gentle rim light, vibrant saturated colours, shallow depth of field, '
         'smooth natural cartoon motion with squash and stretch, 16:9 widescreen, 1920x1080')

NEGATIVE = ('different character design, redesigned face, changed clothing, changed colours, extra limbs, extra '
            'fingers, missing limbs, fused characters, distorted face, melting features, asymmetrical eyes, '
            'realistic human skin, scary, dark, horror, text, watermark, logo, subtitles, blurry, flicker, '
            'morphing, sudden camera cuts')

LOCK = {
    'elly': ('ELLY: a baby elephant, soft grey with a slight blue tint, chubby round body, very large rounded '
             'ears with pink insides, big glossy dark-brown eyes with white sparkle highlights and small '
             'lashes, rosy pink cheeks, short curled trunk with soft wrinkle rings, white toenails, thin tail; '
             'wears a cone-shaped party cap with yellow and orange diagonal stripes, a curled tip, and a light-blue '
             'ruffled brim'),
    'rio': ('RIO: a little boy about 4 years old, fluffy messy auburn-brown hair, big round brown eyes, rosy '
            'cheeks, open red zip hoodie with white drawstrings, plain white T-shirt, blue jeans rolled up at the '
            'ankles, red high-top sneakers with a white star and white laces, blue backpack with green trim'),
    'mia': ('MIA: a little girl about 4 years old, long wavy auburn-brown hair with side-swept bangs, pink '
            'headband with a big pink bow on her left side, big round brown eyes, rosy cheeks, pink short-sleeve '
            'shirt with a small white flower at the collar, purple overall dress with two yellow buttons and a '
            'white daisy on the bib pocket, white ankle socks, pink high-top sneakers with a white star'),
    'leo': ('LEO: a baby lion cub, golden-orange fur, cream muzzle, cheeks and chest, a fluffy reddish-brown '
            'tuft of mane on top of his head, big round amber-brown eyes, small brown triangular nose, white '
            'whiskers, rounded ears, big soft paws, tail with a reddish-brown tuft'),
    'gigi': ('GIGI: a baby giraffe, buttery yellow fur with soft rounded light-brown spots, long neck, two short '
             'ossicones with fuzzy brown tips, big glossy dark-brown eyes with long lashes, rosy cheeks, cream '
             'muzzle, short brown mane along the back of the neck, small brown hooves, thin tail with a brown '
             'tuft'),
}

REFERENCE_FILE = {
    'elly': 'assets/elly.png', 'rio': 'assets/rio.png', 'mia': 'assets/mia.png', 'leo': 'assets/leo.png',
    'gigi': 'production3d/refs/gigi_turnaround.png  (create it first: see CHARACTERS.md > Gigi)',
}
