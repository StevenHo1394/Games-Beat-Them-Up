import os
import wave
import numpy as np

SR = 22050
BPM = 124.0
BEAT = 60.0 / BPM
STEP = BEAT / 4.0  # 16th note
BARS = 16
STEPS_TOTAL = BARS * 16
TOTAL_SEC = STEPS_TOTAL * STEP
N = int(SR * TOTAL_SEC)

out = np.zeros(N, dtype=np.float64)
rng = np.random.default_rng(199403)

def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

def add_seg(buf, start_sec, seg):
    i0 = int(start_sec * SR)
    i1 = min(len(buf), i0 + len(seg))
    if i0 < len(buf) and i1 > i0:
        buf[i0:i1] += seg[:i1 - i0]

# --- 1. DRUMS ---
def make_kick():
    L = int(0.28 * SR)
    t = np.arange(L) / SR
    f = 155.0 * np.exp(-t / 0.032) + 46.0
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t / 0.11)
    click = np.sin(2 * np.pi * 1600 * t) * np.exp(-t / 0.004) * 0.25
    return np.tanh((body + click) * 1.45) * 0.85

def make_clap():
    L = int(0.22 * SR)
    t = np.arange(L) / SR
    n = rng.normal(0.0, 1.0, L)
    # Bandpass feel via difference + smooth
    hp = np.diff(n, prepend=0.0)
    # 3 micro-bursts for classic 90s house clap + tail
    env = (
        0.55 * np.exp(-np.maximum(0, t - 0.000) / 0.008) * (t >= 0.000)
        + 0.45 * np.exp(-np.maximum(0, t - 0.011) / 0.008) * (t >= 0.011)
        + 0.85 * np.exp(-np.maximum(0, t - 0.022) / 0.055) * (t >= 0.022)
    )
    return hp * env * 0.42

def make_hat(open_hat=False):
    dur = 0.14 if open_hat else 0.045
    L = int(dur * SR)
    t = np.arange(L) / SR
    n = rng.normal(0.0, 1.0, L)
    hp = np.diff(n, prepend=0.0)
    hp = np.diff(hp, prepend=0.0)
    decay = 0.045 if open_hat else 0.012
    env = np.exp(-t / decay)
    return hp * env * (0.14 if open_hat else 0.09)

def make_rail_perc():
    # Subtle metallic clack echoing night express train rails
    L = int(0.06 * SR)
    t = np.arange(L) / SR
    tone = np.sin(2 * np.pi * 1120 * t) + 0.6 * np.sin(2 * np.pi * 1790 * t)
    return tone * np.exp(-t / 0.010) * 0.08

kick_s = make_kick()
clap_s = make_clap()
chat_s = make_hat(False)
ohat_s = make_hat(True)
rail_s = make_rail_perc()

drum_bus = np.zeros(N, dtype=np.float64)
for bar in range(BARS):
    for s in range(16):
        ts = (bar * 16 + s) * STEP
        # Four-on-the-floor kick
        if s in (0, 4, 8, 12):
            add_seg(drum_bus, ts, kick_s)
        # Subtle syncopated ghost kick at end of every 4th bar
        if (bar % 4 == 3) and s == 14:
            add_seg(drum_bus, ts, kick_s * 0.65)
        # House clap on 2 & 4
        if s in (4, 12):
            add_seg(drum_bus, ts, clap_s)
        # Driving 16th hats with open hat on off-beats
        if s in (2, 6, 10, 14):
            add_seg(drum_bus, ts, ohat_s)
        elif s % 2 == 1:
            add_seg(drum_bus, ts, chat_s * 0.7)
        else:
            add_seg(drum_bus, ts, chat_s * 0.45)
        # Subtle express-rail metallic pulse (bars 4..15)
        if bar >= 4 and s in (3, 11):
            add_seg(drum_bus, ts, rail_s)

