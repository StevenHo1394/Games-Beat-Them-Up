import os
import sys
import tempfile
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS_DIR = os.path.join(ROOT, "data", "chars")
SCRATCH = os.path.join(tempfile.gettempdir(), "metrovice94-stage3-scratch")
os.makedirs(SCRATCH, exist_ok=True)

def chroma_key_and_despill(rgb):
    """Return RGBA array with bright green (#00FF00) background removed and edge fringe despilled."""
    r = rgb[:, :, 0].astype(np.int16)
    g = rgb[:, :, 1].astype(np.int16)
    b = rgb[:, :, 2].astype(np.int16)
    # Key bright green background
    bg_mask = (g > 150) & (g > r + 45) & (g > b + 45)
    # Also remove very bright white/gray corner background if image-gen used white instead of green
    corners = np.concatenate([rgb[0:4, 0:4].reshape(-1, 3), rgb[0:4, -4:].reshape(-1, 3)], axis=0)
    mean_c = corners.mean(axis=0)
    if mean_c[0] > 215 and mean_c[1] > 215 and mean_c[2] > 215:
        bg_mask = (r > 225) & (g > 225) & (b > 225)
    else:
        # Mild green fringe despill
        fringe = (~bg_mask) & (g > r + 18) & (g > b + 18)
        rgb = rgb.copy()
        rgb[fringe, 1] = np.maximum(r[fringe], b[fringe]).clip(0, 255).astype(np.uint8)
    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    return np.dstack([rgb, alpha])

def find_grid_boxes(alpha, rows=3, cols=3):
    """Split sheet into (rows x cols) cells using minimum-density valleys near uniform splits."""
    H, W = alpha.shape
    row_sum = (alpha > 0).sum(axis=1)
    col_sum = (alpha > 0).sum(axis=0)

    def find_splits(proj, count, total):
        splits = [0]
        for i in range(1, count):
            center = int(round(i * total / float(count)))
            win = max(12, int(total / (count * 6)))
            lo = max(splits[-1] + 20, center - win)
            hi = min(total - 20, center + win)
            best = lo + int(np.argmin(proj[lo:hi]))
            splits.append(best)
        splits.append(total)
        return splits

    rs = find_splits(row_sum, rows, H)
    cs = find_splits(col_sum, cols, W)
    boxes = []
    for r in range(rows):
        for c in range(cols):
            boxes.append((cs[c], rs[r], cs[c + 1], rs[r + 1]))
    return boxes

def crop_tight(rgba):
    ys, xs = np.where(rgba[:, :, 3] > 0)
    if len(ys) == 0:
        return None
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def place_on_canvas(crop, canvas_size, target_h, bot_y, horizontal=False):
    ch, cw = crop.shape[:2]
    if horizontal:
        # Lying-down KO frame: cap width at ~90% of canvas and keep feet/body grounded
        scale = min((canvas_size * 0.88) / float(cw), (target_h * 0.55) / float(ch))
    else:
        scale = min((canvas_size * 0.86) / float(cw), target_h / float(ch))
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    pil = Image.fromarray(crop, mode="RGBA").resize((nw, nh), Image.Resampling.NEAREST)
    canvas = np.zeros((canvas_size, canvas_size, 4), dtype=np.uint8)
    x0 = (canvas_size - nw) // 2
    y0 = max(2, bot_y - nh + 1)
    arr = np.array(pil)
    y1 = min(canvas_size, y0 + nh)
    x1 = min(canvas_size, x0 + nw)
    canvas[y0:y1, x0:x1] = arr[:y1 - y0, :x1 - x0]
    return canvas

