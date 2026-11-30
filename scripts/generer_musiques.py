import math
import os
import random
import struct
import wave

SR = 22050
random.seed(7)
OUT = os.path.join(os.path.dirname(__file__), "..", "musiques")


def mfreq(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tone(buf, start, f, dur, shape="sine", vol=0.1, attack=0.01, release=0.08, vib=0.0, vib_hz=5.0):
    n = int(dur * SR)
    i0 = int(start * SR)
    phase = 0.0
    for i in range(n):
        t = i / SR
        fe = f * (1 + vib * math.sin(2 * math.pi * vib_hz * t)) if vib else f
        phase += 2 * math.pi * fe / SR
        p = (phase / (2 * math.pi)) % 1.0
        if shape == "sine":
            s = math.sin(phase)
        elif shape == "square":
            s = 1.0 if p < 0.5 else -1.0
        elif shape == "saw":
            s = 2 * p - 1
        else:
            s = 2 / math.pi * math.asin(math.sin(phase))
        a = t / attack if attack > 0 else 1.0
        r = (dur - t) / release if release > 0 else 1.0
        e = min(1.0, a, r)
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += s * max(e, 0.0) * vol


def kick(buf, start, vol=0.5):
    n = int(0.18 * SR)
    i0 = int(start * SR)
    for i in range(n):
        t = i / SR
        ph = 2 * math.pi * (40 * t + (90 / 30) * (1 - math.exp(-t * 30)))
        e = math.exp(-t * 18)
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += math.sin(ph) * e * vol


def snare(buf, start, vol=0.3):
    n = int(0.2 * SR)
    i0 = int(start * SR)
    for i in range(n):
        t = i / SR
        e = math.exp(-t * 20)
        x = random.uniform(-1, 1) * 0.7 + math.sin(2 * math.pi * 190 * t) * 0.4
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += x * e * vol


def hat(buf, start, vol=0.08):
    n = int(0.06 * SR)
    i0 = int(start * SR)
    prev = 0.0
    for i in range(n):
        t = i / SR
        x = random.uniform(-1, 1)
        e = math.exp(-t * 60)
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += (x - prev) * e * vol
        prev = x


def make_buf(dur):
    return [0.0] * int(dur * SR)


def save(name, buf, dur):
    peak = max(abs(x) for x in buf) or 1.0
    fade = int(0.05 * SR)
    frames = bytearray()
    for i, x in enumerate(buf):
        g = 0.85 / peak
        if i < fade:
            g *= i / fade
        if i > len(buf) - fade:
            g *= (len(buf) - i) / fade
        v = max(-1.0, min(1.0, x * g))
        frames += struct.pack("<h", int(v * 32767))
    path = os.path.join(OUT, name)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    print(name, round(dur, 1), "s")


def play_seq(buf, seq, t0, unit, scale=None, shape="sine", vol=0.1, release=0.08, vib=0.0, octave=0):
    t = t0
    for item in seq:
        if isinstance(item, tuple):
            note, d = item
        else:
            note, d = item, 1
        if note is not None:
            m = scale[note % len(scale)] + 12 * (note // len(scale)) if scale else note
            tone(buf, t, mfreq(m + octave), d * unit * 0.95, shape=shape, vol=vol, release=release, vib=vib)
        t += d * unit


def nuit_etoilee():
    dur = 16.0
    buf = make_buf(dur)
    chords = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]
    for c, chord in enumerate(chords):
        start = c * 4.0
        for m in chord:
            tone(buf, start, mfreq(m), 4.2, shape="sine", vol=0.09, attack=1.2, release=1.5)
            tone(buf, start, mfreq(m) * 1.004, 4.2, shape="sine", vol=0.05, attack=1.5, release=1.5)
        arp = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[1] + 24]
        for k in range(16):
            tone(buf, start + k * 0.25, mfreq(arp[k % 4]), 0.5, shape="sine", vol=0.12, release=0.4)
    save("nuit_etoilee.wav", buf, dur)


