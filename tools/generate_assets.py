from __future__ import annotations

import array
import math
import random
import struct
import sys
import wave
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TRANSPARENT = (0, 0, 0, 0)
SAMPLE_RATE = 22050
FONT_GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "00010", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00110", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def _shade(rgb: tuple[int, int, int], delta: int) -> tuple[int, int, int, int]:
    return (
        max(0, min(255, rgb[0] + delta)),
        max(0, min(255, rgb[1] + delta)),
        max(0, min(255, rgb[2] + delta)),
        255,
    )


class Image:
    def __init__(self, width: int, height: int, color: tuple[int, int, int, int] = TRANSPARENT):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def rect(self, x: int, y: int, width: int, height: int, color: tuple[int, int, int, int]) -> None:
        for py in range(max(0, y), min(self.height, y + height)):
            for px in range(max(0, x), min(self.width, x + width)):
                start = (py * self.width + px) * 4
                self.pixels[start:start + 4] = bytes(color)

    def ellipse(self, x: int, y: int, width: int, height: int, color: tuple[int, int, int, int]) -> None:
        rx = max(width / 2, 0.5)
        ry = max(height / 2, 0.5)
        cx = x + rx
        cy = y + ry
        for py in range(max(0, y), min(self.height, y + height)):
            for px in range(max(0, x), min(self.width, x + width)):
                if ((px + 0.5 - cx) / rx) ** 2 + ((py + 0.5 - cy) / ry) ** 2 <= 1:
                    start = (py * self.width + px) * 4
                    self.pixels[start:start + 4] = bytes(color)

    def set_pixel(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            start = (y * self.width + x) * 4
            self.pixels[start:start + 4] = bytes(color)

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.pixels[(y * self.width + x) * 4 + 3]
        return 0

    def capsule(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        r0: float,
        r1: float,
        color: tuple[int, int, int, int],
        hi_color: tuple[int, int, int, int] | None = None,
    ) -> None:
        dx = x1 - x0
        dy = y1 - y0
        len_sq = dx * dx + dy * dy
        max_r = max(r0, r1) + 1
        min_x = max(0, int(min(x0, x1) - max_r))
        max_x = min(self.width - 1, int(max(x0, x1) + max_r))
        min_y = max(0, int(min(y0, y1) - max_r))
        max_y = min(self.height - 1, int(max(y0, y1) + max_r))
        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                cx = px + 0.5
                cy = py + 0.5
                t = 0.0 if len_sq == 0 else max(0.0, min(1.0, ((cx - x0) * dx + (cy - y0) * dy) / len_sq))
                proj_x = x0 + t * dx
                proj_y = y0 + t * dy
                r = r0 + t * (r1 - r0)
                dist_sq = (cx - proj_x) ** 2 + (cy - proj_y) ** 2
                if dist_sq <= r * r:
                    if hi_color is not None and (cy - proj_y) < -r * 0.25:
                        self.set_pixel(px, py, hi_color)
                    else:
                        self.set_pixel(px, py, color)

    def add_outline(self, outline: tuple[int, int, int, int]) -> None:
        to_mark: list[tuple[int, int]] = []
        for py in range(self.height):
            for px in range(self.width):
                if self.get_alpha(px, py) == 0:
                    if (
                        self.get_alpha(px - 1, py) > 0
                        or self.get_alpha(px + 1, py) > 0
                        or self.get_alpha(px, py - 1) > 0
                        or self.get_alpha(px, py + 1) > 0
                    ):
                        to_mark.append((px, py))
        for px, py in to_mark:
            self.set_pixel(px, py, outline)

    def pixel_text(self, text: str, x: int, y: int, color: tuple[int, int, int, int], scale: int = 1) -> None:
        cursor = x
        for ch in text.upper():
            if ch == " ":
                cursor += 3 * scale
                continue
            glyph = FONT_GLYPHS.get(ch)
            if glyph:
                for row, bits in enumerate(glyph):
                    for col, bit in enumerate(bits):
                        if bit == "1":
                            self.rect(cursor + col * scale, y + row * scale, scale, scale, color)
                cursor += 6 * scale

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        palette: list[tuple[int, int, int, int]] = []
        color_indexes: dict[tuple[int, int, int, int], int] = {}
        indexes = bytearray(self.width * self.height)
        for pixel in range(self.width * self.height):
            start = pixel * 4
            color = tuple(self.pixels[start:start + 4])
            if color not in color_indexes:
                if len(palette) == 256:
                    raise ValueError(f"{path} needs more than 256 colors")
                color_indexes[color] = len(palette)
                palette.append(color)
            indexes[pixel] = color_indexes[color]
        rows = b"".join(
            b"\x00" + indexes[y * self.width:(y + 1) * self.width]
            for y in range(self.height)
        )

        def chunk(kind: bytes, payload: bytes) -> bytes:
            body = kind + payload
            return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

        png = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", self.width, self.height, 8, 3, 0, 0, 0))
            + chunk(b"PLTE", bytes(channel for color in palette for channel in color[:3]))
        )
        last_transparent = max((index for index, color in enumerate(palette) if color[3] != 255), default=-1)
        if last_transparent >= 0:
            png += chunk(b"tRNS", bytes(color[3] for color in palette[:last_transparent + 1]))
        png += chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
        path.write_bytes(png)


