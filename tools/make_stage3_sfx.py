import os
import wave
import numpy as np

SR = 22050
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(ROOT, "data", "sounds")

def make_ko_moan(filename, f_start, f_end, dur, seed, grit=0.25, f1=520.0, f2=1100.0):
    rng = np.random.default_rng(seed)
    L = int(dur * SR)
    t = np.linspace(0.0, dur, L, endpoint=False)
    # Falling pitch groan contour
    freq = f_start * ((f_end / f_start) ** (t / dur))
    # Subtle trembling vibrato
    freq *= (1.0 + 0.025 * np.sin(2 * np.pi * 6.2 * t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    # Vocal-like harmonic source + breathy grit
    src = (
        0.55 * np.sin(phase)
        + 0.30 * np.sin(2 * phase)
        + 0.15 * np.sin(3 * phase)
        + grit * rng.normal(0.0, 0.35, L)
    )
    # Simple resonant formant coloring via modulated envelope tones
    form = (
        0.65 * np.sin(2 * np.pi * f1 * t * (0.9 + 0.1 * np.cos(np.pi * t / dur)))
        + 0.35 * np.sin(2 * np.pi * f2 * t)
    )
    sig = src * (0.72 + 0.28 * np.abs(form))
    env = (1.0 - np.exp(-t / 0.022)) * np.exp(-t / (dur * 0.62))
    fade = int(0.03 * SR)
    env[-fade:] *= np.linspace(1.0, 0.0, fade)
    sig *= env

    # Target safe smoke_check KO bounds: peak <= 0.55, 0.10 <= rms <= 0.16
    sig = sig / np.max(np.abs(sig))
    # Apply gentle soft clip to raise RMS relative to peak cleanly
    sig = np.tanh(sig * 2.1)
    sig = sig / np.max(np.abs(sig)) * 0.44
    rms = float(np.sqrt(np.mean(sig ** 2)))
    if rms < 0.11:
        sig = np.tanh(sig * 3.0)
        sig = sig / np.max(np.abs(sig)) * 0.48
        rms = float(np.sqrt(np.mean(sig ** 2)))
    if rms > 0.15:
        sig *= 0.135 / rms
        rms = float(np.sqrt(np.mean(sig ** 2)))
    peak = float(np.max(np.abs(sig)))
    pcm = np.clip(sig * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(f"{SOUNDS_DIR}\\{filename}", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Saved {filename}: dur={dur:.2f}s, peak={peak:.3f}, rms={rms:.3f}")

make_ko_moan("conductor_ko.wav", 155, 78, 0.62, 301, grit=0.22, f1=480, f2=980)
make_ko_moan("skater_ko.wav",    245, 118, 0.52, 302, grit=0.18, f1=640, f2=1320)
make_ko_moan("welder_ko.wav",    122, 58, 0.72, 303, grit=0.35, f1=410, f2=820)
make_ko_moan("spectre_ko.wav",   195, 86, 0.64, 304, grit=0.30, f1=550, f2=1180)
make_ko_moan("engineer_ko.wav",  112, 50, 0.86, 305, grit=0.32, f1=380, f2=780)
