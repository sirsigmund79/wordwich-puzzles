"""Six Bites: dated puzzles from Dec 3 2026. Each puzzle carries cut[7]; the date's weekday picks
the column, so Monday skips the most filler and Sunday none. A board is redrawn until no
reachable state at that date's difficulty can spell a slur or a crude word (clean.py).
Slurs and the like (SEVERE) are never allowed. Mild crude words are avoided for the first
MILD_TRIES redraws, then tolerated, so a stubborn theme still gets a board."""
import json, random, sys
from generate import make2
from clean import BAD, SEVERE, bad_words, level_for

THEMES = {
 '2026-12-03': ('Breakfast table', ['BACON','WAFFLE','TOAST','SYRUP','OMELET','GRITS']),
 '2026-12-04': ('Fruit bowl',      ['MANGO','LEMON','PEACH','CHERRY','BANANA','APRICOT']),
 '2026-12-05': ('Camping trip',    ['CANOE','LANTERN','COMPASS','HAMMOCK','TRAIL','TENTS']),
 '2026-12-06': ('Spice rack',      ['CUMIN','PAPRIKA','NUTMEG','GINGER','THYME','CLOVE']),
 '2026-12-07': ('At the bakery',   ['SCONE','COOKIE','BAGEL','MUFFIN','PRETZEL','DANISH']),
 '2026-12-08': ('Weather report',  ['STORM','CLOUD','THUNDER','BREEZE','DRIZZLE','SLEET']),
 '2026-12-09': ('Under the sea',   ['CORAL','WHALE','OYSTER','SHRIMP','LOBSTER','SQUID']),
 '2026-12-10': ('Band Camp',       ['PIANO','VIOLIN','GUITAR','TRUMPET','CELLO','DRUMS']),
 '2026-12-11': ('In bloom',        ['TULIP','DAISY','ORCHID','VIOLET','PEONY','LILAC']),
 '2026-12-12': ('Picnic basket',   ['GRAPES','CHEESE','NAPKIN','BLANKET','PLUMS','CIDER']),
 '2026-12-13': ('Kitchen drawer',  ['WHISK','LADLE','SPATULA','GRATER','TONGS','PEELER']),
 '2026-12-14': ('Snow day',        ['SLED','SNOWMAN','MITTEN','COCOA','IGLOO','SHOVEL']),
 '2026-12-15': ('Pizza night',     ['OLIVE','ONION','BASIL','SAUSAGE','PEPPER','ANCHOVY']),
 '2026-12-16': ('Candy jar',       ['FUDGE','TOFFEE','GUMDROP','TAFFY','CARAMEL','MINTS']),
 '2026-12-17': ('On the farm',     ['TRACTOR','PIGLET','ROOSTER','STABLE','HORSE','SHEEP']),
 # Dec 18-22 were never published.
 '2026-12-23': ('Gift wrap',       ['RIBBON','PAPER','TISSUE','BOXES','LABEL','TWINE']),
 '2026-12-24': ('Santa\'s sleigh', ['DASHER','DANCER','COMET','CUPID','VIXEN','BLITZEN']),
 '2026-12-25': ('Trim the tree',   ['TINSEL','ANGEL','LIGHTS','GARLAND','BAUBLE','STAND']),
 '2026-12-26': ('Board game night',['CHESS','DOMINO','CARDS','TOKEN','SPINNER','PUZZLE']),
 '2026-12-27': ('At the movies',   ['SEQUEL','TICKET','SCREEN','TRAILER','ACTOR','USHER']),
 '2026-12-28': ('Soup\'s on',      ['CHILI','CHOWDER','RAMEN','BISQUE','GUMBO','BROTH']),
 '2026-12-29': ('Knitting circle', ['NEEDLE','SCARF','SHAWL','SWEATER','PATTERN','WOOL']),
 '2026-12-30': ('On the slopes',   ['SKIER','GONDOLA','HELMET','GOGGLES','POWDER','LODGE']),
 '2026-12-31': ('New Year\'s Eve',  ['BUBBLY','GLITTER','SPARKLE','DANCING','PARTY','TOAST']),
 '2027-01-01': ('Resolutions',     ['BUDGET','WORKOUT','JOURNAL','HABIT','SLEEP','GOALS']),
 '2027-01-02': ('Coffee shop',     ['LATTE','MOCHA','BARISTA','DECAF','FILTER','GRINDER']),
 '2027-01-03': ('Outer space',     ['PLANET','ORBIT','GALAXY','NEBULA','METEOR','SATURN']),
 '2027-01-04': ('Desk job',        ['STAPLER','PENCIL','FOLDER','PRINTER','MEMO','ERASER']),
 '2027-01-05': ('Pasta night',     ['PENNE','RAVIOLI','LASAGNA','ORZO','ROTINI','GNOCCHI']),
 '2027-01-06': ('Pet shop',        ['KITTEN','PUPPY','GERBIL','TURTLE','BUNNY','FERRET']),
 '2027-01-07': ('Toolbox',         ['HAMMER','WRENCH','PLIERS','DRILL','CLAMP','NAILS']),
}

MILD_TRIES = 40

prev = {}
for y in sorted({d[:4] for d in THEMES}):
    try: prev.update(json.load(open(f'{y}.json'))['days'])
    except FileNotFoundError: pass
out = {}
for d, (theme, words) in THEMES.items():
    p = prev.get(d)
    if p: p['theme'] = theme
    tries = 0
    while not p or sorted(p['words']) != sorted(words) or bad_words(p, level_for(d), BAD if tries <= MILD_TRIES else SEVERE):
        tries += 1
        if tries > 300: sys.exit(f'no clean board for {theme}')
        p = make2(theme, words, random.Random(f'{d}-{tries}')); p and p.pop('info')
    print(d, theme, 'kept' if not tries else f'redrawn x{tries}', file=sys.stderr)
    out[d] = p
for y in sorted({d[:4] for d in out}):
    json.dump({'days': {d: p for d, p in out.items() if d[:4] == y}}, open(f'{y}.json', 'w'), separators=(',', ':'))