def make_font() -> None:
    def render_graded_font(path: Path, cell_size: int, scale: int, gradient: list[tuple[int, int, int, int]]) -> None:
        size = cell_size * 16
        image = Image(size, size)
        shadow = (18, 14, 30, 255)
        bevel_hi = (255, 252, 240, 255)
        # OpenBOR reserves palette index zero for transparency.
        image.set_pixel(1, 1, gradient[0])
        for character, glyph in FONT_GLYPHS.items():
            for code in (ord(character), ord(character.lower())):
                cell_x = (code % 16) * cell_size
                cell_y = (code // 16) * cell_size
                # 1) 3D drop-shadow pass (offset +1, +1)
                for row, bits in enumerate(glyph):
                    for column, bit in enumerate(bits):
                        if bit == "1":
                            image.rect(
                                cell_x + 1 + column * scale + 1,
                                cell_y + row * scale + 1,
                                scale,
                                scale,
                                shadow,
                            )
                # 2) Colour-graded foreground pass + top bevel highlight
                for row, bits in enumerate(glyph):
                    col_color = gradient[min(len(gradient) - 1, (row * len(gradient)) // 7)]
                    for column, bit in enumerate(bits):
                        if bit == "1":
                            px = cell_x + 1 + column * scale
                            py = cell_y + row * scale
                            image.rect(px, py, scale, scale, col_color)
                            if row == 0 and scale > 1:
                                image.rect(px, py, scale, 1, bevel_hi)
        image.save(path)

    gold_grad = [
        (255, 250, 224, 255),
        (255, 224, 130, 255),
        (246, 178, 72, 255),
        (216, 114, 58, 255),
    ]
    cyan_grad = [
        (240, 255, 255, 255),
        (140, 242, 255, 255),
        (68, 198, 238, 255),
        (48, 132, 206, 255),
    ]
    chrome_grad = [
        (255, 252, 236, 255),
        (255, 214, 98, 255),
        (238, 132, 68, 255),
        (196, 62, 92, 255),
    ]
    render_graded_font(DATA / "sprites" / "font.png", 8, 1, gold_grad)
    render_graded_font(DATA / "sprites" / "font2.png", 8, 1, cyan_grad)
    render_graded_font(DATA / "sprites" / "font4.png", 16, 2, chrome_grad)


def write_wav(
    path: Path,
    samples: list[float],
    target_peak: float | None = None,
    target_rms: float | None = None,
) -> None:
    peak = max((abs(sample) for sample in samples), default=0.0)
    rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples)) if samples else 0.0
    gains: list[float] = []
    if peak and target_peak is not None:
        gains.append(target_peak / peak)
    if rms and target_rms is not None:
        gains.append(target_rms / rms)
    gain = min(gains) if gains else (1.0 / peak if peak > 1.0 else 1.0)
    pcm = array.array(
        "h",
        (max(-32768, min(32767, round(sample * gain * 32767))) for sample in samples),
    )
    if sys.byteorder != "little":
        pcm.byteswap()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(pcm.tobytes())


def make_music() -> None:
    def frequency(note: int) -> float:
        return 440 * 2 ** ((note - 69) / 12)

    # Brand-new energetic 138 BPM 90s arcade beat-em-up Stage 1 BGM (night_drive.wav)
    # Key of E minor: E - G - D - C driving street-brawler progression
    bpm = 138
    beat = 60 / bpm
    bars = 16
    samples = [0.0] * round(beat * 4 * bars * SAMPLE_RATE)
    roots = (40, 43, 38, 36, 40, 43, 45, 43)
    lead_a = (0, 7, 10, 7, 12, 10, 7, 5)
    lead_b = (12, 10, 7, 10, 12, 15, 14, 12)

    def tone(start: float, duration: float, note: int, volume: float, harmonics: tuple[float, ...]) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), len(samples) - begin)
        if length <= 0:
            return
        base = frequency(note)
        for frame in range(length):
            seconds = frame / SAMPLE_RATE
            attack = min(1.0, seconds * 95)
            release = min(1.0, (duration - seconds) * 14)
            envelope = max(0.0, attack * release)
            phase = 2 * math.pi * base * seconds
            value = sum(weight * math.sin(phase * harmonic) for harmonic, weight in enumerate(harmonics, 1))
            samples[begin + frame] += value * volume * envelope

    def noise_hit(start: float, duration: float, volume: float, seed: int, low_tone: float = 0.0) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), len(samples) - begin)
        rng = random.Random(seed)
        phase = 0.0
        for frame in range(max(0, length)):
            seconds = frame / SAMPLE_RATE
            envelope = math.exp(-seconds * (18 if low_tone else 26))
            noise = rng.uniform(-1.0, 1.0)
            if low_tone:
                phase += 2 * math.pi * max(40, low_tone - seconds * 145) / SAMPLE_RATE
                noise = noise * 0.18 + math.sin(phase)
            samples[begin + frame] += noise * volume * envelope

    for bar_index in range(bars):
        root = roots[bar_index % len(roots)]
        start = bar_index * 4 * beat
        # Heavy power-chord stabs with gritty harmonics
        for stab in (0.0, 1.5 * beat, 2.5 * beat, 3.0 * beat):
            for interval in (12, 19, 24):
                tone(start + stab, beat * 0.48, root + interval, 0.085, (1.0, 0.48, 0.26, 0.12))
        # Punchy 16th-note driving synth bass
        for step in range(16):
            accent = 1.0 if step % 4 == 0 else (0.72 if step % 2 == 1 else 0.85)
            bass_note = root - 12 + (12 if step in (3, 7, 11, 14, 15) else 0)
            tone(start + step * beat / 4, beat * 0.21, bass_note, 0.19 * accent, (1.0, 0.38, 0.18))
        # Dual-section heroic arcade lead riff (bars 0-7 vs 8-15)
        riff = lead_a if (bar_index % 16) < 8 else lead_b
        for step in range(8):
            lead_note = root + 24 + riff[(step + bar_index) % len(riff)]
            tone(start + step * beat / 2, beat * 0.40, lead_note, 0.125, (1.0, 0.52, 0.28, 0.15))
        # Driving 4-on-the-floor kick, cracking snare, 16th hi-hats & bar-end fill
        for count in range(4):
            bstart = start + count * beat
            noise_hit(bstart, 0.18, 0.44, 100 + bar_index * 8 + count, 118)
            if count in (1, 3):
                noise_hit(bstart, 0.15, 0.32, 200 + bar_index * 8 + count)
            for sub in range(4):
                vol = 0.062 if sub % 2 == 0 else 0.036
                if bar_index % 4 == 3 and count == 3 and sub >= 2:
                    noise_hit(bstart + sub * beat / 4, 0.10, 0.24, 350 + bar_index * 16 + sub)
                else:
                    noise_hit(bstart + sub * beat / 4, 0.03, vol, 300 + bar_index * 16 + count * 4 + sub)

    music_path = DATA / "music" / "night_drive.wav"
    # Keep Stage 1 BGM beneath combat SFX so hits and KO groans cut through
    bgm_gain = 0.45
    samples = [s * bgm_gain for s in samples]
    write_wav(music_path, samples)

    # Energetic 144 BPM 90s arcade synth-rock title track for remix.wav
    t_bpm = 144
    t_beat = 60 / t_bpm
    t_bars = 8
    t_samples = [0.0] * round(t_beat * 4 * t_bars * SAMPLE_RATE)
    t_roots = (45, 48, 43, 41)  # A - C - G - F driving progression
    t_riff = (0, 7, 12, 10, 12, 15, 14, 12)

    def t_tone(start: float, duration: float, note: int, volume: float, harmonics: tuple[float, ...]) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), len(t_samples) - begin)
        if length <= 0:
            return
        base = frequency(note)
        for frame in range(length):
            seconds = frame / SAMPLE_RATE
            attack = min(1.0, seconds * 90)
            release = min(1.0, (duration - seconds) * 14)
            envelope = max(0.0, attack * release)
            phase = 2 * math.pi * base * seconds
            value = sum(weight * math.sin(phase * harmonic) for harmonic, weight in enumerate(harmonics, 1))
            t_samples[begin + frame] += value * volume * envelope

    def t_drum(start: float, duration: float, volume: float, seed: int, low_tone: float = 0.0) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), len(t_samples) - begin)
        rng = random.Random(seed)
        phase = 0.0
        for frame in range(max(0, length)):
            seconds = frame / SAMPLE_RATE
            envelope = math.exp(-seconds * (18 if low_tone else 26))
            noise = rng.uniform(-1.0, 1.0)
            if low_tone:
                phase += 2 * math.pi * max(40, low_tone - seconds * 140) / SAMPLE_RATE
                noise = noise * 0.18 + math.sin(phase)
            t_samples[begin + frame] += noise * volume * envelope

    for bar_index in range(t_bars):
        root = t_roots[bar_index % len(t_roots)]
        start = bar_index * 4 * t_beat
        # Punchy power-chord stabs on 1 and 2.5
        for stab in (0.0, 1.5 * t_beat, 3.0 * t_beat):
            for interval in (12, 19, 24):
                t_tone(start + stab, t_beat * 0.55, root + interval, 0.09, (1.0, 0.45, 0.25, 0.12))
        # Driving 16th-note octave bassline
        for step in range(16):
            bass_note = root - 12 + (12 if step % 2 == 1 else 0)
            t_tone(start + step * t_beat / 4, t_beat * 0.22, bass_note, 0.18, (1.0, 0.35, 0.15))
        # Bright arcade lead riff
        for step in range(8):
            lead_note = root + 24 + t_riff[(step + bar_index * 2) % len(t_riff)]
            t_tone(start + step * t_beat / 2, t_beat * 0.42, lead_note, 0.12, (1.0, 0.5, 0.28, 0.14))
        # Driving 4-on-the-floor kick, snappy snare, 16th hi-hats
        for count in range(4):
            bstart = start + count * t_beat
            t_drum(bstart, 0.18, 0.42, 500 + bar_index * 8 + count, 115)
            if count in (1, 3):
                t_drum(bstart, 0.15, 0.30, 600 + bar_index * 8 + count)
            for sub in range(4):
                t_drum(bstart + sub * t_beat / 4, 0.03, 0.06 if sub % 2 == 0 else 0.035, 700 + bar_index * 16 + count * 4 + sub)

    write_wav(DATA / "music" / "remix.wav", t_samples, 0.45)

    # Modern energetic 146 BPM peak-time techno Stage 2 BGM (sky_assault.wav)
    # Key of F# minor with sidechain-pumped rolling bass, 909 drums, and 16th-note arp
    s2_bpm = 146
    s2_beat = 60 / s2_bpm
    s2_bars = 16
    s2_len = round(s2_beat * 4 * s2_bars * SAMPLE_RATE)
    s2_drums = [0.0] * s2_len
    s2_synths = [0.0] * s2_len
    s2_duck = [1.0] * s2_len
    s2_roots = (42, 38, 40, 37, 42, 45, 47, 49)  # F#2, D2, E2, C#2, F#2, A2, B2, C#3
    s2_arp = (0, 7, 12, 15, 19, 15, 12, 7)
    s2_lead = (12, 12, 15, 14, 12, 10, 12, 19)

    def s2_kick(start: float) -> None:
        begin = round(start * SAMPLE_RATE)
        dur = 0.22
        length = min(round(dur * SAMPLE_RATE), s2_len - begin)
        phase = 0.0
        for frame in range(max(0, length)):
            sec = frame / SAMPLE_RATE
            freq = 44.0 + 130.0 * math.exp(-sec * 36.0)
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            click = math.exp(-sec * 160.0) * 0.35
            body = math.sin(phase) * math.exp(-sec * 11.5)
            s2_drums[begin + frame] += (body * 0.62 + click)
            # Sidechain ducking envelope on synths
            duck_val = 0.22 + 0.78 * (1.0 - math.exp(-sec * 18.0))
            if duck_val < s2_duck[begin + frame]:
                s2_duck[begin + frame] = duck_val

    def s2_hat_clap(start: float, duration: float, vol: float, seed: int, tone_hz: float = 0.0) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), s2_len - begin)
        rng = random.Random(seed)
        prev = 0.0
        phase = 0.0
        for frame in range(max(0, length)):
            sec = frame / SAMPLE_RATE
            env = math.exp(-sec * (24.0 if tone_hz else 34.0))
            white = rng.uniform(-1.0, 1.0)
            # Simple 1st-order high-pass for crisp modern hats/clap air
            hp = white - prev * 0.82
            prev = white
            val = hp
            if tone_hz:
                phase += 2.0 * math.pi * tone_hz / SAMPLE_RATE
                val = hp * 0.58 + math.sin(phase) * 0.42
            s2_drums[begin + frame] += val * vol * env

    def s2_synth(
        start: float,
        duration: float,
        note: int,
        vol: float,
        detune: float,
        cutoff: float,
        fm_depth: float = 0.0,
    ) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), s2_len - begin)
        if length <= 0:
            return
        base = frequency(note)
        f1 = base * (1.0 - detune)
        f2 = base * (1.0 + detune)
        lp = 0.0
        alpha = min(0.95, cutoff / (SAMPLE_RATE * 0.35))
        for frame in range(length):
            sec = frame / SAMPLE_RATE
            env = min(1.0, sec * 140.0) * min(1.0, (duration - sec) * 22.0)
            mod = math.sin(2.0 * math.pi * base * 2.0 * sec) * fm_depth if fm_depth else 0.0
            # Dual detuned sawtooth oscillators
            p1 = (f1 * sec + mod) % 1.0
            p2 = (f2 * sec - mod) % 1.0
            saw = (p1 * 2.0 - 1.0) + (p2 * 2.0 - 1.0)
            lp += alpha * (saw * 0.5 - lp)
            s2_synths[begin + frame] += lp * vol * max(0.0, env)

    for bar in range(s2_bars):
        root = s2_roots[bar % len(s2_roots)]
        b0 = bar * 4 * s2_beat
        filter_sweep = 1400.0 + 1800.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * bar / 8.0))
        # Driving 16th-note rolling techno bassline
        for step in range(16):
            octave = 12 if step in (2, 6, 10, 14, 15) else 0
            vel = 0.28 if step % 4 == 2 else 0.22
            s2_synth(b0 + step * s2_beat / 4, s2_beat * 0.22, root - 12 + octave, vel, 0.005, filter_sweep, 0.12)
        # Hypnotic 16th-note techno arp
        for step in range(16):
            arp_note = root + 12 + s2_arp[(step + bar * 2) % len(s2_arp)]
            s2_synth(b0 + step * s2_beat / 4, s2_beat * 0.18, arp_note, 0.12, 0.007, filter_sweep + 900.0, 0.08)
        # Energetic lead synth hook in second half (bars 8..15) and accent stabs in first half
        if bar >= 8:
            for step in range(8):
                lead_note = root + 24 + s2_lead[(step + bar) % len(s2_lead)]
                s2_synth(b0 + step * s2_beat / 2, s2_beat * 0.38, lead_note, 0.15, 0.009, 4200.0, 0.05)
        else:
            for stab in (0.0, 1.75 * s2_beat, 3.0 * s2_beat):
                for iv in (12, 15, 19):
                    s2_synth(b0 + stab, s2_beat * 0.32, root + iv, 0.075, 0.008, 3200.0)
        # 4-on-the-floor 909 kick, crisp claps, offbeat open hats, 16th percussion
        for count in range(4):
            bt = b0 + count * s2_beat
            s2_kick(bt)
            if count in (1, 3):
                s2_hat_clap(bt, 0.14, 0.34, 1100 + bar * 8 + count, 185.0)
            for sub in range(4):
                st = bt + sub * s2_beat / 4
                if sub == 2:
                    s2_hat_clap(st, 0.09, 0.16, 1200 + bar * 16 + count * 4 + sub)
                elif sub in (1, 3):
                    s2_hat_clap(st, 0.03, 0.06, 1300 + bar * 16 + count * 4 + sub)
                if bar % 4 == 3 and count == 3 and sub >= 1:
                    s2_hat_clap(st, 0.08, 0.22, 1400 + bar * 16 + sub, 220.0)

    s2_mixed = [
        math.tanh((s2_drums[i] + s2_synths[i] * s2_duck[i]) * 1.15) * 0.45
        for i in range(s2_len)
    ]
    write_wav(DATA / "music" / "sky_assault.wav", s2_mixed)


