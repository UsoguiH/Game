"""Sound for a launch film: the approved click on everything that moves, a few small sounds, music cut on its bars.
Import it from the film's score.py (see that file for a full example):

    from soundkit import Kit
    k = Kit(seconds=34.8)
    k.clicks([(0.43, 'Tap "Pay"')], 'tap'); k.clicks([...], 'cut'); k.clicks([...], 'word'); k.clicks([...], 'key')
    k.put('chime', 3.1, -9, 'Paid')
    k.music('minimal-tech.flac', bpm=110.045, zero=1.036, first=0.45, plan=[(-1, 8, 5), (8, 14, 4)])
    k.save('score.wav')            # prints loudness; MIXER=<folder> also writes stems for mixer.py

All times are seconds in the finished film. Nothing here is synthesised: every sound is a recording."""
import json, os, subprocess, tempfile
import numpy as np, soundfile as sf
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SOUNDS = next((p for p in (os.path.join(HERE, '..', 'sounds'), os.path.join(HERE, 'sounds')) if os.path.isdir(p)), None)
TRACKS = {'music': ['Music', ''], 'click': ['Click', '5. Click.mp3 (brightened, plus the snap of 6.mp3)'], 'type': ['Typing & counting', '6.mp3'], 'chime': ['Soft chime', '2.mp3'],
          'chirp': ['Digital sparkle', '3.mp3'], 'gear': ['Clock gears', '7. Gears.mp3'], 'hit': ['Deep hit', 'Deep impact, Mixkit']}
# click levels: taps by the on-screen hand loudest, then cuts and landings, then words and cards, then typed letters
LEVEL = {'tap': 0, 'cut': -2, 'word': -3.5, 'key': -4.5}

def decode(path, a=0, d=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, 'f4').reshape(-1, 2).T.astype(float).copy()

