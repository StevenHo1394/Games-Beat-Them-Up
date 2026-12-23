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
    image = Image(128, 128)
    glyph_color = (244, 245, 249, 255)
    # OpenBOR reserves palette index zero for transparency.
    image.rect(1, 1, 1, 1, glyph_color)
    for character, glyph in FONT_GLYPHS.items():
        for code in (ord(character), ord(character.lower())):
            cell_x = (code % 16) * 8
            cell_y = (code // 16) * 8
            for row, bits in enumerate(glyph):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        image.rect(cell_x + 1 + column, cell_y + row, 1, 1, glyph_color)
    image.save(DATA / "sprites" / "font.png")


def write_wav(path: Path, samples: list[float]) -> None:
    peak = max((abs(sample) for sample in samples), default=0.0)
    gain = min(1.0, 0.8 / peak) if peak else 1.0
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
    bpm = 100
    beat = 60 / bpm
    bars = 8
    samples = [0.0] * round(beat * 4 * bars * SAMPLE_RATE)
    roots = (45, 41, 48, 43)
    scale = (0, 3, 5, 7, 10, 12, 15, 17)

    def frequency(note: int) -> float:
        return 440 * 2 ** ((note - 69) / 12)

    def tone(start: float, duration: float, note: int, volume: float, harmonics: tuple[float, ...]) -> None:
        begin = round(start * SAMPLE_RATE)
        length = min(round(duration * SAMPLE_RATE), len(samples) - begin)
        if length <= 0:
            return
        base = frequency(note)
        for frame in range(length):
            seconds = frame / SAMPLE_RATE
            attack = min(1.0, seconds * 45)
            release = min(1.0, (duration - seconds) * 8)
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
            envelope = math.exp(-seconds * (15 if low_tone else 24))
            noise = rng.uniform(-1.0, 1.0)
            if low_tone:
                phase += 2 * math.pi * max(35, low_tone - seconds * 85) / SAMPLE_RATE
                noise = noise * 0.15 + math.sin(phase)
            samples[begin + frame] += noise * volume * envelope

    for bar_index in range(bars):
        root = roots[bar_index % len(roots)]
        start = bar_index * 4 * beat
        for chord_tone in (root + 12, root + 16, root + 19):
            tone(start, 4 * beat * 0.92, chord_tone, 0.075, (1.0, 0.18))

        for step in range(8):
            note = root + 24 + scale[(step + bar_index) % len(scale)]
            tone(start + step * beat / 2, beat * 0.36, note, 0.09, (1.0, 0.24, 0.08))

        for count in range(4):
            beat_start = start + count * beat
            tone(beat_start, beat * 0.72, root - 12, 0.22, (1.0, 0.2))
            if count in (0, 2):
                noise_hit(beat_start, 0.2, 0.35, bar_index * 8 + count, 95)
            else:
                noise_hit(beat_start, 0.14, 0.18, bar_index * 8 + count)
            for subdivision in range(2):
                noise_hit(
                    beat_start + subdivision * beat / 2,
                    0.035,
                    0.045 if subdivision == 0 else 0.03,
                    100 + bar_index * 16 + count * 2 + subdivision,
                )

    music_path = DATA / "music" / "night_drive.wav"
    write_wav(music_path, samples)
    (DATA / "music" / "remix.wav").write_bytes(music_path.read_bytes())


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
        write_wav(DATA / "sounds" / filename, samples)


def draw_actor(
    action: str,
    frame: int,
    jacket: tuple[int, int, int],
    trim: tuple[int, int, int],
    pants: tuple[int, int, int],
    build: str,
    detail: str,
) -> Image:
    image = Image(64, 76)
    outline = (23, 22, 37, 255)
    skin = (244, 184, 137, 255)
    jacket_color = (*jacket, 255)
    trim_color = (*trim, 255)
    pants_color = (*pants, 255)
    shoe = (39, 39, 55, 255)

    bob = [0, -1, 0, 1][frame % 4] if action in ("idle", "walk") else 0
    crouch = 8 if action in ("fall", "rise") else 0
    lean = 3 if action == "pain" else 0
    jump = 7 if action in ("jump", "jumpattack") else 0
    top = 5 + bob + crouch - jump
    torso_width = 34 if build == "wide" else 28
    torso_x = (64 - torso_width) // 2
    leg_shift = 0
    if action == "walk":
        leg_shift = [-4, 0, 4, 0][frame % 4]
    elif action == "jump":
        leg_shift = -3 if frame % 2 == 0 else 3
    elif action == "jumpattack":
        leg_shift = 9

    image.ellipse(9, 68, 46, 7, (12, 13, 24, 100))

    # Legs and shoes.
    image.rect(17, 44 + bob + crouch - jump, 30, 23, outline)
    image.rect(20, 47 + bob + crouch - jump, 10, 17, pants_color)
    image.rect(34, 47 + bob + crouch - jump, 10, 17, pants_color)
    image.rect(17 + leg_shift, 61 + bob + crouch - jump, 15, 6, outline)
    image.rect(34 - leg_shift, 61 + bob + crouch - jump, 15, 6, outline)
    image.rect(16 + leg_shift, 65 + bob + crouch - jump, 16, 5, shoe)
    image.rect(34 - leg_shift, 65 + bob + crouch - jump, 17, 5, shoe)
    image.rect(20, 53 + bob + crouch - jump, 4, 6, trim_color)
    image.rect(39, 53 + bob + crouch - jump, 4, 6, trim_color)

    # Torso, shoulders, and arms.
    image.rect(torso_x - 3, 23 + top + lean, torso_width + 6, 26, outline)
    image.rect(torso_x, 25 + top + lean, torso_width, 22, jacket_color)
    image.rect(torso_x + 3, 25 + top + lean, 5, 21, trim_color)
    image.rect(torso_x + torso_width - 7, 26 + top + lean, 4, 20, trim_color)
    image.rect(torso_x + 9, 27 + top + lean, torso_width - 18, 5, (*jacket, 255))

    arm_y = 27 + top + lean
    image.rect(torso_x - 7, arm_y, 10, 19, outline)
    image.rect(torso_x - 5, arm_y + 3, 7, 14, jacket_color)
    if action in ("attack1", "attack2", "attack3", "jumpattack") and frame == 1:
        image.rect(torso_x + torso_width - 1, arm_y + 1, 15, 9, outline)
        image.rect(torso_x + torso_width + 2, arm_y + 3, 14, 5, skin)
        image.rect(torso_x + torso_width + 13, arm_y + 1, 8, 9, trim_color)
    else:
        image.rect(torso_x + torso_width - 2, arm_y, 10, 20, outline)
        image.rect(torso_x + torso_width, arm_y + 3, 7, 14, jacket_color)
        image.rect(torso_x + torso_width - 1, arm_y + 15, 9, 6, skin)

    # Head, hair, and facial details.
    head_x = 23 - lean
    image.rect(head_x - 2, 7 + top, 22, 20, outline)
    image.rect(head_x + 1, 9 + top, 17, 16, skin)
    image.rect(head_x - 1, 6 + top, 20, 8, outline)
    image.rect(head_x + 2, 7 + top, 16, 5, trim_color if detail == "band" else outline)
    image.rect(head_x + 12, 15 + top, 3, 2, (255, 248, 218, 255))
    image.rect(head_x + 15, 16 + top, 2, 2, outline)
    image.rect(head_x + 1, 20 + top, 16, 4, skin)

    if detail == "visor":
        image.rect(head_x - 2, 13 + top, 23, 5, (56, 202, 221, 255))
        image.rect(head_x + 1, 14 + top, 4, 2, (202, 251, 255, 255))
    elif detail == "band":
        image.rect(head_x - 2, 11 + top, 21, 4, trim_color)

    # A different attack silhouette gives the final combo hit a kick.
    if action in ("attack3", "jumpattack") and frame == 2:
        image.rect(37, 38 + top, 17, 9, outline)
        image.rect(48, 36 + top, 13, 8, pants_color)
        image.rect(57, 35 + top, 7, 9, shoe)

    if action == "fall":
        image.rect(11, 54, 43, 10, outline)
        image.rect(14, 56, 35, 6, jacket_color)
    elif action == "pain":
        image.rect(9, 29 + top, 10, 18, trim_color)

    return image


def write_actor_set(name: str, palette: dict[str, object]) -> None:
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
            )
            image.save(DATA / "chars" / name.lower() / f"{action}_{frame}.png")