def slice_character(char_name, src_path, canvas_size=112, target_h=92, bot_y=105, rows=3, cols=3, is_boss=False):
    raw = np.array(Image.open(src_path).convert("RGB"))
    rgba = chroma_key_and_despill(raw)
    boxes = find_grid_boxes(rgba[:, :, 3], rows=rows, cols=cols)

    # Map the 9 cells of a 3x3 sheet:
    # 0: idle_0, 1: walk_0, 2: walk_1, 3: walk_2
    # 4: attack1_0, 5: attack1_1, 6: pain_0, 7: rise_0, 8: fall_0 (lying down)
    raw_crops = []
    for (x0, y0, x1, y1) in boxes:
        c = crop_tight(rgba[y0:y1, x0:x1])
        raw_crops.append(c)

    if len(raw_crops) < 9 or any(c is None for c in raw_crops[:9]):
        raise RuntimeError(f"Missing poses when slicing {char_name}: got {[c is not None for c in raw_crops]}")

    # Place each pose on its canvas
    poses = {
        "idle_0": place_on_canvas(raw_crops[0], canvas_size, target_h, bot_y),
        "walk_0": place_on_canvas(raw_crops[1], canvas_size, target_h, bot_y),
        "walk_1": place_on_canvas(raw_crops[2], canvas_size, target_h, bot_y),
        "walk_2": place_on_canvas(raw_crops[3], canvas_size, target_h, bot_y),
        "attack1_0": place_on_canvas(raw_crops[4], canvas_size, target_h, bot_y),
        "attack1_1": place_on_canvas(raw_crops[5], canvas_size, target_h, bot_y),
        "pain_0": place_on_canvas(raw_crops[6], canvas_size, target_h, bot_y),
        "rise_0": place_on_canvas(raw_crops[7], canvas_size, int(target_h * 0.72), bot_y),
        "fall_0": place_on_canvas(raw_crops[8], canvas_size, target_h, bot_y, horizontal=True),
    }

    # Derived secondary frames for smooth OpenBOR animations
    # idle_1: gentle -1px breathing lift
    idle1 = poses["idle_0"].copy()
    idle1[:60, :] = 0
    idle1[:59, :] = poses["idle_0"][1:60, :]
    idle1[59, :] = poses["idle_0"][59, :]
    poses["idle_1"] = idle1

    poses["spawn_0"] = poses["idle_0"].copy()
    poses["walk_3"] = poses["walk_1"].copy()
    poses["attack1_2"] = poses["attack1_0"].copy()

    # pain_1: slight 2px knockback shift
    pain1 = np.zeros_like(poses["pain_0"])
    pain1[:, :-2] = poses["pain_0"][:, 2:]
    poses["pain_1"] = pain1

    poses["rise_1"] = poses["idle_0"].copy()
    poses["death_1"] = poses["fall_0"].copy()

    if is_boss:
        poses["attack2_0"] = poses["attack1_0"].copy()
        poses["attack2_1"] = poses["attack1_1"].copy()
        poses["attack2_2"] = poses["attack1_0"].copy()

    # Build ONE shared 255-color palette across all frames of this character!
    names = sorted(poses.keys())
    strip = np.concatenate([poses[n] for n in names], axis=1)
    opaque_mask = strip[:, :, 3] > 0
    opaque_rgb = strip[:, :, :3].copy()
    opaque_rgb[~opaque_mask] = [20, 20, 30]
    q = Image.fromarray(opaque_rgb, mode="RGB").quantize(
        colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    q_arr = np.array(q, dtype=np.uint8)
    full_pal = [255, 0, 255] + q.getpalette()[:255 * 3]
    full_pal += [0] * (768 - len(full_pal))

    out_dir = os.path.join(CHARS_DIR, char_name)
    os.makedirs(out_dir, exist_ok=True)

    for idx_i, n in enumerate(names):
        sl_q = q_arr[:, idx_i * canvas_size:(idx_i + 1) * canvas_size]
        sl_m = poses[n][:, :, 3] > 0
        out_arr = np.zeros((canvas_size, canvas_size), dtype=np.uint8)
        out_arr[sl_m] = sl_q[sl_m] + 1
        out_im = Image.fromarray(out_arr, mode="P")
        out_im.putpalette(full_pal)
        out_im.save(os.path.join(out_dir, f"{n}.png"), transparency=0)

    # Save contact sheet preview (all key poses on dark background)
    keys_prev = ["idle_0", "walk_0", "walk_1", "walk_2", "attack1_0", "attack1_1", "pain_0", "rise_0", "fall_0"]
    prev = Image.new("RGBA", (canvas_size * len(keys_prev), canvas_size), (38, 38, 52, 255))
    for k_i, k in enumerate(keys_prev):
        im_k = Image.open(os.path.join(out_dir, f"{k}.png")).convert("RGBA")
        prev.alpha_composite(im_k, (k_i * canvas_size, 0))
    prev_path = os.path.join(SCRATCH, f"prev_{char_name}.png")
    prev.save(prev_path)
    print(f"Sliced {char_name}: {len(names)} frames -> {out_dir} (preview: {prev_path})")

if __name__ == "__main__":
    # Usage: python slice_stage3_sprites.py <char_name> <src_path> [boss]
    char_name = sys.argv[1]
    src_path = sys.argv[2]
    is_boss = (len(sys.argv) > 3 and sys.argv[3] == "boss")
    if is_boss:
        slice_character(char_name, src_path, canvas_size=144, target_h=120, bot_y=135, is_boss=True)
    else:
        slice_character(char_name, src_path, canvas_size=112, target_h=92, bot_y=105, is_boss=False)