def lufs(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(o.rsplit('I:', 1)[1].split()[0])

class Kit:
    def __init__(self, seconds, sounds=None):
        self.dir = sounds or SOUNDS; self.N = round(SR * seconds); self.events = []; self.smp = {}; self.mark = {}
        self.stem = {k: np.zeros((2, self.N)) for k in TRACKS}; self.tracks = {k: list(v) for k, v in TRACKS.items()}
        for f in sorted(os.listdir(os.path.join(self.dir, 'ready'))):
            if f.endswith('.wav'): self.add(f[:-4], sf.read(os.path.join(self.dir, 'ready', f), always_2d=True)[0].T)

    def add(self, name, x, title=None, source=''):
        """Register a sample (2 x n array at 48 kHz). Give a title to put it on a track of its own."""
        x = np.repeat(x, 2, 0) if x.shape[0] == 1 else x; self.smp[name] = x
        e = np.sqrt((x[:, :x.shape[1] // 48 * 48].reshape(2, -1, 48) ** 2).mean((0, 2))); self.mark[name] = int(np.argmax(e > e.max() * .2)) / 1000  # where it is heard, so that point lands on the frame
        if title: self.tracks[name] = [title, source]; self.stem[name] = np.zeros((2, self.N))

    def put(self, track, at, db, label, smp=None, pan=0.):
        smp = smp or track; x = self.smp[smp]; t = at - self.mark[smp]; i = int(t * SR); x = x[:, max(0, -i):]; i = max(0, i); x = x[:, :max(0, self.N - i)]
        g = 10 ** (db / 20); p = (pan + 1) * np.pi / 4; s = self.stem[track]
        s[0, i:i + x.shape[1]] += x[0] * g * np.cos(p) * 1.414; s[1, i:i + x.shape[1]] += x[1] * g * np.sin(p) * 1.414
        self.events.append(dict(track=track, smp=smp, t=round(float(t), 4), at=round(float(at), 4), dur=round(self.smp[smp].shape[1] / SR, 3), db=db, pan=pan, label=label))

    def hear(self, path, start, level=.072):
        """Listen to the song first (as `song` will play it), so that `over` can set each effect by how loud it is against the music at its own moment."""
        x = decode(os.path.join(self.dir, path), start)[:, :self.N]; self.bed = np.zeros((2, self.N)); self.bed[:, :x.shape[1]] = x * level / np.sqrt((x ** 2).mean()); self.room = []

    def over(self, name, at, db, label, smp=None, pan=0., room=0):
        """Place a sound `db` louder (or softer) than the music around it, measured the way an ear weighs pitch. room: how long the music steps back for it, in seconds."""
        a = lambda y: 10 * np.log10(np.max([(self.ear(y[:, j:j + 4800]) ** 2).mean() for j in range(0, max(1, y.shape[1] - 4799), 2400)] or [0]) + 1e-12)
        i = int(max(0, at - .3) * SR); m = 10 * np.log10((self.ear(self.bed[:, i:i + int(.9 * SR)]) ** 2).mean() + 1e-12); m = max(m, self.floor())
        g = m + db - a(self.smp[smp or name][:, :int(.8 * SR)]); g = min(g, 20 * np.log10(.45 / abs(self.smp[smp or name]).max()))   # never so loud that the limiter squeezes the song
        self.put(name, at, round(float(g), 1), label, smp, pan)
        if room: self.room.append((at, room))

    @staticmethod
    def ear(y):
        f = np.fft.rfftfreq(y.shape[1], 1 / SR) ** 2; w = 1.26 * 12194 ** 2 * f ** 2 / ((f + 20.6 ** 2) * np.sqrt((f + 107.7 ** 2) * (f + 737.9 ** 2)) * (f + 12194 ** 2)); return np.fft.irfft(np.fft.rfft(y) * w, y.shape[1])

    def floor(self):
        if not hasattr(self, '_floor'): self._floor = 10 * np.log10((self.ear(self.bed) ** 2).mean()) - 5   # in the song's own pauses an effect is not turned down with it
        return self._floor

    def clicks(self, moments, kind, smp=None, gap=.055):
        """moments: [(seconds, label)], kind: tap | cut | word | key. Add the loudest kind first: a click closer than `gap` seconds to one already placed is dropped.
        smp: names of the samples to take in turn (default: the one called 'click')."""
        db = LEVEL[kind]
        for i, (t, l) in enumerate(moments):
            if any(e['track'] == 'click' and abs(e['at'] - t) < gap for e in self.events): continue
            self.put('click', t, db, l, smp=smp[i % len(smp)] if smp else None, pan=0. if kind in ('tap', 'cut') else (-.2, .2)[i % 2])

    def music(self, path, bpm, zero, first, plan, title='', level=.072, fade=1.6, lead=.02):
        """Cut a track on its own bar lines, at its own speed. zero: the track's first downbeat (s). first: where beat 0 falls in the film (s).
        plan: [(film bar from, film bar to, bar of the track to start at)], bars of 4 beats. Call after all clicks: the music dips under each one."""
        path = path if os.path.exists(path) else os.path.join(self.dir, path); src = decode(path); N = self.N; bar = 240 / bpm; X = int(.012 * SR); mus = np.zeros((2, N))
        for a, b, s in plan:
            i0, i1 = int((first + a * bar - lead) * SR), int((first + b * bar - lead) * SR) + X; j = int((zero + s * bar - lead) * SR)
            if j < 0: i0 -= j; j = 0
            x = src[:, j:j + i1 - i0].copy(); n = x.shape[1]
            if n < 2 * X: raise SystemExit(f'music plan: bar {s} is past the end of the track')
            if n < i1 - i0 - X and (first + b * bar) < N / SR: print(f'! music plan ({a},{b},{s}): the track ends {(i1 - i0 - n) / SR:.1f} s too early, there will be silence')
            w = np.ones(n); w[:X] = np.linspace(0, 1, X); w[-X:] *= np.linspace(1, 0, X); x *= w
            if i0 < 0: x = x[:, -i0:]; i0 = 0
            x = x[:, :max(0, N - i0)]; mus[:, i0:i0 + x.shape[1]] += x
        self._bed(mus, title or os.path.basename(path), level, fade, .5)

    def song(self, path, start, end=None, title='', level=.072, fade=.25, duck=.35):
        """Play a track whole from its second `start`, fading out just before the film's second `end`. For songs with a voice: nothing is cut, and it dips less under the clicks."""
        path = path if os.path.exists(path) else os.path.join(self.dir, path); src = decode(path, max(0, start)); N = self.N; mus = np.zeros((2, N)); i = max(0, int(-start * SR)); x = src[:, :N - i]; mus[:, i:i + x.shape[1]] = x
        n = int(.004 * SR); mus[:, i:i + n] *= np.linspace(0, 1, n); mus[:, int((end or N / SR) * SR):] = 0; self._bed(mus, title or os.path.basename(path), level, fade, duck, end)

    def _bed(self, mus, title, level, fade, duck, end=None):
        N = self.N; E = min(N, int((end or N / SR) * SR)); mus *= level / np.sqrt((mus[:, :E] ** 2).mean())
        for e in self.events:
            if e['track'] == 'click':
                i = max(0, int((e['at'] - .008) * SR)); m = min(N - i, int(.13 * SR))
                if m > 0: mus[:, i:i + m] *= 1 - (duck + .15 if e['db'] == 0 else duck) * np.interp(np.arange(m) / m, [0, .06, .5, 1], [0, 1, 1, 0])
        for t in sorted({round(e['at'], 2) for e in self.events if e['track'] in ('hit', 'boom')}):   # a deep sound gets room: the music steps back for half a second
            i = max(0, int((t - .02) * SR)); m = min(N - i, int(.55 * SR)); mus[:, i:i + m] *= 1 - .42 * np.interp(np.arange(m) / m, [0, .05, .4, 1], [0, 1, 1, 0])
        for t, d in getattr(self, 'room', []):
            i = max(0, int((t - .02) * SR)); m = min(N - i, int(d * SR)); mus[:, i:i + m] *= 1 - .4 * np.interp(np.arange(m) / m, [0, .05, .5, 1], [0, 1, 1, 0])
        n = int(fade * SR); mus[:, E - n:E] *= np.linspace(1, 0, n) ** 1.3; self.stem['music'] = mus; self.tracks['music'][1] = title

    def save(self, out, loud=-15.):
        mix = sum(self.stem.values()); n = int(.3 * SR); mix[:, -n:] *= np.linspace(1, 0, n)
        with tempfile.TemporaryDirectory() as d:
            tmp = os.path.join(d, 'mix.wav'); sf.write(tmp, mix.T, SR, subtype='FLOAT'); g = loud - lufs(tmp)
            for _ in range(2):
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.84:attack=1:release=40:level=0,aresample={SR}', '-c:a', 'pcm_s16le', out], check=True); g += loud - lufs(out)
        print(f'{self.N / SR:.2f} s, {lufs(out):.1f} LUFS, {sum(e["track"] == "click" for e in self.events)} clicks, {len(self.events)} sounds')
        D = os.environ.get('MIXER')
        if D:
            os.makedirs(D, exist_ok=True); used = [k for k in self.tracks if k == 'music' or any(e['track'] == k for e in self.events)]
            for k in {e['smp'] for e in self.events}: sf.write(f'{D}/smp-{k}.wav', self.smp[k].T, SR)
            for k in used: sf.write(f'{D}/stem-{k}.wav', self.stem[k].T, SR, subtype='FLOAT')
            json.dump(dict(gain=g, tracks={k: self.tracks[k] + [0] for k in used}, events=sorted(self.events, key=lambda e: e['t']), dur=self.N / SR), open(f'{D}/mix.json', 'w'), indent=1)