# --- 2. FM SLAP/ACID BASSLINE (F minor / Ab / Db / Eb progression) ---
# Original syncopated midnight-house bassline inspired by 90s Genesis YM2612 groove
def make_fm_bass(freq, dur, bright=1.0):
    L = int(dur * SR)
    t = np.arange(L) / SR
    mod_env = np.exp(-t / 0.065) * bright
    amp_env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / max(0.08, dur * 0.72))
    # Two-operator YM2612-style punchy bass
    mod = 2.6 * mod_env * np.sin(2 * np.pi * (freq * 2.0) * t)
    carrier = np.sin(2 * np.pi * freq * t + mod)
    sub = 0.55 * np.sin(2 * np.pi * (freq * 0.5) * t)
    return np.tanh((carrier + sub) * 1.25) * amp_env * 0.42

# Chord roots per 2-bar phrase across 16 bars: Fm -> Fm -> Db -> Eb | Fm -> Ab -> Db -> C7/Eb
bass_roots = [
    41, 41, 37, 39,   # Fm, Fm, Db, Eb
    41, 41, 37, 39,   # Fm, Fm, Db, Eb
    41, 44, 37, 43,   # Fm, Ab, Db, G/Eb feel
    41, 37, 39, 40,   # Fm, Db, Eb, E dim turnaround
]

# Syncopated 16th pattern: (step, semitone_offset, length_steps, brightness)
bass_pat_a = [
    (0, 0, 2, 1.1), (3, 0, 1, 0.9), (4, 12, 1, 1.3), (6, 0, 2, 1.0),
    (8, 0, 1, 1.0), (10, 7, 1, 1.2), (11, 10, 1, 1.0), (12, 0, 2, 1.1), (14, 12, 1, 1.2),
]
bass_pat_b = [
    (0, 0, 2, 1.2), (2, 12, 1, 1.1), (3, 0, 1, 0.9), (6, 7, 2, 1.1),
    (8, 0, 1, 1.2), (10, 10, 1, 1.1), (12, 12, 1, 1.3), (14, 7, 1, 1.0), (15, 10, 1, 0.9),
]

bass_bus = np.zeros(N, dtype=np.float64)
for bar in range(BARS):
    root = bass_roots[bar]
    pat = bass_pat_a if (bar % 2 == 0) else bass_pat_b
    for st, off, length, br in pat:
        ts = (bar * 16 + st) * STEP
        seg = make_fm_bass(midi_hz(root + off), length * STEP * 1.15, bright=br)
        add_seg(bass_bus, ts, seg)

# --- 3. MOODY FM CHORD STABS (Deep-house minor 7th / major 7th pads) ---
def make_chord_stab(notes_midi, dur):
    L = int(dur * SR)
    t = np.arange(L) / SR
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / (dur * 0.48))
    sig = np.zeros(L, dtype=np.float64)
    mod_idx = 0.85 * np.exp(-t / 0.14)
    for m in notes_midi:
        f = midi_hz(m)
        # Subtle detuned stereo-like chorus via mono pair
        s1 = np.sin(2 * np.pi * f * t + mod_idx * np.sin(2 * np.pi * f * 2.0 * t))
        s2 = np.sin(2 * np.pi * (f * 1.004) * t)
        sig += (s1 + 0.45 * s2)
    return (sig / max(1, len(notes_midi))) * env * 0.28

chords = {
    41: [53, 56, 60, 63],  # Fm7
    37: [49, 53, 56, 60],  # Dbmaj7
    39: [51, 55, 58, 62],  # Eb7/maj feel
    44: [56, 60, 63, 67],  # Abmaj7
    43: [55, 58, 62, 65],  # Gm7b5 / passing
    40: [52, 55, 59, 62],  # Em7 turnaround
}
stab_bus = np.zeros(N, dtype=np.float64)
for bar in range(BARS):
    notes = chords.get(bass_roots[bar], [53, 56, 60, 63])
    # Classic off-beat house stab groove
    hits = [(0, 2.2), (3, 1.5), (6, 2.0), (10, 1.8), (14, 1.5)] if bar >= 2 else [(0, 3.0), (6, 2.5)]
    for st, length in hits:
        add_seg(stab_bus, (bar * 16 + st) * STEP, make_chord_stab(notes, length * STEP))