def make_city() -> None:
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
    sky.save(DATA / "bgs" / "night_district.png")

    # The transparent upper half lets characters move in front of the skyline.
    panel = Image(320, 244)
    panel.rect(0, 154, 320, 20, (46, 51, 68, 255))
    panel.rect(0, 154, 320, 3, (92, 100, 112, 255))
    panel.rect(0, 160, 320, 2, (34, 39, 54, 255))
    panel.rect(0, 174, 320, 70, (28, 31, 44, 255))
    panel.rect(0, 174, 320, 3, (75, 76, 86, 255))
    panel.rect(0, 205, 320, 2, (43, 47, 60, 255))
    for x in range(5, 320, 44):
        panel.rect(x, 222, 20, 2, (55, 59, 73, 255))
    panel.save(DATA / "bgs" / "street_panel.png")


def make_exit() -> None:
    image = Image(64, 76)
    dark = (24, 22, 38, 255)
    image.ellipse(10, 68, 44, 6, (12, 13, 24, 100))
    image.rect(14, 12, 36, 56, dark)
    image.rect(18, 16, 28, 48, (239, 188, 95, 255))
    image.rect(22, 20, 20, 39, (75, 36, 68, 255))
    image.rect(25, 25, 14, 34, (33, 39, 59, 255))
    image.rect(22, 20, 20, 3, (255, 223, 139, 255))
    glyphs = {
        "E": ("111", "100", "110", "100", "111"),
        "X": ("101", "101", "010", "101", "101"),
        "I": ("111", "010", "010", "010", "111"),
        "T": ("111", "010", "010", "010", "010"),
    }
    text = "EXIT"
    for index, letter in enumerate(text):
        for y, row in enumerate(glyphs[letter]):
            for x, pixel in enumerate(row):
                if pixel == "1":
                    image.rect(12 + index * 11 + x * 2, 4 + y * 2, 2, 2, (255, 241, 205, 255))
    image.save(DATA / "chars" / "exit" / "idle_0.png")


def make_logo() -> None:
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
    make_exit()
    make_city()
    make_logo()
    make_title()


if __name__ == "__main__":
    main()