def make_sound_effects() -> None:
    effects = {
        "go.wav": (0.24, 392, 784, 0.12),
        "beat1.wav": (0.13, 180, 90, 0.23),
        "block.wav": (0.12, 620, 310, 0.12),
        "fall.wav": (0.32, 150, 48, 0.32),
        "get.wav": (0.18, 660, 990, 0.13),
        "money.wav": (0.28, 880, 1320, 0.12),
        "jump.wav": (0.2, 240, 680, 0.16),
        "indirect.wav": (0.16, 780, 180, 0.1),
        "punch.wav": (0.16, 210, 78, 0.3),
        "1up.wav": (0.45, 523, 1046, 0.13),
        "timeover.wav": (0.5, 440, 110, 0.16),
        "beep.wav": (0.09, 720, 720, 0.1),
        "beep2.wav": (0.14, 880, 660, 0.12),
        "pause.wav": (0.2, 440, 220, 0.12),
        "bike.wav": (0.38, 95, 165, 0.14),
    }

    combat_effects = {"beat1.wav", "block.wav", "fall.wav", "jump.wav", "punch.wav"}
    ui_effects = set(effects) - combat_effects
    for index, (filename, (duration, start_frequency, end_frequency, volume)) in enumerate(effects.items()):
        count = round(duration * SAMPLE_RATE)
        samples = [0.0] * count
        phase = 0.0
        rng = random.Random(index)
        for frame in range(count):
            seconds = frame / SAMPLE_RATE
            progress = seconds / duration
            current_frequency = start_frequency + (end_frequency - start_frequency) * progress
            phase += 2 * math.pi * current_frequency / SAMPLE_RATE
            attack = min(1.0, seconds * 90)
            decay = (1.0 - progress) ** (2 if filename not in ("beep.wav", "beep2.wav") else 0.6)
            noise = rng.uniform(-1.0, 1.0) * (0.24 if filename in ("punch.wav", "fall.wav", "beat1.wav", "block.wav") else 0.015)
            samples[frame] = (math.sin(phase) + noise) * volume * attack * decay
        target_peak = 0.65 if filename in combat_effects else 0.45
        target_rms = 0.12 if filename in combat_effects else 0.08
        write_wav(DATA / "sounds" / filename, samples, target_peak, target_rms)

    # Punchy 90s arcade hit impact (beat1.wav): crisp slap transient + mid-crack + sub-bass thud
    hit_dur = 0.18
    hit_count = round(hit_dur * SAMPLE_RATE)
    hit_samples = [0.0] * hit_count
    rng_hit = random.Random(42)
    h_phase = 0.0
    m_phase = 0.0
    for f in range(hit_count):
        sec = f / SAMPLE_RATE
        h_phase += 2 * math.pi * max(52.0, 220.0 - sec * 1300.0) / SAMPLE_RATE
        m_phase += 2 * math.pi * max(180.0, 620.0 - sec * 3200.0) / SAMPLE_RATE
        thump = math.sin(h_phase) * math.exp(-sec * 20.0) * 0.60
        smack = math.sin(m_phase) * math.exp(-sec * 38.0) * 0.45
        crack = rng_hit.uniform(-1.0, 1.0) * math.exp(-sec * 42.0) * 0.65
        hit_samples[f] = thump + smack + crack
    write_wav(DATA / "sounds" / "beat1.wav", hit_samples, 0.65, 0.12)

    # Each fighter gets a distinct, compressed formant sweep so the KO voices
    # stay prominent over the stage music without sharing the same pitch contour.
    moans = (
        ("runner_ko.wav", 0.54, 318.0, 174.0, (850.0, 1720.0), 0.27, 8.2),
        ("bruiser_ko.wav", 0.78, 118.0, 67.0, (430.0, 920.0), 0.42, 4.1),
        ("enforcer_ko.wav", 0.61, 242.0, 128.0, (690.0, 1380.0), 0.34, 6.3),
        ("warlord_ko.wav", 0.88, 92.0, 49.0, (310.0, 640.0), 0.52, 3.2),
    )
    for sound_index, (filename, duration, start_hz, end_hz, formants, vibrato_hz, grit) in enumerate(moans):
        samples = [0.0] * round(duration * SAMPLE_RATE)
        rng_moan = random.Random(900 + sound_index)
        harmonic_phases = [0.0] * 13
        formant_a, formant_b = formants
        for frame in range(len(samples)):
            sec = frame / SAMPLE_RATE
            progress = sec / duration
            pitch = start_hz + (end_hz - start_hz) * (progress ** 0.82)
            pitch += vibrato_hz * math.sin(2 * math.pi * (5.0 + sound_index) * sec)
            vocal = 0.0
            weight_sum = 0.0
            for harmonic in range(1, len(harmonic_phases)):
                harmonic_phases[harmonic] += 2 * math.pi * pitch * harmonic / SAMPLE_RATE
                frequency = pitch * harmonic
                formant_weight = (
                    math.exp(-0.5 * ((frequency - formant_a) / (formant_a * 0.32)) ** 2)
                    + 0.82 * math.exp(-0.5 * ((frequency - formant_b) / (formant_b * 0.28)) ** 2)
                )
                weight = formant_weight / (harmonic ** 0.48)
                vocal += math.sin(harmonic_phases[harmonic]) * weight
                weight_sum += weight
            vocal /= max(weight_sum, 1e-6)
            breath = rng_moan.uniform(-1.0, 1.0) * grit
            attack = min(1.0, sec * 40.0)
            release = (1.0 - progress) ** (0.36 + sound_index * 0.05)
            envelope = attack * release
            # Gentle compression raises body/RMS while retaining a distinct rasp per fighter.
            samples[frame] = math.tanh((vocal * 0.86 + breath) * 2.2) * envelope * 1.7
        write_wav(DATA / "sounds" / filename, samples, 0.55, 0.12)


