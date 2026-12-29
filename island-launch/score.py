#!/usr/bin/env python3
"""Soundtrack of this film. python3 score.py score.wav   (needs numpy, scipy, soundfile, ffmpeg)
Every time is a frame number of the picture (the same numbers as in js/*.js), so a sound lands on what is seen."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, 'tools')]
from soundkit import Kit
Z = 77 / 60; s = lambda f: (f - 1) / 60 - Z   # Z: the second of the recording where the film starts
kit = Kit(3018 / 60, os.path.join(HERE, 'sounds-video')); put = kit.put   # cut from the reference recording by tools/cutsounds.py
BIG = [(915.5, 'Tap the link'), (1441, 'First tab lands'), (1682, 'Ready card'), (2478, 'Live tabs start'), (2656, 'The mural'), (2978, 'Island')]
CUT = [(158, 'Logo starts'), (246, 'Cut: team'), (316, 'Cut: blue room'), (438, 'Cut: mouse'), (545, 'Cut: desk'), (577, 'Bloub'), (654, '"Hi,"'), (749, 'Chat moves up'), (826.5, 'Sam answers'), (876, 'Cut: the link'), (938, 'Cut: the site'), (1011, 'Cut: analyzing'), (1080.5, 'Bloub is back'), (1110, '"On it."'), (1240, 'Cut: the screen'), (1337, '"Let’s"'), (1468, 'Agents'), (1505, 'Timer'), (1532, 'Calendar'), (1560, 'Usage'), (1578, 'Bitcoin'), (1598, 'Tabs pinned'), (1752, 'Overview'), (1789, 'Servers'), (1817, 'Tasks'), (1844, 'Calendar'), (1864, 'Network'), (1883, 'Battery'), (1898, 'Clipboard'), (1909, 'Focus'), (1920, 'Cut: the wall'), (1945, 'Cut: wide'), (1988, 'Cut: agents map'), (2071, 'Cut: the island opens'), (2131, 'Cut: Sam’s PC'), (2175, 'Card: today'), (2216, 'Card: tokens'), (2257, 'Card: needs you'), (2298, 'Cards slide'), (2379, 'Cut: ask'), (2446, 'Cut: "chart"')]
CUT += [(f, 'Live tab') for f in (2502, 2524, 2542, 2561, 2572, 2584, 2595, 2602, 2612, 2622, 2629, 2637, 2646)] + [(2698, 'Congratulations'), (2779, '"Start shipping"'), (2846, '"in"'), (2898, '"never thought possible"'), (3017, 'The address')]
W = {'Letter lands': (95.3, 99, 104, 109, 114.6, 116.6, 122, 124, 129, 133, 151, 154), 'Letter of the name': (168, 173, 178, 184), 'The address': (193,), 'Dot': (254.5, 265, 278, 288, 294, 301, 306, 313, 325, 329, 342, 356, 366, 376, 424, 443, 454, 461, 532, 538), 'Word': (367, 383, 391, 465, 475, 581, 686, 689, 770, 776, 788, 1127, 1138, 1145, 1155, 1171, 1181, 1194, 1351, 1373, 1382, 1603, 1613, 1621, 1625, 1631, 2394, 2411, 2852, 2876), 'Tile turns': (589, 597, 605, 615, 626, 640),
     'Ring dot': (1026, 1040, 1054, 1064, 1070, 2858, 2866, 2882, 2905, 2918, 2944, 2960, 2972), 'Agent joins': (1135, 1167, 1260), 'Count': (1276, 1300, 1315), 'Pin': (1402,), 'Dot of three': (1447, 1452, 1457), 'Confetti': (1689, 1697, 1704, 1711, 1717, 1724, 1735, 1745), 'Label': (1995, 2000, 2009, 2015, 2021, 2027, 2050, 2057, 2064), 'Card fans out': (2284, 2290), 'Card lifts': (2370,), 'Number turns': (2486, 2493), 'Tile becomes a dot': (2797, 2802, 2818, 2828, 2836, 2842), 'Ring grows': (2984, 2990, 2996, 3007), 'Row passes': (1799, 1829, 1853)}
WORD = sorted((f, l) for l, fs in W.items() for f in fs)
# Where the recording's own click can be heard cleanly, that very click plays at its own time; the other moments take clicks from the same recording
OWN = [(4.270, 'word', 'Cut: team'), (49.496, 'word', 'Ring dot'), (15.441, 'cut', 'Tap on the site'), (15.780, 'key', 'Type'), (15.878, 'key', 'Type'), (15.944, 'key', 'Type'), (16.016, 'key', 'Type'), (16.147, 'word', 'Type'), (16.237, 'word', 'Type'), (16.327, 'word', 'Squares spread'), (16.435, 'word', 'Squares spread'), (16.614, 'word', 'Squares spread'),
       (19.699, 'word', 'Word'), (19.977, 'cut', 'Click'), (20.102, 'cut', 'Click'), (20.990, 'word', 'Agent joins'), (21.493, 'word', 'Count'), (21.753, 'word', 'Count'), (21.838, 'word', 'Count'), (21.928, 'word', 'Count'), (39.426, 'cut', 'Card lifts')]
for t, kind, l in OWN: kit.clicks([(t - Z, l)], kind, [f'c{round(t * 1000):05d}'])
RUN = [(1022.8, 1081), (2609, 2674)]   # their counters run here, whole
out = lambda L: [(f, l) for f, l in L if not any(a < f < b for a, b in RUN)]
for L, kind, smp in ((BIG, 'tap', ('c19977', 'c39426')), (CUT, 'cut', ('c15441', 'c20102', 'c19699', 'c19977')), ([w for w in WORD if 'ot' not in w[1] and w[1] != 'Confetti'], 'word', ('c16147', 'c21493', 'c16614', 'c20990', 'c16327', 'c21838')),
                     (WORD, 'word', ('c17137', 'c17638', 'c17059', 'c17331', 'c17804', 'c17267')), ([(f, 'Type on the site') for f in (941,)], 'key', ('c15878',)), ([(1507 + k * 9, 'Timer tick') for k in range(3)], 'key', ('c17137', 'c17638'))): kit.clicks([(s(f), l) for f, l in out(L)], kind, smp)
# Their effects, at their own times (seconds of the recording; the film starts at Z)
kit.tracks['fx'] = ['Effects', 'the reference recording']; kit.stem['fx'] = kit.stem['click'] * 0
for n, t, db, l in [('logo', 3.27, 4, 'Logo'), ('swell-1', 10.55, 8, 'Swell'), ('count-1', 17.03, 11, 'Analyzing counter'), ('open', 24.205, 6, 'Tabs open'), ('air', 24.5, 4, 'Air under the tabs'), ('ready', 28.18, 9, 'Your island is ready'), ('burst', 29.06, 6, 'Agents'), ('swell-2', 34.55, 5, 'The island opens'), ('count-2', 42.72, 6, 'Live tabs'), ('tail', 44.56, 9, 'The mural')]:
    kit.mark[n] = 0; put('fx', t - Z, db, l, n)
# The beat enters with "Hi", steps back while it reads the project, comes back fuller on the tabs, and ends soft on the name
kit.music(os.path.join(HERE, 'sounds', 'minimal-tech.flac'), bpm=110.045, zero=1.036, first=2.14 - Z, plan=[(-1, 4, 3), (4, 7, 8), (7, 8, 25), (8, 10, 12), (10, 18, 16), (18, 21, 20), (21, 23, 25)], title='Minimal Tech, Elijah Studio')
kit.save(sys.argv[1] if len(sys.argv) > 1 else 'score.wav')
