import os
import tempfile
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BGS = os.path.join(ROOT, "data", "bgs")
SCRATCH = os.path.join(tempfile.gettempdir(), "metrovice94-stage3-scratch")
os.makedirs(SCRATCH, exist_ok=True)

def save_indexed_bg(img_rgb, out_name, size=(320, 240)):
    im = img_rgb.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    q = im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    # Shift palette by +1 so index 0 is never accidentally transparent
    arr = np.array(q, dtype=np.uint8) + 1
    pal = [0, 0, 0] + q.getpalette()[:255 * 3]
    pal += [0] * (768 - len(pal))
    out = Image.fromarray(arr, mode="P")
    out.putpalette(pal)
    out.save(os.path.join(BGS, out_name), transparency=0)
    print(f"Saved BG {out_name}: {out.size}, mode={out.mode}")

def build_panorama_from_16x9(src_path, out_name, width=1280, height=244):
    raw = Image.open(src_path).convert("RGB")
    # Scale 16:9 source cleanly to height=244 (preserving aspect ratio -> ~434px wide)
    rw, rh = raw.size
    tile_w = int(round(rw * (height / float(rh))))
    tile = np.array(raw.resize((tile_w, height), Image.Resampling.LANCZOS))

    # Build 1280px seamless panorama by alternating tile and mirrored tile with gentle overlap blend
    # For clean interior architecture, concatenating mirrored pairs hides seams naturally!
    parts = [tile, tile[:, ::-1, :], tile, tile[:, ::-1, :]]
    pano = np.concatenate(parts, axis=1)[:, :width, :].copy()

    # Detect magenta (#FF00FF) cutout windows (high R & B, low G)
    r = pano[:, :, 0].astype(np.int16)
    g = pano[:, :, 1].astype(np.int16)
    b = pano[:, :, 2].astype(np.int16)
    mag_mask = (r > 180) & (b > 180) & (g < 110)

    # Despill magenta fringes adjacent to cutouts (mild pinkish edge pixels)
    edge_mag = (r > 140) & (b > 140) & (g < r - 45) & (g < b - 45) & (~mag_mask)
    if edge_mag.any():
        avg_g = np.clip((r[edge_mag] + b[edge_mag]) // 2, 0, 255)
        pano[edge_mag, 0] = np.clip(pano[edge_mag, 0].astype(np.int16) * 0.55, 0, 255).astype(np.uint8)
        pano[edge_mag, 1] = np.clip(avg_g * 0.45, 0, 255).astype(np.uint8)
        pano[edge_mag, 2] = np.clip(pano[edge_mag, 2].astype(np.int16) * 0.55, 0, 255).astype(np.uint8)

    # Quantize opaque pixels ONLY to 255 colors; index 0 is reserved transparent key
    opaque_mask = ~mag_mask
    opaque_rgb = pano.copy()
    opaque_rgb[mag_mask] = [30, 30, 40]
    q = Image.fromarray(opaque_rgb, mode="RGB").quantize(
        colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    out_arr = np.zeros((height, width), dtype=np.uint8)
    out_arr[opaque_mask] = np.array(q, dtype=np.uint8)[opaque_mask] + 1
    pal = [255, 0, 255] + q.getpalette()[:255 * 3]
    pal += [0] * (768 - len(pal))
    out = Image.fromarray(out_arr, mode="P")
    out.putpalette(pal)
    out.save(os.path.join(BGS, out_name), transparency=0)
    print(f"Saved PANO {out_name}: {out.size}, mode={out.mode}, cutout_px={int(mag_mask.sum())}")

    # Save stacked preview (640x488)
    prev = Image.new("RGBA", (640, height * 2), (24, 20, 36, 255))
    rgba = out.convert("RGBA")
    prev.alpha_composite(rgba.crop((0, 0, 640, height)), (0, 0))
    prev.alpha_composite(rgba.crop((640, 0, 1280, height)), (0, height))
    prev.save(os.path.join(SCRATCH, f"prev_{out_name}"))

if __name__ == "__main__":
    import sys
    # Usage: python process_stage3_bgs.py bg <src> <out> | pano <src> <out>
    mode, src, out_name = sys.argv[1], sys.argv[2], sys.argv[3]
    if mode == "bg":
        save_indexed_bg(Image.open(src), out_name)
    elif mode == "pano":
        build_panorama_from_16x9(src, out_name)