def chiptune_hero():
    bpm = 140
    beat = 60 / bpm
    e = beat / 2
    bars = 8
    dur = bars * 4 * beat
    buf = make_buf(dur)
    bass_roots = [45, 41, 48, 43]
    for b in range(bars):
        root = bass_roots[b % 4]
        for k in range(8):
            tone(buf, b * 4 * beat + k * e, mfreq(root), e * 0.9, shape="square", vol=0.1, release=0.03)
        kick(buf, b * 4 * beat + 0 * beat, 0.5)
        kick(buf, b * 4 * beat + 2 * beat, 0.45)
        snare(buf, b * 4 * beat + 1 * beat, 0.25)
        snare(buf, b * 4 * beat + 3 * beat, 0.25)
        for k in range(8):
            hat(buf, b * 4 * beat + k * e, 0.07)
    scale = [69, 72, 74, 76, 79, 81]
    mel = [(0, 1), (2, 1), (3, 1), (4, 2), (3, 1), (2, 1), (1, 1), (None, 1),
           (2, 1), (3, 1), (4, 1), (5, 2), (4, 2), (3, 1), (2, 1), (1, 1), (None, 1)]
    play_seq(buf, mel, 0, e, scale=scale, shape="square", vol=0.11, release=0.04)
    save("chiptune_hero.wav", buf, dur)


def pluie_dete():
    bpm = 75
    beat = 60 / bpm
    bars = 8
    dur = bars * 4 * beat
    buf = make_buf(dur)
    chords = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    for c, chord in enumerate(chords):
        start = c * 2 * 4 * beat
        for m in chord:
            tone(buf, start, mfreq(m), 2 * 4 * beat, shape="triangle", vol=0.07, attack=0.6, release=1.2)
        tone(buf, start + beat, mfreq(chord[2] + 12), 1.2, shape="sine", vol=0.12, vib=0.008, release=0.5)
        tone(buf, start + 3 * beat, mfreq(chord[3] + 12), 1.0, shape="sine", vol=0.11, vib=0.008, release=0.5)
        kick(buf, start, 0.4)
        kick(buf, start + 2.5 * beat, 0.32)
        snare(buf, start + 2 * beat, 0.18)
        for k in range(8):
            swing = 0.12 if k % 2 else 0.0
            hat(buf, start + k * beat / 2 + swing, 0.05)
    for _ in range(int(dur * 40)):
        j = random.randrange(len(buf))
        buf[j] += random.uniform(-1, 1) * 0.05
    save("pluie_dete.wav", buf, dur)


def turbo_synth():
    bpm = 160
    beat = 60 / bpm
    s16 = beat / 4
    bars = 8
    dur = bars * 4 * beat
    buf = make_buf(dur)
    roots = [57, 53, 48, 55]
    for b in range(bars):
        start = b * 4 * beat
        root = roots[b % 4]
        pattern = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 4, 3, 2, 1, 0, 2]
        for k, d in enumerate(pattern):
            m = root + 12 + d
            tone(buf, start + k * s16, mfreq(m), s16 * 0.9, shape="saw", vol=0.08, release=0.03)
        for k in range(4):
            tone(buf, start + k * beat, mfreq(root - 12), beat * 0.9, shape="saw", vol=0.11, release=0.04)
        for k in range(4):
            kick(buf, start + k * beat, 0.45)
        for k in range(2):
            hat(buf, start + k * beat + beat / 2, 0.09)
        snare(buf, start + 1 * beat, 0.22)
        snare(buf, start + 3 * beat, 0.22)
    save("turbo_synth.wav", buf, dur)


def bass808(buf, start, f, dur=0.7, vol=0.32):
    n = int(dur * SR)
    i0 = int(start * SR)
    phase = 0.0
    for i in range(n):
        t = i / SR
        fe = f + f * 2 * math.exp(-t * 30)
        phase += 2 * math.pi * fe / SR
        e = math.exp(-t * 4)
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += math.sin(phase) * e * vol


def pluck(buf, start, f, dur=0.4, vol=0.15):
    n = int(dur * SR)
    i0 = int(start * SR)
    for i in range(n):
        t = i / SR
        s = math.sin(2 * math.pi * f * t) + 0.4 * math.sin(4 * math.pi * f * t)
        e = math.exp(-t * 7)
        a = min(1.0, t / 0.005)
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += s * e * a * vol


def strings(buf, start, f, dur, vol=0.06):
    tone(buf, start, f, dur, shape="saw", vol=vol, attack=0.6, release=0.8)
    tone(buf, start, f * 1.005, dur, shape="saw", vol=vol * 0.6, attack=0.8, release=0.8)