def draw_actor(
    action: str,
    frame: int,
    jacket: tuple[int, int, int],
    trim: tuple[int, int, int],
    pants: tuple[int, int, int],
    build: str,
    detail: str,
    role: str = "hero",
) -> Image:
    image = Image(64, 76)
    outline = (16, 15, 28, 255)
    skin = (242, 184, 136, 255)
    skin_hi = (252, 208, 168, 255)
    skin_lo = (196, 134, 94, 255)
    jacket_hi = _shade(jacket, 30)
    jacket_mid = (*jacket, 255)
    jacket_lo = _shade(jacket, -34)
    trim_hi = _shade(trim, 24)
    trim_mid = (*trim, 255)
    pants_hi = _shade(pants, 20)
    pants_mid = (*pants, 255)
    pants_lo = _shade(pants, -28)
    shirt_dark = (34, 38, 56, 255)
    shoe = (40, 42, 58, 255)
    shoe_sole = (216, 220, 232, 255)
    hair_dark = (30, 24, 42, 255)
    hair_hi = (68, 58, 92, 255)

    # Knockdown / death sprawl on ground
    if action in ("fall", "death"):
        yb = 59 if action == "fall" else 63
        image.capsule(16, yb + 2, 26, yb + 1, 4.5, 5.0, jacket_mid, jacket_hi)
        image.capsule(26, yb + 1, 40, yb + 2, 4.2, 3.2, pants_mid, pants_hi)
        image.capsule(40, yb + 2, 47, yb + 1, 3.0, 2.6, shoe, shoe_sole)
        image.capsule(11, yb + 1, 16, yb + 2, 4.2, 4.0, skin if action == "fall" else skin_lo, skin_hi)
        image.capsule(9, yb - 1, 14, yb, 3.0, 2.5, hair_dark, hair_hi)
        image.add_outline(outline)
        return image

    scale_w = 1.18 if build == "wide" else (0.86 if role == "hero" else 1.0)
    bob = [0, -1, 0, 1][frame % 4] if action in ("idle", "walk") else 0
    crouch = 4 if action == "rise" else 0
    tuck = 4 if action in ("jump", "jumpattack") else 0

    # Lean & hip center
    lean_x = 0
    if action == "pain":
        lean_x = -4
    elif action == "kick" and frame == 1:
        lean_x = -3
    elif action in ("attack1", "attack2", "attack3") and frame == 1:
        lean_x = 3
    elif role == "runner" and action == "walk":
        lean_x = 2
    elif role == "hero" and action in ("idle", "walk"):
        lean_x = 1

    hip_x = 31.0 + lean_x * 0.4
    hip_y = 45.0 + bob + crouch - tuck
    sh_x = hip_x + lean_x
    sh_y = hip_y - (16.5 if build == "wide" else 15.5)

    # Leg kinematics (back leg, front leg)
    if action == "walk":
        stride = [-7, -2, 7, 2][frame % 4]
        b_knee = (hip_x - 3 - stride * 0.5, hip_y + 10)
        b_foot = (hip_x - 4 - stride, 68.0)
        f_knee = (hip_x + 4 + stride * 0.5, hip_y + 10)
        f_foot = (hip_x + 5 + stride, 69.0)
    elif action == "jump":
        b_knee = (hip_x - 5, hip_y + 7)
        b_foot = (hip_x - 7, hip_y + 14)
        f_knee = (hip_x + 6, hip_y + 5)
        f_foot = (hip_x + 4, hip_y + 13)
    elif action == "jumpattack":
        b_knee = (hip_x - 6, hip_y + 6)
        b_foot = (hip_x - 9, hip_y + 12)
        f_knee = (hip_x + 8, hip_y + 3)
        f_foot = (hip_x + 17, hip_y + 6)
    elif (action == "kick" and frame == 1) or (action == "attack3" and frame == 2):
        # Planted back leg + high roundhouse kick
        b_knee = (hip_x - 4, hip_y + 11)
        b_foot = (hip_x - 5, 69.0)
        f_knee = (hip_x + 10, hip_y - 3)
        f_foot = (hip_x + 22, hip_y - 6)
    elif action == "kick" and frame == 0:
        # Chambered knee
        b_knee = (hip_x - 4, hip_y + 11)
        b_foot = (hip_x - 5, 69.0)
        f_knee = (hip_x + 7, hip_y + 1)
        f_foot = (hip_x + 5, hip_y + 10)
    else:
        # Fighting stance
        b_knee = (hip_x - 5, hip_y + 11)
        b_foot = (hip_x - 6, 68.0)
        f_knee = (hip_x + 5, hip_y + 11)
        f_foot = (hip_x + 6, 69.0)

    # 1. Back leg & shoe
    if role == "hero":
        silver = (212, 222, 236, 255)
        silver_hi = (244, 248, 255, 255)
        image.capsule(hip_x - 2, hip_y, b_knee[0], b_knee[1], 3.3, 2.7, skin_lo, skin)
        image.capsule(b_knee[0], b_knee[1], b_foot[0], b_foot[1], 2.5, 2.0, silver, silver_hi)
        image.capsule(b_foot[0] - 1, b_foot[1], b_foot[0] + 3, b_foot[1] + 1, 2.1, 1.9, jacket_lo)
    else:
        image.capsule(hip_x - 2, hip_y, b_knee[0], b_knee[1], 3.8 * scale_w, 3.2 * scale_w, pants_lo, pants_mid)
        image.capsule(b_knee[0], b_knee[1], b_foot[0], b_foot[1], 3.0 * scale_w, 2.4 * scale_w, pants_lo, pants_mid)
        image.capsule(b_foot[0] - 1, b_foot[1], b_foot[0] + 4, b_foot[1] + 1, 2.5, 2.2, shoe)
        image.rect(int(b_foot[0] - 2), int(b_foot[1] + 2), 8, 2, shoe_sole)

    # 2. Back arm (behind torso)
    b_sh = (sh_x - 5 * scale_w, sh_y + 2)
    b_elb = (b_sh[0] - 3, b_sh[1] + 7)
    b_hand = (b_elb[0] + 5, b_elb[1] - 2)
    if role == "hero":
        silver = (212, 222, 236, 255)
        image.capsule(b_sh[0], b_sh[1], b_elb[0], b_elb[1], 2.1, 1.8, skin_lo)
        image.capsule(b_elb[0], b_elb[1], b_hand[0], b_hand[1], 2.0, 1.9, silver)
    else:
        arm_col = skin if role == "bruiser" else jacket_lo
        image.capsule(b_sh[0], b_sh[1], b_elb[0], b_elb[1], 2.8 * scale_w, 2.4 * scale_w, arm_col)
        image.capsule(b_elb[0], b_elb[1], b_hand[0], b_hand[1], 2.3 * scale_w, 2.2, skin_lo)

    # 3. Torso (tapered V-shape from shoulders to waist; kunoichi tunic for hero)
    if role == "hero":
        image.capsule(sh_x, sh_y + 2, hip_x, hip_y - 2, 5.4, 4.0, jacket_mid, jacket_hi)
        # Tunic skirt panels with side slit
        image.capsule(hip_x - 2, hip_y - 1, hip_x - 4, hip_y + 9, 3.2, 2.6, jacket_lo)
        image.capsule(hip_x + 1, hip_y - 1, hip_x + 2, hip_y + 8, 2.8, 2.2, jacket_mid, jacket_hi)
        # Gold/crimson sash
        image.capsule(hip_x - 4, hip_y - 2, hip_x + 4, hip_y - 2, 1.5, 1.5, trim_mid, trim_hi)
    else:
        image.capsule(sh_x, sh_y + 2, hip_x, hip_y - 1, 7.2 * scale_w, 5.2 * scale_w, jacket_mid, jacket_hi)
        # Shirt / chest opening
        image.capsule(sh_x + 1, sh_y + 2, hip_x + 1, hip_y - 2, 2.6, 2.0, shirt_dark)
        if role == "bruiser":
            image.capsule(sh_x + 1, sh_y + 2, sh_x + 1, sh_y + 7, 2.6, 2.2, skin, skin_hi)
            image.rect(int(sh_x - 4), int(sh_y + 1), 2, 13, trim_mid)
            image.rect(int(sh_x + 4), int(sh_y + 1), 2, 13, trim_mid)
        elif role == "enforcer":
            image.capsule(sh_x - 6, sh_y + 1, sh_x - 3, sh_y + 3, 3.2, 2.6, trim_mid, trim_hi)
            image.capsule(sh_x + 4, sh_y + 1, sh_x + 7, sh_y + 3, 3.2, 2.6, trim_mid, trim_hi)
            image.rect(int(sh_x - 1), int(sh_y + 4), 4, 5, trim_hi)
        else:
            image.rect(int(sh_x - 2), int(sh_y + 2), 2, 10, trim_mid)
            image.rect(int(sh_x + 3), int(sh_y + 2), 2, 10, trim_mid)

    # 4. Front leg & shoe (then belt over waist)
    if role == "hero":
        silver = (212, 222, 236, 255)
        silver_hi = (244, 248, 255, 255)
        image.capsule(hip_x + 2, hip_y + 1, f_knee[0], f_knee[1], 3.4, 2.8, skin, skin_hi)
        image.capsule(f_knee[0], f_knee[1], f_foot[0], f_foot[1], 2.6, 2.1, silver, silver_hi)
        image.capsule(f_foot[0] - 1, f_foot[1], f_foot[0] + 4, f_foot[1] + 1, 2.2, 2.0, jacket_mid, jacket_hi)
    else:
        image.capsule(hip_x + 2, hip_y + 1, f_knee[0], f_knee[1], 3.8 * scale_w, 3.2 * scale_w, pants_mid, pants_hi)
        image.capsule(f_knee[0], f_knee[1], f_foot[0], f_foot[1], 3.1 * scale_w, 2.5 * scale_w, pants_mid, pants_hi)
        image.capsule(f_foot[0] - 1, f_foot[1], f_foot[0] + 4, f_foot[1] + 1, 2.6, 2.3, shoe)
        image.rect(int(f_foot[0] - 2), int(f_foot[1] + 2), 8, 2, shoe_sole)
        image.capsule(hip_x - 4 * scale_w, hip_y - 1, hip_x + 4 * scale_w, hip_y - 1, 1.6, 1.6, trim_mid, trim_hi)

    # 5. Neck & Head
    head_x = sh_x + 1
    head_y = sh_y - 9.0
    image.capsule(sh_x, sh_y, head_x, head_y + 4, 2.2 if role == "hero" else 2.6, 2.0 if role == "hero" else 2.4, skin_lo)
    image.capsule(head_x, head_y - 2, head_x, head_y + 3, 4.8 if role == "hero" else 5.2, 4.0 if role == "hero" else 4.4, skin, skin_hi)
    # Jaw shadow & expressive eye
    image.rect(int(head_x - 3), int(head_y + 4), 7, 2, skin_lo)
    image.rect(int(head_x + 2), int(head_y), 3, 2, (252, 248, 234, 255))
    image.set_pixel(int(head_x + 4), int(head_y), outline)
    image.set_pixel(int(head_x + 4), int(head_y + 1), outline)
    image.rect(int(head_x + 1), int(head_y - 2), 4, 1, hair_dark)

    if role == "hero":
        # Golden-orange high ponytail + silver/white hairband + framing bangs
        pony_mid = (232, 146, 52, 255)
        pony_hi = (255, 198, 96, 255)
        pony_lo = (182, 92, 34, 255)
        silver = (224, 232, 244, 255)
        sway = (frame % 2) * 1.5
        # Flowing high ponytail behind head
        image.capsule(head_x - 4, head_y - 5, head_x - 10, head_y - 1 + sway, 3.2, 2.6, pony_mid, pony_hi)
        image.capsule(head_x - 10, head_y - 1 + sway, head_x - 12, head_y + 6 + sway, 2.4, 1.4, pony_lo, pony_mid)
        # Crown & bangs
        image.capsule(head_x - 2, head_y - 4, head_x + 3, head_y - 4, 3.4, 3.0, pony_mid, pony_hi)
        image.capsule(head_x + 3, head_y - 3, head_x + 4, head_y, 1.4, 1.1, pony_hi)
        # Silver hairband tie
        image.rect(int(head_x - 5), int(head_y - 5), 4, 2, silver)
    elif role == "runner":
        # Tall punk mohawk
        image.capsule(head_x - 1, head_y - 4, head_x + 2, head_y - 10, 2.6, 1.6, trim_mid, trim_hi)
    elif role == "bruiser":
        # Shaved head, shades, goatee
        image.rect(int(head_x + 1), int(head_y - 2), 5, 3, (28, 30, 44, 255))
        image.set_pixel(int(head_x + 2), int(head_y - 1), (110, 130, 168, 255))
        image.rect(int(head_x + 1), int(head_y + 4), 4, 2, hair_dark)
    elif role == "enforcer":
        # Helmet + glowing cyan visor
        image.capsule(head_x - 1, head_y - 4, head_x + 2, head_y - 5, 4.2, 3.8, jacket_lo, jacket_hi)
        image.rect(int(head_x), int(head_y - 2), 6, 3, (48, 214, 236, 255))
        image.rect(int(head_x + 1), int(head_y - 2), 2, 1, (206, 252, 255, 255))

    # 6. Front arm (punching / guarding; bare upper arm + silver bracer for hero)
    f_sh = (sh_x + 4 * scale_w, sh_y + 2)
    if role == "hero":
        silver = (212, 222, 236, 255)
        silver_hi = (244, 248, 255, 255)
        if action in ("attack1", "attack2", "attack3", "jumpattack") and frame == 1:
            reach = 19 if action == "attack3" else 15
            punch_y = f_sh[1] + (2 if action == "jumpattack" else -1)
            f_hand = (f_sh[0] + reach, punch_y)
            image.capsule(f_sh[0], f_sh[1], f_sh[0] + 6, punch_y, 2.3, 2.0, skin, skin_hi)
            image.capsule(f_sh[0] + 6, punch_y, f_hand[0] - 2, f_hand[1], 2.2, 2.0, silver, silver_hi)
            image.capsule(f_hand[0] - 1, f_hand[1], f_hand[0] + 2, f_hand[1], 2.6, 2.4, skin, skin_hi)
        else:
            f_elb = (f_sh[0] + 1, f_sh[1] + 6)
            f_hand = (f_elb[0] + 5, f_elb[1] - 3)
            image.capsule(f_sh[0], f_sh[1], f_elb[0], f_elb[1], 2.2, 1.9, skin, skin_hi)
            image.capsule(f_elb[0], f_elb[1], f_hand[0] - 1, f_hand[1], 2.1, 2.0, silver, silver_hi)
            image.capsule(f_hand[0], f_hand[1], f_hand[0] + 1, f_hand[1], 2.1, 2.0, skin, skin_hi)
    else:
        sleeve_col = skin if role == "bruiser" else jacket_mid
        sleeve_hi = skin_hi if role == "bruiser" else jacket_hi
        if action in ("attack1", "attack2", "attack3", "jumpattack") and frame == 1:
            reach = 19 if action == "attack3" else 15
            punch_y = f_sh[1] + (2 if action == "jumpattack" else -1)
            f_hand = (f_sh[0] + reach, punch_y)
            image.capsule(f_sh[0], f_sh[1], f_sh[0] + 6, punch_y, 3.0 * scale_w, 2.6, sleeve_col, sleeve_hi)
            image.capsule(f_sh[0] + 6, punch_y, f_hand[0], f_hand[1], 2.5, 2.3, skin, skin_hi)
            image.capsule(f_hand[0] - 1, f_hand[1], f_hand[0] + 2, f_hand[1], 3.0, 2.8, skin_lo)
        else:
            f_elb = (f_sh[0] + 1, f_sh[1] + 6)
            f_hand = (f_elb[0] + 5, f_elb[1] - 3)
            image.capsule(f_sh[0], f_sh[1], f_elb[0], f_elb[1], 2.9 * scale_w, 2.5 * scale_w, sleeve_col, sleeve_hi)
            image.capsule(f_elb[0], f_elb[1], f_hand[0], f_hand[1], 2.4, 2.3, skin, skin_hi)

    if action == "pain":
        image.capsule(head_x - 7, head_y, head_x - 5, head_y + 4, 1.4, 1.0, trim_hi)

    image.add_outline(outline)
    return image


