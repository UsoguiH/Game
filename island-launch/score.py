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
QUIET = 3   # "Meet" has three soft clicks, then no clicks until here
kit.clicks([(s(f), l) for f, l in ((95.3, 'The letters drop in'), (116.6, '"Meet" snaps together'), (133, 'The last dots'))], 'word')
# No clicks while the site types itself and is read (14-17 s): the effects below carry those moments
OFF = {99, 104, 109, 114.6, 122, 124, 129, 133, 151, 154, 168, 173, 178, 184, 254.5, 278, 288, 306, 313, 1026, 1040, 1054, 1064, 1070, 1138, 1145, 1155, 1171}
WORD = [w for w in WORD if w[0] not in OFF]
for L, kind in ((BIG, 'tap'), (CUT, 'cut'), (WORD, 'word')): kit.clicks([(s(f), l) for f, l in L if s(f) >= QUIET], kind, gap=.4)   # never a burst: at least 0.4 s between two clicks, the important one stays
def tuned(name, n):
    """The same recording played n semitones higher or lower, so that it is in tune with the song at that moment."""
    k = f'{name}{n:+d}'
    if k not in kit.smp: x = kit.smp[name]; r = 2 ** (n / 12); t = np.arange(int(x.shape[1] / r)) * r; kit.add(k, np.stack([np.interp(t, np.arange(x.shape[1]), c) for c in x]))
    return k
NEW = dict(boom=['Soft boom', '4.mp3, from its hit on'], twinkle=['Twinkle', '3.mp3, its tail'], thump=['Deep drum', 'Mixkit 563'], drum=['Hand drum', 'Mixkit 562'], tom=['Dry drum', 'Mixkit 558'], punch=['Double drum', 'Mixkit 555'], crash=['Drum and cymbal', 'Mixkit 566'],
           roll=['Drum roll', 'Mixkit 566'], epic=['Film impact', 'Mixkit 2901'], wood=['Wood knock', 'Mixkit 2182'], pop=['Hard pop', 'Mixkit 2364'], bubble=['Bubble pop', 'Mixkit 2925'], popup=['Message pop', 'Mixkit 2357'], coins=['Coins', 'Mixkit 1993'], bell=['Desk bell', 'Mixkit 931'],
           win=['Winning chimes', 'Mixkit 2015'], party=['Fireworks', 'Mixkit 2994'], cheer=['Party cheer', 'Mixkit 531'], applause=['Applause', 'Mixkit 476'], crowd=['Big crowd', 'Mixkit 462'], stadium=['Stadium and whistle', 'Mixkit 610'], paper=['Paper slide', 'Mixkit 1530'],
           page=['Page turn', 'Mixkit 1104'], cards=['Card deck', 'Mixkit 3175'], slice=['Paper flick', 'Mixkit 2384'], sparkle=['Sparkle', 'Mixkit 871'], glitter=['Glitter', 'Mixkit 867'])