def beat_urbain():
    bpm = 140
    beat = 60 / bpm
    e = beat / 2
    bars = 16
    dur = bars * 4 * beat
    buf = make_buf(dur)
    roots = [33, 29, 36, 31]
    scale = [69, 72, 74, 76, 79, 81]
    mel = [(4, 2), (3, 1), (2, 1), (3, 2), (2, 2), (None, 2),
           (1, 1), (2, 1), (3, 1), (4, 1), (5, 2), (4, 2), (None, 2)]
    for b in range(bars):
        start = b * 4 * beat
        root = roots[b % 4]
        if b % 2 == 0:
            bass808(buf, start, mfreq(root), 1.1)
            bass808(buf, start + 1.75 * beat, mfreq(root), 0.6)
        else:
            bass808(buf, start, mfreq(root), 0.9)
            bass808(buf, start + 2.5 * beat, mfreq(root), 0.9)
        snare(buf, start + 2 * beat, 0.3)
        for k in range(8):
            hat(buf, start + k * e, 0.06)
        if b % 4 == 3:
            for k in range(4):
                hat(buf, start + 3 * beat + k * beat / 4, 0.05)
    play_seq(buf, mel, 4 * 4 * beat, e, scale=scale, shape="sine", vol=0.09, release=0.05)
    save("beat_urbain.wav", buf, dur)


def valse_lumiere():
    bpm = 90
    beat = 60 / bpm
    bars = 16
    dur = bars * 3 * beat
    buf = make_buf(dur)
    prog = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    mel = [(76, 2), (74, 1), (72, 3), (79, 2), (76, 1), (74, 3),
           (72, 2), (69, 1), (72, 3), (74, 2), (72, 1), (67, 3),
           (72, 2), (76, 1), (79, 3), (76, 2), (74, 1), (72, 3),
           (74, 2), (71, 1), (67, 3), (69, 2), (72, 1), (74, 3)]
    mt = 0.0
    for note, d in mel:
        tone(buf, mt, mfreq(note), d * beat * 0.95, shape="triangle", vol=0.13, attack=0.01, release=0.15)
        mt += d * beat
    for b in range(bars):
        start = b * 3 * beat
        chord = prog[b % 4]
        pluck(buf, start, mfreq(chord[0] - 12), 0.5, 0.18)
        for k in (1, 2):
            for m in chord:
                pluck(buf, start + k * beat, mfreq(m), 0.35, 0.07)
    save("valse_lumiere.wav", buf, dur)