def write_actor_set(name: str, palette: dict[str, object]) -> None:
    if name in ("hero", "runner", "bruiser", "enforcer") and (DATA / "chars" / name / "idle_0.png").exists():
        return
    actions = {
        "idle": 2,
        "walk": 4,
        "attack1": 3,
        "attack2": 3,
        "attack3": 3,
        "jump": 2,
        "jumpattack": 3,
        "pain": 2,
        "fall": 2,
        "rise": 2,
        "death": 2,
        "spawn": 1,
    }
    if name == "hero":
        actions["kick"] = 3
    for action, count in actions.items():
        for frame in range(count):
            image = draw_actor(
                action,
                frame,
                palette["jacket"],
                palette["trim"],
                palette["pants"],
                palette["build"],
                palette["detail"],
                role=name,
            )
            if name == "runner":
                scaled = Image(112, 112)
                for dy in range(112):
                    sy = round((dy - 106) / 1.6 + 70)
                    if 0 <= sy < image.height:
                        for dx in range(112):
                            sx = round((dx - 56) / 1.6 + 32)
                            if 0 <= sx < image.width:
                                start = (sy * image.width + sx) * 4
                                color = tuple(image.pixels[start:start + 4])
                                if color[3] > 0:
                                    scaled.set_pixel(dx, dy, color)
                image = scaled
            image.save(DATA / "chars" / name.lower() / f"{action}_{frame}.png")


