import os
import tempfile
import colorsys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS = os.path.join(ROOT, "data", "chars")
SCRATCH = os.path.join(tempfile.gettempdir(), "metrovice94-stage3-scratch")
os.makedirs(SCRATCH, exist_ok=True)

def rgb_to_hsv_arr(rgb):
    arr = rgb.astype(np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    deltac = maxc - minc
    s = np.where(maxc > 0, deltac / np.maximum(maxc, 1e-6), 0.0)
    h = np.zeros_like(maxc)
    mask = deltac > 1e-6
    mr = mask & (maxc == r)
    mg = mask & (maxc == g)
    mb = mask & (maxc == b)
    h[mr] = ((g[mr] - b[mr]) / deltac[mr]) % 6.0
    h[mg] = ((b[mg] - r[mg]) / deltac[mg]) + 2.0
    h[mb] = ((r[mb] - g[mb]) / deltac[mb]) + 4.0
    h /= 6.0
    return h, s, v

def hsv_to_rgb_arr(h, s, v):
    h6 = (h % 1.0) * 6.0
    i = np.floor(h6).astype(np.int32)
    f = h6 - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    r = np.zeros_like(v)
    g = np.zeros_like(v)
    b = np.zeros_like(v)
    for k, (rk, gk, bk) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
        m = (i == k)
        r[m], g[m], b[m] = rk[m], gk[m], bk[m]
    return np.clip(np.dstack([r, g, b]) * 255.0, 0, 255).astype(np.uint8)

def is_skin_mask(h, s, v):
    # Warm human skin hue range (approx 0.03..0.11) with moderate saturation & medium-high value
    return (h >= 0.02) & (h <= 0.115) & (s >= 0.18) & (s <= 0.68) & (v >= 0.36)

def head_anchor(alpha):
    """Find top center of head for upright sprites; return (cx, top_y, width) or None if lying down."""
    ys, xs = np.where(alpha > 0)
    if len(ys) == 0:
        return None
    top_y = int(ys.min())
    bot_y = int(ys.max())
    h = bot_y - top_y + 1
    w = int(xs.max() - xs.min() + 1)
    if h < w * 0.85:
        return None  # lying down / KO frame
    head_band = np.where(alpha[top_y:top_y + max(8, int(h * 0.18)), :] > 0)
    if len(head_band[1]) == 0:
        return None
    cx = int(round(np.mean(head_band[1])))
    hw = int(head_band[1].max() - head_band[1].min() + 1)
    return cx, top_y, hw

def draw_conductor_cap(im, cx, top_y, size="small"):
    d = ImageDraw.Draw(im)
    if size == "boss":
        # Tall imposing navy & gold peaked train driver's cap (ENGINEER)
        y = max(1, top_y + 2)
        d.polygon([(cx - 15, y), (cx + 15, y), (cx + 17, y - 9), (cx - 17, y - 9)], fill=(22, 34, 68, 255), outline=(10, 14, 28, 255))
        d.rectangle([(cx - 14, y - 2), (cx + 14, y)], fill=(218, 178, 62, 255))  # gold hatband
        d.rectangle([(cx - 3, y - 7), (cx + 3, y - 3)], fill=(242, 206, 78, 255))  # gold crest badge
        d.polygon([(cx - 13, y + 1), (cx + 18, y + 1), (cx + 15, y + 4), (cx - 11, y + 4)], fill=(12, 16, 26, 255))  # glossy visor
    else:
        # Transit conductor peaked cap
        y = max(1, top_y + 2)
        d.polygon([(cx - 10, y), (cx + 10, y), (cx + 12, y - 6), (cx - 12, y - 6)], fill=(26, 42, 82, 255), outline=(10, 14, 28, 255))
        d.rectangle([(cx - 9, y - 2), (cx + 9, y)], fill=(218, 178, 62, 255))
        d.rectangle([(cx - 2, y - 5), (cx + 2, y - 3)], fill=(248, 214, 92, 255))
        d.line([(cx - 8, y + 1), (cx + 13, y + 1)], fill=(12, 16, 26, 255), width=2)

def draw_visor(im, cx, top_y, color=(60, 235, 255), glow=(190, 252, 255)):
    d = ImageDraw.Draw(im)
    vy = top_y + 10
    d.rectangle([(cx - 2, vy), (cx + 9, vy + 3)], fill=(16, 20, 32, 255))
    d.rectangle([(cx - 1, vy + 1), (cx + 8, vy + 2)], fill=color + (255,))
    d.point([(cx + 1, vy + 1), (cx + 6, vy + 1)], fill=glow + (255,))

def draw_welding_mask(im, cx, top_y):
    d = ImageDraw.Draw(im)
    my = top_y + 4
    d.rounded_rectangle([(cx - 8, my), (cx + 10, my + 16)], radius=3, fill=(56, 62, 70, 255), outline=(22, 26, 30, 255))
    d.rectangle([(cx - 3, my + 5), (cx + 8, my + 10)], fill=(26, 30, 36, 255))
    d.rectangle([(cx - 2, my + 6), (cx + 7, my + 9)], fill=(255, 176, 48, 255))  # amber welding lens

def draw_boss_epaulets(im, cx, top_y):
    d = ImageDraw.Draw(im)
    # Crisp gold train-driver shoulder epaulets & subtle crimson tie accent
    ey = top_y + 29
    d.rectangle([(cx - 22, ey), (cx - 11, ey + 4)], fill=(224, 184, 62, 255), outline=(80, 56, 16, 255))
    d.rectangle([(cx + 11, ey), (cx + 22, ey + 4)], fill=(224, 184, 62, 255), outline=(80, 56, 16, 255))

def build_variant(new_name, base_name, transform_fn, prop_fn=None, extra_frames=None):
    src_dir = os.path.join(CHARS, base_name)
    out_dir = os.path.join(CHARS, new_name)
    os.makedirs(out_dir, exist_ok=True)
    files = sorted(f for f in os.listdir(src_dir) if f.endswith(".png"))

    rgba_frames = {}
    for fname in files:
        im = Image.open(os.path.join(src_dir, fname))
        idx = np.array(im)
        rgb = np.array(im.convert("RGB"))
        alpha = np.where(idx == 0, 0, 255).astype(np.uint8)
        new_rgb = transform_fn(rgb, alpha)
        out_rgba = Image.fromarray(np.dstack([new_rgb, alpha]), mode="RGBA")
        if prop_fn is not None and not fname.startswith(("fall_", "death_")):
            prop_fn(out_rgba, alpha, fname)
        rgba_frames[fname] = np.array(out_rgba)

    if extra_frames:
        for dst_f, src_f in extra_frames.items():
            rgba_frames[dst_f] = rgba_frames[src_f].copy()

    # Quantize all frames together onto ONE shared 255-color palette (transparency=0)
    fnames = sorted(rgba_frames.keys())
    W = rgba_frames[fnames[0]].shape[1]
    H = rgba_frames[fnames[0]].shape[0]
    strip = np.concatenate([rgba_frames[f] for f in fnames], axis=1)
    opaque = strip[:, :, 3] > 0
    rgb_strip = strip[:, :, :3].copy()
    rgb_strip[~opaque] = [20, 20, 30]
    q = Image.fromarray(rgb_strip, mode="RGB").quantize(
        colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    q_arr = np.array(q, dtype=np.uint8)
    full_pal = [255, 0, 255] + q.getpalette()[:255 * 3]
    full_pal += [0] * (768 - len(full_pal))

    for i, f in enumerate(fnames):
        sl_q = q_arr[:, i * W:(i + 1) * W]
        sl_m = rgba_frames[f][:, :, 3] > 0
        out_arr = np.zeros((H, W), dtype=np.uint8)
        out_arr[sl_m] = sl_q[sl_m] + 1
        out_im = Image.fromarray(out_arr, mode="P")
        out_im.putpalette(full_pal)
        out_im.save(os.path.join(out_dir, f), transparency=0)

    # Preview contact sheet of key poses
    keys = ["idle_0.png", "walk_0.png", "walk_2.png", "attack1_1.png", "pain_0.png", "fall_0.png"]
    keys = [k for k in keys if k in rgba_frames]
    prev = Image.new("RGBA", (W * len(keys), H), (40, 42, 56, 255))
    for i, k in enumerate(keys):
        prev.alpha_composite(Image.open(os.path.join(out_dir, k)).convert("RGBA"), (i * W, 0))
    prev.save(os.path.join(SCRATCH, f"prev_{new_name}.png"))
    print(f"Built {new_name}: {len(fnames)} frames ({W}x{H})")

# 1. CONDUCTOR: Navy-blue & brass transit guard uniform with peaked cap
def tx_conductor(rgb, alpha):
    h, s, v = rgb_to_hsv_arr(rgb)
    skin = is_skin_mask(h, s, v)
    dark = v < 0.14
    cloth = (alpha > 0) & (~skin) & (~dark)
    h[cloth] = 0.61  # deep transit navy blue
    s[cloth] = np.clip(s[cloth] * 0.85 + 0.25, 0.25, 0.72)
    v[cloth] = np.clip(v[cloth] * 0.90, 0.18, 0.82)
    return hsv_to_rgb_arr(h, s, v)

def prop_conductor(im, alpha, fname):
    return

# 2. SKATER: Electric crimson jacket + dark pants
def tx_skater(rgb, alpha):
    h, s, v = rgb_to_hsv_arr(rgb)
    skin = is_skin_mask(h, s, v)
    dark = v < 0.15
    cloth = (alpha > 0) & (~skin) & (~dark)
    h[cloth] = 0.98
    s[cloth] = np.clip(s[cloth] * 0.95 + 0.28, 0.30, 0.88)
    v[cloth] = np.clip(v[cloth] * 1.02, 0.20, 0.92)
    return hsv_to_rgb_arr(h, s, v)

def prop_skater(im, alpha, fname):
    return

# 3. WELDER: Hazard-orange jumpsuit
def tx_welder(rgb, alpha):
    h, s, v = rgb_to_hsv_arr(rgb)
    skin = is_skin_mask(h, s, v)
    dark = v < 0.15
    cloth = (alpha > 0) & (~skin) & (~dark)
    h[cloth] = 0.075
    s[cloth] = np.clip(s[cloth] * 0.90 + 0.32, 0.35, 0.86)
    v[cloth] = np.clip(v[cloth] * 1.04, 0.22, 0.90)
    return hsv_to_rgb_arr(h, s, v)

def prop_welder(im, alpha, fname):
    return

# 4. SPECTRE: Shadow indigo-slate suit + embedded thin glowing violet visor slit
def tx_spectre(rgb, alpha):
    h, s, v = rgb_to_hsv_arr(rgb)
    skin = is_skin_mask(h, s, v)
    dark = v < 0.13
    cloth = (alpha > 0) & (~skin) & (~dark)
    h[cloth] = 0.74
    s[cloth] = np.clip(s[cloth] * 0.75 + 0.20, 0.18, 0.58)
    v[cloth] = np.clip(v[cloth] * 0.76, 0.14, 0.72)
    return hsv_to_rgb_arr(h, s, v)

def prop_spectre(im, alpha, fname):
    anc = head_anchor(alpha)
    if anc:
        d = ImageDraw.Draw(im)
        cx, top_y, _ = anc
        vy = top_y + 10
        d.line([(cx - 1, vy), (cx + 7, vy)], fill=(208, 102, 255, 255), width=2)
        d.line([(cx + 1, vy), (cx + 5, vy)], fill=(246, 218, 255, 255), width=1)

# 5. ENGINEER (BOSS): Dark navy-blue & gold trim train-driver palette
def tx_engineer(rgb, alpha):
    h, s, v = rgb_to_hsv_arr(rgb)
    skin = is_skin_mask(h, s, v)
    dark = v < 0.14
    cloth = (alpha > 0) & (~skin) & (~dark)
    red_trim = cloth & ((h < 0.04) | (h > 0.92)) & (s > 0.38)
    uniform = cloth & (~red_trim)
    h[uniform] = 0.61
    s[uniform] = np.clip(s[uniform] * 0.65 + 0.24, 0.24, 0.62)
    v[uniform] = np.clip(v[uniform] * 0.88, 0.16, 0.78)
    h[red_trim] = 0.115
    s[red_trim] = np.clip(s[red_trim] * 0.85, 0.38, 0.78)
    v[red_trim] = np.clip(v[red_trim] * 1.05, 0.35, 0.92)
    return hsv_to_rgb_arr(h, s, v)

def prop_engineer(im, alpha, fname):
    return

build_variant("conductor", "enforcer", tx_conductor, prop_conductor)
build_variant("skater", "runner", tx_skater, prop_skater)
build_variant("welder", "bruiser", tx_welder, prop_welder)
build_variant("spectre", "enforcer", tx_spectre, prop_spectre)
build_variant("engineer", "warlord", tx_engineer, prop_engineer)
