#!/usr/bin/env python3
"""Soundtrack of this film. python3 score.py score.wav   (needs numpy, scipy, soundfile, ffmpeg)
Every time is a frame number of the picture (the same numbers as in js/*.js), so a sound lands on what is seen."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, 'tools')]
import soundkit; from soundkit import Kit
soundkit.LEVEL.update(tap=-14, cut=-14, word=-14, key=-14.5)   # quiet clicks, close to each other in level
Z = 77 / 60; s = lambda f: (f - 1) / 60 - Z   # the film starts on frame 78 of the recording
kit = Kit(3018 / 60); put = kit.put
BIG = [(915.5, 'Tap the link'), (1441, 'First tab lands'), (1682, 'Ready card'), (2478, 'Live tabs start'), (2656, 'The mural'), (2978, 'Island')]
CUT = [(158, 'Logo starts'), (246, 'Cut: team'), (316, 'Cut: blue room'), (438, 'Cut: mouse'), (545, 'Cut: desk'), (577, 'Bloub'), (654, '"Hi,"'), (749, 'Chat moves up'), (826.5, 'Sam answers'), (876, 'Cut: the link'), (938, 'Cut: the site'), (1011, 'Cut: analyzing'), (1080.5, 'Bloub is back'), (1110, '"On it."'), (1240, 'Cut: the screen'), (1337, '"Let’s"'), (1468, 'Agents'), (1505, 'Timer'), (1532, 'Calendar'), (1560, 'Usage'), (1578, 'Bitcoin'), (1598, 'Tabs pinned'), (1752, 'Overview'), (1789, 'Servers'), (1817, 'Tasks'), (1844, 'Calendar'), (1864, 'Network'), (1883, 'Battery'), (1898, 'Clipboard'), (1909, 'Focus'), (1920, 'Cut: the wall'), (1945, 'Cut: wide'), (1988, 'Cut: agents map'), (2071, 'Cut: the island opens'), (2131, 'Cut: Sam’s PC'), (2175, 'Card: today'), (2216, 'Card: tokens'), (2257, 'Card: needs you'), (2298, 'Cards slide'), (2379, 'Cut: ask'), (2446, 'Cut: "chart"')]
CUT += [(f, 'Live tab') for f in (2502, 2524, 2542, 2561, 2572, 2584, 2595, 2602, 2612, 2622, 2629, 2637, 2646)] + [(2698, 'Congratulations'), (2779, '"Start shipping"'), (2846, '"in"'), (2898, '"never thought possible"'), (3017, 'The address')]
W = {'Letter lands': (95.3, 99, 104, 109, 114.6, 116.6, 122, 124, 129, 133, 151, 154), 'Letter of the name': (168, 173, 178, 184), 'The address': (193,), 'Dot': (254.5, 265, 278, 288, 294, 301, 306, 313, 325, 329, 342, 356, 366, 376, 424, 443, 454, 461, 532, 538), 'Word': (367, 383, 391, 465, 475, 581, 686, 689, 770, 776, 788, 1127, 1138, 1145, 1155, 1171, 1181, 1194, 1351, 1373, 1382, 1603, 1613, 1621, 1625, 1631, 2394, 2411, 2852, 2876), 'Tile turns': (589, 597, 605, 615, 626, 640),
     'Ring dot': (1026, 1040, 1054, 1064, 1070, 2858, 2866, 2882, 2905, 2918, 2944, 2960, 2972), 'Agent joins': (1135, 1167, 1260), 'Count': (1276, 1300, 1315), 'Pin': (1402,), 'Dot of three': (1447, 1452, 1457), 'Confetti': (1689, 1697, 1704, 1711, 1717, 1724, 1735, 1745), 'Label': (1995, 2000, 2009, 2015, 2021, 2027, 2050, 2057, 2064), 'Card fans out': (2284, 2290), 'Card lifts': (2370,), 'Number turns': (2486, 2493), 'Tile becomes a dot': (2797, 2802, 2818, 2828, 2836, 2842), 'Ring grows': (2984, 2990, 2996, 3007), 'Row passes': (1799, 1829, 1853)}
WORD = sorted((f, l) for l, fs in W.items() for f in fs)
KEYS = [(f, 'Type on the site') for f in (941, 946, 951, 956, 961, 966, 971, 976)] + [(980 + k * 4.5, 'Squares spread') for k in range(7)]
QUIET = 3   # "Meet" has three soft clicks, then the song starts on the logo and plays alone until here
for f, l in ((95.3, 'The letters drop in'), (116.6, '"Meet" snaps together'), (133, 'The last dots')): put('click', s(f), -19, l)   # softer than the rest: nothing plays under them
# No clicks while the site types itself and is read (14-17 s): the effects below carry those moments
OFF = {99, 104, 109, 114.6, 122, 124, 129, 133, 151, 154, 168, 173, 178, 184, 254.5, 278, 288, 306, 313, 1026, 1040, 1054, 1064, 1070, 1138, 1145, 1155, 1171}
WORD = [w for w in WORD if w[0] not in OFF]
for L, kind in ((BIG, 'tap'), (CUT, 'cut'), (WORD, 'word')): kit.clicks([(s(f), l) for f, l in L if s(f) >= QUIET], kind, gap=.4)   # never a burst: at least 0.4 s between two clicks, the important one stays
put('gear', s(1516), -11, 'Timer tick')
def tuned(name, n):
    """The same recording played n semitones higher or lower, so that it is in tune with the song at that moment."""
    k = f'{name}{n:+d}'
    if k not in kit.smp: x = kit.smp[name]; r = 2 ** (n / 12); t = np.arange(int(x.shape[1] / r)) * r; kit.add(k, np.stack([np.interp(t, np.arange(x.shape[1]), c) for c in x]))
    return k
for k, v in dict(boom=['Soft boom', '4.mp3, from its hit on'], twinkle=['Twinkle', '3.mp3, its tail']).items(): kit.tracks[k] = v; kit.stem[k] = kit.stem['hit'] * 0
FX = [('hit', 0, 116, -16, '"Meet" snaps together'), ('boom', 3, 158, -17, 'The logo'), ('chime', -1, 186, -11, 'Logo is whole'), ('twinkle', 0, 254, -18, 'Dots between the words'),
      ('boom', -2, 545, -16, 'The desk'), ('chirp', 3, 577, -13, 'Bloub appears'), ('chime', 6, 654, -15, '"Hi"'), ('chime', 1, 915.5, -10, 'Tap the link'),
      ('chirp', -2, 980, -14, 'The site breaks into squares'), ('twinkle', -2, 1018, -19, 'Bloub reads the project'), ('chime', 1, 1080.5, -10, 'Bloub is done'), ('twinkle', -3, 1110, -17, '"On it."'),
      ('boom', 3, 1337, -17, '"Let\u2019s"'), ('hit', 0, 1441, -11, 'Tabs start'), ('chime', 6, 1441, -12, 'Tabs start'), ('chime', 6, 1685, -7, 'Your island is ready'), ('twinkle', 3, 1697, -13, 'Confetti'),
      ('chirp', -3, 1752, -16, 'Agents at work'), ('boom', 5, 1920, -14, 'The wall'), ('chirp', -2, 2071, -11, 'The island opens'), ('hit', 0, 2071, -14, 'The island opens'),
      ('chime', -1, 2175, -12, 'Card: today'), ('chime', 1, 2216, -12, 'Card: tokens'), ('chime', 6, 2257, -11, 'Card: needs you'), ('boom', -4, 2379, -14, 'Ask'), ('twinkle', -1, 2478, -14, 'Live tabs'),
      ('hit', 0, 2656, -10, 'The mural'), ('chime', 6, 2656, -10, 'The mural'), ('chime', 6, 2699, -9, 'Congratulations'), ('chirp', -4, 2701, -13, 'Congratulations'), ('boom', -4, 2846, -17, 'The ring'),
      ('hit', 0, 2978, -9, 'Island'), ('chime', 1, 2990, -9, 'Island'), ('twinkle', -1, 3017, -18, 'The address')]
for name, n, f, db, l in FX:
    if s(f) >= QUIET: put(name, s(f), db, l, tuned(name, n) if n else name)
# The song plays whole, never cut: its beat enters on the logo, its break falls on the cut to "ask", and it stops as the address appears
kit.song('song.flac', start=2.33 - s(158), end=s(3017) + .22, title='Song from the uploaded recording', duck=.12, enter=1.326)   # its count-in is all sharp ticks, so it is first heard on its beat, once
kit.save(sys.argv[1] if len(sys.argv) > 1 else 'score.wav', loud=-15.8)