def make_city() -> None:
    bg_path = DATA / "bgs" / "night_district.png"
    if not bg_path.exists():
        sky = Image(320, 240, (18, 24, 48, 255))
        # Distant glow and stars.
        for x, y, color in [
            (20, 31, (95, 186, 221, 255)), (71, 52, (154, 90, 193, 255)),
            (244, 37, (88, 194, 210, 255)), (284, 65, (230, 95, 129, 255)),
        ]:
            sky.rect(x, y, 2, 2, color)
        buildings = [
            (0, 75, 42, 99, (29, 40, 68, 255)),
            (31, 56, 46, 118, (35, 44, 72, 255)),
            (69, 88, 40, 86, (26, 35, 62, 255)),
            (105, 42, 58, 132, (34, 39, 68, 255)),
            (157, 72, 45, 102, (29, 43, 68, 255)),
            (196, 51, 55, 123, (38, 42, 72, 255)),
            (245, 84, 39, 90, (27, 39, 66, 255)),
            (278, 62, 42, 112, (39, 39, 66, 255)),
        ]
        for index, (x, y, width, height, color) in enumerate(buildings):
            sky.rect(x, y, width, height, (12, 17, 34, 255))
            sky.rect(x + 2, y + 2, width - 4, height - 2, color)
            sky.rect(x + 4, y + 5, width - 8, 2, (76, 81, 112, 255))
            for wy in range(y + 13, y + height - 8, 13):
                for wx in range(x + 6, x + width - 5, 11):
                    tint = (242, 165, 95, 255) if (wx + wy + index) % 3 else (86, 194, 211, 255)
                    sky.rect(wx, wy, 4, 5, tint)
            if index in (1, 4, 6):
                sky.rect(x + 8, y + 33, width - 16, 8, (143, 55, 120, 255))
                sky.rect(x + 11, y + 36, width - 22, 2, (255, 193, 101, 255))

        # Distant storefronts, sidewalk, and road beneath the walkable panel.
        sky.rect(0, 150, 320, 19, (38, 42, 59, 255))
        sky.rect(0, 154, 320, 3, (70, 78, 95, 255))
        sky.rect(0, 169, 320, 71, (24, 28, 41, 255))
        sky.rect(0, 172, 320, 4, (68, 68, 81, 255))
        sky.rect(0, 204, 320, 2, (44, 47, 61, 255))
        for x in range(8, 320, 37):
            sky.rect(x, 221, 19, 2, (55, 59, 73, 255))
        sky.save(bg_path)

    # Three detailed 16-bit street-level panel variants with transparent upper sky.
    def build_street_panel(variant: str) -> Image:
        panel = Image(320, 244)
        trim_dark = (16, 18, 30, 255)
        brick_a = (58, 38, 52, 255)
        brick_b = (44, 34, 49, 255)
        brick_hi = (84, 55, 70, 255)
        brick_lo = (39, 26, 38, 255)
        mortar = (28, 21, 34, 255)
        metal = (58, 66, 88, 255)
        metal_hi = (102, 114, 142, 255)
        metal_lo = (36, 42, 58, 255)
        neon_cyan = (66, 224, 236, 255)
        neon_pink = (232, 76, 148, 255)
        neon_amber = (255, 198, 92, 255)
        win_warm = (242, 188, 104, 255)
        win_warm_hi = (255, 228, 162, 255)
        win_cool = (48, 126, 158, 255)

        def draw_brick_wall(x0: int, y0: int, w: int, h: int, base: tuple[int, int, int, int]) -> None:
            panel.rect(x0, y0, w, h, trim_dark)
            panel.rect(x0 + 1, y0 + 2, w - 2, h - 2, base)
            # Cornice ledge with 3-tone bevel & under-shadow
            panel.rect(x0, y0, w, 2, metal_hi)
            panel.rect(x0, y0 + 2, w, 2, metal)
            panel.rect(x0, y0 + 4, w, 2, trim_dark)
            for by in range(y0 + 9, y0 + h - 2, 7):
                panel.rect(x0 + 2, by, w - 4, 1, mortar)
                offset = 6 if ((by // 7) % 2) else 0
                for bx in range(x0 + 4 + offset, x0 + w - 4, 12):
                    panel.rect(bx, by - 6, 1, 6, mortar)
                    if (bx + by) % 5 == 0:
                        panel.rect(bx + 2, by - 5, 7, 3, brick_hi)
                    elif (bx + by) % 7 == 0:
                        panel.rect(bx + 2, by - 5, 6, 3, brick_lo)
            # Ground-edge damp grime
            panel.rect(x0 + 1, y0 + h - 4, w - 2, 4, brick_lo)

        if variant == "a":
            # Left: ARCADE storefront with glowing cabinets inside; Right: shuttered garage & streetlamp
            draw_brick_wall(0, 78, 196, 76, brick_a)
            draw_brick_wall(196, 88, 124, 66, brick_b)
            # Neon ARCADE marquee with double frame + glow
            panel.rect(20, 87, 100, 20, trim_dark)
            panel.rect(22, 89, 96, 16, (24, 20, 44, 255))
            panel.rect(22, 89, 96, 1, neon_pink)
            panel.rect(22, 104, 96, 1, neon_pink)
            panel.rect(22, 89, 1, 16, neon_pink)
            panel.rect(117, 89, 1, 16, neon_pink)
            panel.pixel_text("ARCADE", 34, 94, neon_cyan, 1)
            # Display window showing 2 arcade cabinets + CRT screens
            panel.rect(16, 112, 84, 38, trim_dark)
            panel.rect(19, 115, 78, 32, (20, 32, 52, 255))
            for cx, crt_c in ((26, neon_cyan), (60, neon_pink)):
                panel.rect(cx, 122, 18, 25, (36, 42, 66, 255))
                panel.rect(cx + 2, 124, 14, 4, crt_c)
                panel.rect(cx + 3, 130, 12, 8, win_cool)
                panel.rect(cx + 1, 139, 16, 2, metal_hi)
            # Glass reflection streaks
            panel.rect(22, 117, 10, 2, (92, 152, 182, 255))
            panel.rect(82, 117, 10, 2, (92, 152, 182, 255))
            # Entrance door + OPEN neon sign
            panel.rect(108, 111, 38, 43, trim_dark)
            panel.rect(111, 114, 32, 40, (34, 38, 56, 255))
            panel.rect(114, 117, 26, 16, win_warm)
            panel.rect(116, 119, 22, 4, win_warm_hi)
            panel.pixel_text("OPEN", 116, 125, neon_pink, 1)
            panel.rect(138, 136, 3, 5, neon_amber)
            # Wall poster + pipe on brick wall
            panel.rect(158, 116, 20, 26, trim_dark)
            panel.rect(160, 118, 16, 22, (162, 64, 88, 255))
            panel.rect(162, 121, 12, 6, neon_amber)
            panel.rect(192, 82, 3, 72, metal_lo)
            # Shuttered garage on right building
            panel.rect(210, 108, 70, 46, trim_dark)
            for sy in range(111, 152, 5):
                panel.rect(213, sy, 64, 3, metal)
                panel.rect(213, sy, 64, 1, metal_hi)
            # Streetlamp post + warm glow
            panel.rect(294, 62, 4, 92, metal_hi)
            panel.rect(293, 146, 6, 8, metal_lo)
            panel.rect(287, 60, 18, 6, trim_dark)
            panel.rect(289, 64, 14, 5, neon_amber)
            panel.rect(291, 65, 10, 2, win_warm_hi)
        elif variant == "b":
            # Left: 24H DINER with 3D striped awning & booth silhouettes; Right: corner shop + AC
            draw_brick_wall(0, 82, 214, 72, brick_b)
            draw_brick_wall(214, 76, 106, 78, brick_a)
            # 3D striped awning with valance shadow
            for ax in range(12, 180, 12):
                stripe_c = (186, 52, 72, 255) if ((ax // 12) % 2 == 0) else (232, 220, 200, 255)
                stripe_lo = (132, 34, 52, 255) if ((ax // 12) % 2 == 0) else (178, 166, 148, 255)
                panel.rect(ax, 104, 12, 9, stripe_c)
                panel.rect(ax, 113, 12, 4, stripe_lo)
            panel.rect(12, 117, 168, 3, trim_dark)
            # 24H neon sign
            panel.rect(16, 87, 94, 15, trim_dark)
            panel.rect(18, 89, 90, 11, (38, 22, 36, 255))
            panel.pixel_text("24H DINER", 24, 91, neon_amber, 1)
            # Warm diner windows with booth silhouettes
            for wx in (20, 74, 128):
                panel.rect(wx, 121, 44, 26, trim_dark)
                panel.rect(wx + 2, 123, 40, 22, win_warm)
                panel.rect(wx + 4, 125, 36, 4, win_warm_hi)
                panel.rect(wx + 6, 136, 10, 9, (124, 72, 48, 255))
                panel.rect(wx + 28, 136, 10, 9, (124, 72, 48, 255))
                panel.rect(wx + 16, 139, 12, 6, (94, 54, 42, 255))
            # Right corner shop + rooftop AC unit + vent pipe
            panel.rect(228, 88, 26, 16, trim_dark)
            panel.rect(230, 90, 22, 12, metal_hi)
            panel.rect(233, 93, 10, 7, metal_lo)
            panel.rect(256, 94, 18, 3, metal)
            panel.rect(224, 114, 78, 40, trim_dark)
            panel.rect(227, 117, 72, 37, (28, 34, 52, 255))
            panel.rect(232, 121, 28, 18, win_cool)
            panel.rect(234, 123, 24, 3, neon_cyan)
            panel.rect(266, 121, 26, 33, (44, 50, 72, 255))
            panel.rect(269, 124, 20, 14, win_warm)
            # Fire hydrant on sidewalk edge
            panel.rect(194, 140, 10, 15, trim_dark)
            panel.rect(196, 142, 6, 11, (202, 52, 64, 255))
            panel.rect(193, 145, 12, 3, (230, 82, 92, 255))
            panel.rect(197, 139, 4, 3, metal_hi)
        else:
            # Variant c: METRO club/warehouse + chain-link alley fence & overflowing dumpster
            draw_brick_wall(0, 80, 142, 74, brick_a)
            # Open alley gap (x=142..196) showing skyline behind chain-link fence
            panel.rect(142, 128, 54, 26, trim_dark)
            panel.rect(142, 128, 54, 2, metal_hi)
            for fx in range(145, 195, 6):
                panel.rect(fx, 130, 1, 24, metal)
                panel.rect(fx + 3, 134, 1, 18, metal_lo)
            draw_brick_wall(196, 78, 124, 76, brick_b)
            # METRO neon sign
            panel.rect(208, 87, 80, 17, trim_dark)
            panel.rect(210, 89, 76, 13, (20, 32, 48, 255))
            panel.rect(210, 89, 76, 1, neon_cyan)
            panel.rect(210, 101, 76, 1, neon_cyan)
            panel.pixel_text("METRO", 222, 92, neon_cyan, 1)
            # Roll-up shutters on both buildings
            for sx, sw in ((16, 86), (212, 88)):
                panel.rect(sx, 110, sw, 44, trim_dark)
                for sy in range(113, 152, 5):
                    panel.rect(sx + 3, sy, sw - 6, 3, metal)
                    panel.rect(sx + 3, sy, sw - 6, 1, metal_hi)
            # Graffiti / flyer poster on left wall
            panel.rect(112, 118, 20, 22, trim_dark)
            panel.rect(114, 120, 16, 18, (64, 98, 134, 255))
            panel.rect(116, 123, 12, 4, neon_pink)
            # Dumpster by the alley fence
            panel.rect(150, 135, 34, 19, trim_dark)
            panel.rect(152, 138, 30, 15, (52, 82, 74, 255))
            panel.rect(150, 134, 34, 4, metal_hi)
            panel.rect(155, 141, 24, 2, (36, 58, 52, 255))

        # Sidewalk (y=154..173) with curb highlight, bevel, and slab joints
        panel.rect(0, 154, 320, 20, (54, 59, 78, 255))
        panel.rect(0, 154, 320, 2, (98, 106, 128, 255))
        panel.rect(0, 169, 320, 4, (82, 88, 106, 255))
        panel.rect(0, 173, 320, 2, (18, 20, 32, 255))
        for sx in range(0, 320, 40):
            panel.rect(sx, 155, 1, 18, (36, 40, 56, 255))
            panel.rect(sx + 1, 156, 1, 13, (68, 74, 96, 255))

        # Asphalt road (y=174..243) with texture, lane dividers, and neon puddle sheen
        panel.rect(0, 175, 320, 69, (24, 27, 40, 255))
        panel.rect(0, 175, 320, 3, (16, 18, 28, 255))
        for gx in range(6, 320, 29):
            panel.rect(gx, 188 + (gx % 7), 3, 1, (36, 40, 56, 255))
            panel.rect((gx + 14) % 316, 218 + (gx % 5), 4, 1, (36, 40, 56, 255))
        for dx in range(10, 320, 48):
            panel.rect(dx, 206, 22, 3, (108, 102, 74, 255))
        if variant == "a":
            panel.ellipse(42, 186, 32, 6, (34, 52, 76, 255))
            panel.rect(48, 188, 18, 1, (66, 168, 198, 255))
        elif variant == "b":
            panel.rect(108, 176, 24, 6, trim_dark)
            for gx in range(111, 130, 4):
                panel.rect(gx, 177, 2, 4, metal_hi)
            panel.ellipse(210, 220, 28, 6, (56, 34, 54, 255))
            panel.rect(216, 222, 14, 1, (186, 72, 128, 255))
        elif variant == "c":
            panel.ellipse(156, 194, 26, 10, (42, 46, 62, 255))
            panel.ellipse(160, 196, 18, 6, (62, 68, 88, 255))
        return panel

    for variant, filename in (("a", "street_panel.png"), ("b", "street_panel_b.png"), ("c", "street_panel_c.png")):
        target = DATA / "bgs" / filename
        if not target.exists():
            build_street_panel(variant).save(target)


def make_flash() -> None:
    # 3-frame 44x44 hollow-center arcade hit spark (sharp curved yellow/white spikes, open center)
    white = (255, 255, 245, 255)
    yellow = (255, 224, 56, 255)
    amber = (224, 136, 24, 255)
    outline = (36, 22, 18, 255)
    for frame in range(3):
        img = Image(44, 44)
        cx, cy = 22, 22
        inner_r = (6, 9, 13)[frame]
        outer_r = (17, 20, 19)[frame]
        num_spikes = 5
        rot = 0.25 if frame == 1 else (0.45 if frame == 2 else 0.0)
        for py in range(44):
            for px in range(44):
                dx, dy = px - cx, py - cy
                dist = math.hypot(dx, dy)
                if dist < inner_r - 2 or dist > outer_r + 1:
                    continue
                ang = math.atan2(dy, dx) + rot
                # Starburst modulation: sharp concave arcs between 5 spikes
                sector = abs(((ang / (2 * math.pi)) * num_spikes) % 1.0 - 0.5) * 2.0
                tip_reach = inner_r + (outer_r - inner_r) * (sector ** 2.2)
                ring_edge = inner_r + (outer_r - inner_r) * 0.22 * (1.0 - sector)
                if ring_edge <= dist <= tip_reach:
                    if dist > tip_reach - 2.2 and sector > 0.65:
                        img.set_pixel(px, py, white)
                    elif dist > tip_reach - 1.5 or dist < ring_edge + 1.2:
                        img.set_pixel(px, py, amber)
                    else:
                        img.set_pixel(px, py, yellow)
        img.add_outline(outline)
        img.save(DATA / "chars" / "flash" / f"idle_{frame}.png")


def make_logo() -> None:
    logo_path = DATA / "bgs" / "logo.png"
    if logo_path.exists():
        return
    image = Image(320, 240, (13, 18, 35, 255))
    for x, y, width, height in [
        (0, 86, 48, 87), (39, 64, 55, 109), (86, 94, 42, 79),
        (123, 55, 58, 118), (176, 82, 49, 91), (218, 68, 53, 105),
        (263, 96, 57, 77),
    ]:
        image.rect(x, y, width, height, (24, 32, 58, 255))
        for wx in range(x + 7, min(x + width - 5, 320), 14):
            for wy in range(y + 12, y + height - 5, 17):
                image.rect(wx, wy, 4, 6, (210, 145, 89, 255) if (wx + wy) % 3 else (69, 176, 202, 255))
    image.rect(0, 172, 320, 68, (23, 28, 43, 255))
    image.rect(0, 174, 320, 3, (75, 78, 95, 255))
    for x in range(14, 320, 54):
        image.rect(x, 205, 24, 2, (51, 57, 74, 255))
    glyphs = {
        "M": ("101", "111", "111", "101", "101"),
        "E": ("111", "100", "110", "100", "111"),
        "T": ("111", "010", "010", "010", "010"),
        "R": ("110", "101", "110", "101", "101"),
        "O": ("111", "101", "101", "101", "111"),
        "V": ("101", "101", "101", "101", "010"),
        "I": ("111", "010", "010", "010", "111"),
        "C": ("111", "100", "100", "100", "111"),
        "9": ("111", "101", "111", "001", "111"),
        "4": ("101", "101", "111", "001", "001"),
    }

    def text(value: str, x: int, y: int, scale: int, color: tuple[int, int, int, int]) -> None:
        cursor = x
        for letter in value:
            if letter == " ":
                cursor += scale * 2
                continue
            for row, bits in enumerate(glyphs[letter]):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        image.rect(cursor + column * scale, y + row * scale, scale, scale, color)
            cursor += scale * 4

    text("METRO VICE", 80, 91, 4, (255, 218, 139, 255))
    text("94", 148, 121, 4, (239, 103, 115, 255))
    image.rect(90, 151, 140, 3, (91, 199, 210, 255))
    image.save(DATA / "bgs" / "logo.png")


def make_title() -> None:
    title_path = DATA / "bgs" / "title.png"
    titleb_path = DATA / "bgs" / "titleb.png"
    if title_path.exists() and titleb_path.exists():
        return
    image = Image(320, 240, (13, 18, 35, 255))
    for x, y, width, height in [
        (0, 78, 43, 94), (35, 60, 52, 112), (82, 91, 47, 81),
        (123, 53, 53, 119), (170, 79, 54, 93), (218, 64, 51, 108),
        (263, 87, 57, 85),
    ]:
        image.rect(x, y, width, height, (25, 33, 59, 255))
        for wx in range(x + 7, min(x + width - 5, 320), 14):
            for wy in range(y + 12, y + height - 5, 17):
                image.rect(wx, wy, 4, 6, (202, 139, 89, 255) if (wx + wy) % 3 else (69, 176, 202, 255))
    image.rect(0, 173, 320, 67, (20, 25, 40, 255))
    image.rect(0, 174, 320, 3, (75, 78, 95, 255))
    glyphs = {
        "M": ("101", "111", "111", "101", "101"),
        "E": ("111", "100", "110", "100", "111"),
        "T": ("111", "010", "010", "010", "010"),
        "R": ("110", "101", "110", "101", "101"),
        "O": ("111", "101", "101", "101", "111"),
        "V": ("101", "101", "101", "101", "010"),
        "I": ("111", "010", "010", "010", "111"),
        "C": ("111", "100", "100", "100", "111"),
        "9": ("111", "101", "111", "001", "111"),
        "4": ("101", "101", "111", "001", "001"),
    }

    def text(value: str, x: int, y: int, scale: int, color: tuple[int, int, int, int]) -> None:
        cursor = x
        for letter in value:
            if letter == " ":
                cursor += scale * 2
                continue
            for row, bits in enumerate(glyphs[letter]):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        image.rect(cursor + column * scale, y + row * scale, scale, scale, color)
            cursor += scale * 4

    text("METRO VICE", 104, 25, 3, (255, 218, 139, 255))
    text("94", 148, 46, 3, (239, 103, 115, 255))
    image.rect(116, 68, 88, 2, (91, 199, 210, 255))
    image.save(DATA / "bgs" / "title.png")
    image.save(DATA / "bgs" / "titleb.png")


def main() -> None:
    make_font()
    make_music()
    make_sound_effects()
    write_actor_set("hero", {
        "jacket": (226, 91, 67), "trim": (255, 206, 105),
        "pants": (45, 97, 128), "build": "slim", "detail": "band",
    })
    write_actor_set("runner", {
        "jacket": (63, 177, 158), "trim": (255, 205, 99),
        "pants": (51, 61, 92), "build": "slim", "detail": "band",
    })
    write_actor_set("bruiser", {
        "jacket": (111, 82, 174), "trim": (229, 96, 106),
        "pants": (62, 53, 75), "build": "wide", "detail": "none",
    })
    write_actor_set("enforcer", {
        "jacket": (195, 133, 59), "trim": (92, 197, 215),
        "pants": (49, 69, 98), "build": "wide", "detail": "visor",
    })
    make_flash()
    make_city()
    make_logo()
    make_title()


if __name__ == "__main__":
    main()