def marche_des_heros():
    bpm = 100
    beat = 60 / bpm
    bars = 16
    dur = bars * 4 * beat
    buf = make_buf(dur)
    chords = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]
    scale = [62, 65, 67, 69, 72, 74, 77]
    mel = [(0, 2), (2, 1), (3, 1), (4, 2), (3, 2), (2, 4),
           (4, 2), (5, 1), (6, 1), (7, 2), (6, 2), (4, 4)]
    for b in range(bars):
        start = b * 4 * beat
        chord = chords[(b // 2) % 4]
        if b < 12:
            for m in chord:
                strings(buf, start, mfreq(m), 2 * beat * 2, 0.05 + b * 0.002)
        kick(buf, start + 0 * beat, 0.5)
        kick(buf, start + 2 * beat, 0.45)
        snare(buf, start + 1 * beat, 0.2 + b * 0.01)
        snare(buf, start + 3 * beat, 0.2 + b * 0.01)
        if b % 4 == 3:
            for k in range(8):
                snare(buf, start + 3 * beat + k * beat / 8, 0.05 + k * 0.02)
    for t0 in (4, 10):
        play_seq(buf, mel, t0 * 4 * beat, beat / 2, scale=scale, shape="saw", vol=0.06, release=0.1)
        play_seq(buf, mel, t0 * 4 * beat, beat / 2, scale=scale, shape="sine", vol=0.07, release=0.1)
    save("marche_des_heros.wav", buf, dur)


def neon_disco():
    bpm = 118
    beat = 60 / bpm
    e = beat / 2
    bars = 16
    dur = bars * 4 * beat
    buf = make_buf(dur)
    roots = [45, 45, 41, 43]
    stab = [[57, 60, 64], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    bass_pat = [(0, 1), (None, 1), (12, 1), (0, 1), (None, 1), (7, 1), (0, 1), (10, 1)]
    for b in range(bars):
        start = b * 4 * beat
        root = roots[b % 4]
        for k in range(4):
            kick(buf, start + k * beat, 0.45)
        for k in range(4):
            hat(buf, start + k * beat + beat / 2, 0.09)
        for note, d in bass_pat:
            if note is not None:
                tone(buf, start, mfreq(root + note), d * e * 0.9, shape="saw", vol=0.12, release=0.03)
            start += d * e
        for m in stab[b % 4]:
            tone(buf, b * 4 * beat + 1.5 * beat, mfreq(m + 12), 0.15, shape="saw", vol=0.06, release=0.05)
            tone(buf, b * 4 * beat + 3.5 * beat, mfreq(m + 12), 0.15, shape="saw", vol=0.06, release=0.05)
    save("neon_disco.wav", buf, dur)


def add_pads(buf, start, bars, beat, chord, vol=0.07, shape="sine", attack=0.8, release=1.0):
    dur = bars * 4 * beat
    for m in chord:
        tone(buf, start, mfreq(m), dur, shape=shape, vol=vol, attack=attack, release=release)


def add_bass(buf, start, bars, beat, root, shape="saw", vol=0.11):
    e = beat / 2
    for k in range(bars * 8):
        tone(buf, start + k * e, mfreq(root), e * 0.9, shape=shape, vol=vol, release=0.04)


def add_drums(buf, start, bars, beat, style="full"):
    e = beat / 2
    for b in range(bars):
        s0 = start + b * 4 * beat
        if style in ("full", "light"):
            kick(buf, s0, 0.45)
            kick(buf, s0 + 2 * beat, 0.4)
        if style == "full":
            snare(buf, s0 + beat, 0.2)
            snare(buf, s0 + 3 * beat, 0.2)
        if style in ("full", "light"):
            for k in range(8):
                hat(buf, s0 + k * e, 0.07 if style == "full" else 0.05)


def add_arp(buf, start, bars, beat, prog, vol=0.09):
    e = beat / 2
    for b in range(bars):
        chord = prog[b % len(prog)]
        pattern = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[1] + 24,
                   chord[2] + 24, chord[1] + 12, chord[0] + 12, chord[2] + 12]
        for k in range(8):
            tone(buf, start + b * 4 * beat + k * e, mfreq(pattern[k]), e * 0.9,
                 shape="sine", vol=vol, release=0.15)


def add_melody(buf, start, bars, beat, prog, seed, vol=0.1, shape="sine", octave=0, vib=0.0):
    rng = random.Random(seed)
    rhythms = [[1, 1, 2], [0.5, 0.5, 1, 2], [2, 2], [1, 1, 1, 1], [0.5, 0.5, 0.5, 0.5, 2], [4]]
    prev = 0
    t = start
    for b in range(bars):
        chord = prog[b % len(prog)]
        cands = list(chord) + [chord[0] + 12, chord[1] + 12, chord[2] + 12]
        for d in rng.choice(rhythms):
            if rng.random() < 0.18:
                t += d * beat
                continue
            near = sorted(cands, key=lambda m: abs(m - prev))
            note = near[rng.randrange(min(3, len(near)))]
            prev = note
            tone(buf, t, mfreq(note + 12 * octave), d * beat * 0.92,
                 shape=shape, vol=vol, release=0.12, vib=vib)
            t += d * beat


def aventure_electro():
    bpm = 110
    beat = 60 / bpm
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    sections = [
        ("intro", 4, {"pads": True, "arp": True}),
        ("couplet", 8, {"pads": True, "bass": True, "drums": "light", "mel": True}),
        ("refrain", 8, {"pads": True, "bass": True, "drums": "full", "mel": True, "mel_oct": 1}),
        ("couplet", 8, {"pads": True, "bass": True, "drums": "light", "mel": True, "arp": True}),
        ("refrain", 8, {"pads": True, "bass": True, "drums": "full", "mel": True, "mel_oct": 1}),
        ("pont", 4, {"pads": True, "arp": True}),
        ("refrain", 8, {"pads": True, "bass": True, "drums": "full", "mel": True, "mel_oct": 1, "arp": True}),
        ("outro", 4, {"pads": True, "arp": True}),
    ]
    total_bars = sum(b for _, b, _ in sections)
    dur = total_bars * 4 * beat
    buf = make_buf(dur)
    t = 0.0
    seed = 42
    for name, bars, o in sections:
        if o.get("pads"):
            for b in range(bars):
                add_pads(buf, t + b * 4 * beat, 1, beat, prog[(b + sections.index((name, bars, o))) % len(prog)],
                         vol=0.06 if name != "refrain" else 0.08)
        if o.get("bass"):
            for b in range(bars):
                add_bass(buf, t + b * 4 * beat, 1, beat, prog[b % len(prog)][0] - 12, vol=0.1)
        if o.get("arp"):
            add_arp(buf, t, bars, beat, prog, vol=0.07)
        if o.get("drums"):
            add_drums(buf, t, bars, beat, style=o["drums"])
        if o.get("mel"):
            add_melody(buf, t, bars, beat, prog, seed=seed, vol=0.1,
                       shape="sine", octave=o.get("mel_oct", 0), vib=0.006)
            seed += 1
        t += bars * 4 * beat
    save("aventure_electro.wav", buf, dur)


def reve_de_minuit():
    bpm = 80
    beat = 60 / bpm
    prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    sections = [
        ("intro", 4, {"pads": True}),
        ("themeA", 8, {"pads": True, "mel": True, "drums": "lofi"}),
        ("themeB", 8, {"pads": True, "mel": True, "drums": "lofi", "bass": True}),
        ("themeA", 8, {"pads": True, "mel": True, "drums": "lofi"}),
        ("pause", 4, {"pads": True}),
        ("final", 8, {"pads": True, "mel": True, "mel_oct": 1, "drums": "lofi", "bass": True}),
        ("outro", 4, {"pads": True}),
    ]
    total_bars = sum(b for _, b, _ in sections)
    dur = total_bars * 4 * beat
    buf = make_buf(dur)
    t = 0.0
    seed = 7
    for name, bars, o in sections:
        for b in range(bars):
            chord = prog[b % len(prog)]
            if o.get("pads"):
                for m in chord:
                    tone(buf, t + b * 4 * beat, mfreq(m), 4 * beat,
                         shape="triangle", vol=0.06, attack=0.7, release=1.2)
            if o.get("bass"):
                tone(buf, t + b * 4 * beat, mfreq(chord[0] - 12), 4 * beat,
                     shape="sine", vol=0.12, attack=0.05, release=0.5)
        if o.get("drums") == "lofi":
            e = beat / 2
            for b in range(bars):
                s0 = t + b * 4 * beat
                kick(buf, s0, 0.35)
                kick(buf, s0 + 2.5 * beat, 0.28)
                snare(buf, s0 + 2 * beat, 0.15)
                for k in range(8):
                    swing = 0.1 if k % 2 else 0.0
                    hat(buf, s0 + k * e + swing, 0.045)
        if o.get("mel"):
            add_melody(buf, t, bars, beat, prog, seed=seed, vol=0.11,
                       shape="sine", octave=o.get("mel_oct", 0), vib=0.01)
            seed += 1
        t += bars * 4 * beat
    for _ in range(int(dur * 40)):
        j = random.randrange(len(buf))
        buf[j] += random.uniform(-1, 1) * 0.05
    save("reve_de_minuit.wav", buf, dur)


def berceuse():
    bpm = 80
    beat = 60 / bpm
    bars = 8
    dur = bars * 4 * beat
    buf = make_buf(dur)
    chords = [[48, 52, 55, 60], [57, 60, 64], [53, 57, 60, 65], [55, 59, 62, 67]]
    for b in range(bars):
        start = b * 4 * beat
        chord = chords[b % 4]
        for m in chord:
            tone(buf, start, mfreq(m), 4 * beat, shape="sine", vol=0.08, attack=0.8, release=1.0)
    mel = [(76, 2), (74, 1), (72, 1), (69, 2), (72, 2), (74, 2), (72, 2), (69, 2),
           (67, 2), (69, 2), (72, 2), (74, 2), (76, 2), (72, 2), (74, 2), (79, 2)]
    play_seq(buf, mel, 0, beat, shape="sine", vol=0.14, release=0.3, vib=0.01)
    save("berceuse.wav", buf, dur)


os.makedirs(OUT, exist_ok=True)
nuit_etoilee()
chiptune_hero()
pluie_dete()
turbo_synth()
berceuse()
beat_urbain()
valse_lumiere()
marche_des_heros()
neon_disco()
aventure_electro()
reve_de_minuit()