for k, v in NEW.items(): kit.tracks[k] = v; kit.stem[k] = np.zeros((2, kit.N))
kit.mark['roll'] = kit.smp['roll'].shape[1] / 48000   # a roll ends on its frame
for k in ('cheer', 'applause', 'crowd', 'stadium'): kit.mark[k] = .08
SONG = dict(path='song.flac', start=2.315); kit.hear(**SONG)
# (sound, semitones up, frame, dB over the music at that moment, what it goes with, seconds the music steps back)
FX = [('drum', 0, 116.6, 1, '"Meet" snaps together', 0), ('crash', 0, 158, 2, 'The logo', .4), ('chime', -1, 186, -2, 'Logo is whole', 0),
      ('drum', 2, 246, 3, 'Cut: team', 0), ('drum', 0, 316, 3, 'Cut: blue room', 0), ('tom', 0, 367, 0, '"All in"', 0), ('tom', 3, 391, 0, '"one glance"', 0), ('drum', 2, 438, 3, 'Cut: mouse', 0), ('tom', 0, 475, 0, '"Windows"', 0),
      ('thump', 0, 545, 4, 'Cut: desk', .4), ('page', 0, 560, -3, 'The book on the desk', 0), ('pop', 0, 577, 4, 'Bloub appears', 0), ('chirp', 3, 577, -3, 'Bloub appears', 0), ('bubble', 0, 593, 0, 'Tile turns', 0), ('bubble', 2, 609, 0, 'Tile turns', 0), ('bubble', 4, 626, 1, 'Tile turns', 0), ('bubble', 7, 642, 1, 'Tile turns', 0),
      ('popup', 0, 654, 3, '"Hi"', 0), ('chime', 6, 654, -2, '"Hi"', 0), ('tom', 0, 689, 1, '"Bloub"', 0), ('slice', 0, 749, -1, 'Chat moves up', 0), ('popup', 3, 826.5, 3, 'Sam answers', 0), ('popup', 5, 876, 3, 'The link arrives', 0), ('drum', 0, 915.5, 3, 'Tap the link', 0), ('chime', 1, 915.5, -1, 'Tap the link', 0),
      ('crash', 0, 938, 4, 'The site', .5), ('glitter', 0, 980, 0, 'The site breaks into squares', 0), ('roll', 0, 1080.5, 0, 'Reading the project, building up', 0), ('crash', 2, 1080.5, 4, 'Bloub is done', .5), ('chime', 1, 1080.5, -1, 'Bloub is done', 0),
      ('popup', 0, 1110, 2, '"On it."', 0), ('bubble', 2, 1135, 2, 'First agent joins', 0), ('bubble', 6, 1167, 2, 'Second agent joins', 0), ('thump', 0, 1240, 4, 'Cut: the screen', .4), ('pop', 0, 1276, 1, 'Count', 0), ('pop', 3, 1300, 1, 'Count', 0), ('pop', 5, 1315, 2, 'Count', 0),
      ('punch', 0, 1337, 1, '"Let\u2019s"', 0), ('wood', 0, 1402, 2, 'The pin', 0), ('hit', 0, 1441, None, 'Tabs start', 0), ('crash', 0, 1441, 5, 'Tabs start', .5), ('drum', 0, 1468, 3, 'Agents', 0), ('drum', 2, 1505, 3, 'Timer', 0), ('bell', 0, 1509, 0, 'Timer', 0), ('drum', 0, 1532, 3, 'Calendar', 0), ('page', 0, 1536, 0, 'Calendar page', 0),
      ('drum', 2, 1560, 3, 'Usage', 0), ('drum', 4, 1578, 3, 'Bitcoin', 0), ('coins', 0, 1580, 1, 'Bitcoin', 0), ('wood', 3, 1598, 3, 'Tabs pinned', 0), ('tom', 0, 1621, 0, 'Word', 0),
      ('thump', 2, 1682, 4, 'Your island is ready', .5), ('win', 0, 1685, 1, 'Your island is ready', 0), ('party', 0, 1689, 3, 'Confetti', 0), ('cheer', 0, 1686, 1, 'Your island is ready', 1.2),
      ('drum', 0, 1752, 3, 'The list', 0), ('bubble', -3, 1789, 2, 'Tab', 0), ('bubble', -1, 1817, 2, 'Tab', 0), ('bubble', 1, 1844, 2, 'Tab', 0), ('bubble', 3, 1864, 2, 'Tab', 0), ('bubble', 6, 1883, 3, 'Tab', 0), ('bubble', 8, 1901, 3, 'Tab', 0),
      ('crash', 0, 1920, 5, 'The team', .5), ('boom', 5, 1920, -2, 'The team', 0), ('drum', 2, 1945, 2, 'The team', 0), ('drum', 0, 1988, 3, 'The map of agents', 0), ('sparkle', 0, 2009, 0, 'Lines light up', 0),
      ('thump', 0, 2071, 5, 'The island opens', .5), ('hit', 0, 2071, None, 'The island opens', 0), ('win', 2, 2073, 0, 'The island opens', 0), ('drum', 0, 2131, 3, 'Cut: at work', 0), ('paper', 0, 2175, 0, 'Card slides in', 0), ('chime', -1, 2175, -2, 'Card: today', 0), ('paper', 2, 2216, 0, 'Card slides in', 0), ('chime', 1, 2216, -2, 'Card: tokens', 0),
      ('paper', 4, 2257, 0, 'Card slides in', 0), ('bell', 3, 2259, 0, 'Card: needs you', 0), ('thump', 2, 2298, 3, 'Cards fan out', 0), ('cards', 0, 2301, 2, 'Cards fan out', 0), ('slice', 2, 2370, 0, 'Card lifts', 0),
      ('popup', 0, 2379, 3, 'Ask', 0), ('boom', -4, 2379, -2, 'Ask', 0), ('punch', 0, 2446, 2, '"chart"', 0), ('sparkle', 0, 2458, -1, 'The spark', 0),
      ('crash', 0, 2478, 5, 'Live tabs', .5), ('drum', 0, 2502, 3, 'Bitcoin tab', 0), ('coins', 2, 2504, 1, 'Bitcoin tab', 0), ('drum', 2, 2524, 2, 'Live tab', 0), ('drum', 0, 2542, 2, 'Live tab', 0), ('drum', 2, 2561, 3, 'World clock', 0), ('gear', 0, 2566, 0, 'The clock ticks', 0), ('gear', 0, 2575, 0, 'The clock ticks', 0),
      ('drum', 4, 2584, 3, 'Match day', 0), ('stadium', 0, 2584, 3, 'Match day', 1.0), ('drum', 0, 2612, 2, 'Live tab', 0), ('drum', 2, 2629, 2, 'Live tab', 0), ('drum', 4, 2643, 2, 'Live tab', 0),
      ('hit', 0, 2656, None, 'The mural', 0), ('crash', 0, 2656, 5, 'The mural', .6), ('chime', 6, 2656, -1, 'The mural', 0), ('applause', 0, 2696, 2, 'Congratulations', 1.8), ('crowd', 0, 2698, -2, 'Congratulations', 0), ('win', 0, 2699, 0, 'Congratulations', 0),
      ('thump', 0, 2779, 4, '"Start shipping"', .4), ('pop', 0, 2797, 1, 'Tile becomes a dot', 0), ('pop', 3, 2818, 1, 'Tile becomes a dot', 0), ('pop', 5, 2836, 1, 'Tile becomes a dot', 0), ('drum', 0, 2846, 3, '"in ways"', 0), ('boom', -1, 2846, -3, 'The ring', 0), ('drum', 2, 2898, 3, '"never thought possible"', 0),
      ('roll', 0, 2978, 1, 'Building up to the name', 0), ('hit', 0, 2978, None, 'Island', 0), ('epic', 0, 2978, 5, 'Island', .8), ('crash', 0, 2978, 4, 'Island', 0), ('chime', -1, 2990, -1, 'Island', 0), ('sparkle', 0, 3017, -1, 'The address', 0)]
HIT = {1441: -11, 2071: -14, 2656: -10, 2978: -9}
for i, (name, n, f, db, l, room) in enumerate(FX):
    if name == 'hit': put(name, s(f), HIT[f], l)
    else: kit.over(name, s(f), db, l, tuned(name, n) if n else name, pan=(-.25, .25)[i % 2] if name in ('tom', 'bubble', 'pop', 'paper', 'slice', 'gear', 'page') else 0., room=room)
# The song plays straight through, once: its first beat is the film's first frame (its count-in of sharp ticks is skipped), and it stops as the address appears
kit.song(SONG['path'], start=SONG['start'], end=s(3017) + .22, title='Song from the uploaded recording', duck=.12)
kit.save(sys.argv[1] if len(sys.argv) > 1 else 'score.wav', loud=-14.8)