# --- 4. ORIGINAL LEAD MELODY (Bars 4..15, haunted midnight FM brass/lead) ---
def make_lead(freq, dur):
    L = int(dur * SR)
    t = np.arange(L) / SR
    vib = 1.0 + 0.0045 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(1.0, t / 0.12)
    phase = 2 * np.pi * np.cumsum(freq * vib) / SR
    env = (1.0 - np.exp(-t / 0.010)) * np.exp(-t / max(0.16, dur * 0.85))
    mod = 1.45 * np.exp(-t / 0.18) * np.sin(2.0 * phase)
    s = np.sin(phase + mod) + 0.25 * np.sin(2.0 * phase)
    return s * env * 0.24

# Original F-minor haunting motif (completely original melody)
lead_seq = [
    # Bar 4-5
    (4, 0, 72, 3), (4, 4, 75, 2), (4, 7, 77, 3), (4, 12, 75, 4),
    (5, 2, 72, 3), (5, 6, 70, 3), (5, 10, 68, 6),
    # Bar 6-7
    (6, 0, 68, 3), (6, 4, 72, 3), (6, 8, 73, 4), (6, 13, 72, 3),
    (7, 0, 70, 6), (7, 8, 67, 4), (7, 12, 70, 4),
    # Bar 8-9 (soars higher)
    (8, 0, 77, 4), (8, 6, 75, 2), (8, 8, 79, 4), (8, 12, 77, 4),
    (9, 2, 75, 4), (9, 8, 72, 4), (9, 12, 75, 4),
    # Bar 10-11
    (10, 0, 73, 4), (10, 6, 72, 2), (10, 8, 68, 4), (10, 12, 72, 4),
    (11, 0, 70, 8), (11, 10, 72, 2), (11, 12, 75, 4),
    # Bar 12-15 (climactic phrase)
    (12, 0, 80, 3), (12, 4, 79, 2), (12, 6, 77, 4), (12, 12, 75, 4),
    (13, 0, 73, 4), (13, 6, 72, 2), (13, 8, 70, 4), (13, 12, 68, 4),
    (14, 0, 70, 4), (14, 4, 72, 4), (14, 8, 75, 4), (14, 12, 77, 4),
    (15, 0, 79, 6), (15, 8, 75, 4), (15, 12, 72, 4),
]
lead_bus = np.zeros(N, dtype=np.float64)
for bar, st, midi_n, length in lead_seq:
    add_seg(lead_bus, (bar * 16 + st) * STEP, make_lead(midi_hz(midi_n), length * STEP * 1.12))

# --- 5. SIDECHAIN PUMP ON BASS & STABS + MIX ---
sc = np.ones(N, dtype=np.float64)
pump_len = int(0.14 * SR)
pump_env = 0.45 + 0.55 * (1.0 - np.exp(-np.arange(pump_len) / (0.045 * SR)))
for bar in range(BARS):
    for s in (0, 4, 8, 12):
        i0 = int((bar * 16 + s) * STEP * SR)
        i1 = min(N, i0 + pump_len)
        sc[i0:i1] = np.minimum(sc[i0:i1], pump_env[:i1 - i0])

mix = drum_bus + bass_bus * sc + stab_bus * sc + lead_bus
# Gentle master saturation & normalize
mix = np.tanh(mix * 0.92)
peak = np.max(np.abs(mix))
if peak > 0:
    mix = mix / peak * 0.78

# Smooth 15ms loop crossfade at ends
fade = int(0.015 * SR)
mix[:fade] *= np.linspace(0.0, 1.0, fade)
mix[-fade:] *= np.linspace(1.0, 0.0, fade)

pcm = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out_path = os.path.join(ROOT, "data", "music", "midnight_rail.wav")
with wave.open(out_path, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

print(f"Saved {out_path} ({TOTAL_SEC:.2f}s, {len(pcm)} frames, peak={np.max(np.abs(mix)):.3f}, rms={np.sqrt(np.mean(mix**2)):.3f})")
