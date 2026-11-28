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
