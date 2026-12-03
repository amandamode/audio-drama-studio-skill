#!/usr/bin/env python3
"""Prepare raw images (downloads or screenshots) into 1080p plates & transparent paper puppets.

Usage:
    python3 prep_assets.py tools/prep.json

tools/prep.json schema:
{
  "style": "papercut",
  "rawDir": "assets/raw",
  "outDir": "assets/img",
  "items": [
    {"out": "cover", "src": "cover.jpg", "ops": [["fit", 1920, 1080]]},
    {"out": "hero", "src": "hero_shot.jpg", "trimFrac": [0.05, 0.04],
     "ops": [["unwhite", 232], ["trim", 8], ["h", 720], ["puppet"]]}
  ]
}
"""

import json
import pathlib
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
STYLES = json.loads((SKILL_DIR / "assets" / "styles.json").read_text(encoding="utf-8"))


def trim_fraction(im: Image.Image, fx: float, fy: float) -> Image.Image:
    w, h = im.size
    mx, my = int(w * fx), int(h * fy)
    return im.crop((mx, my, w - mx, h - my))


def fit_cover(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - tw) // 2, (nh - th) // 2
    return resized.crop((x0, y0, x0 + tw, y0 + th))


def unwhite(im: Image.Image, threshold: int = 232) -> Image.Image:
    rgba = im.convert("RGBA")
    gray = rgba.convert("L")
    cand = gray.point(lambda v: 255 if v >= threshold else 0)
    pad = Image.new("L", (rgba.width + 2, rgba.height + 2), 255)
    pad.paste(cand, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    bg = pad.crop((1, 1, pad.width - 1, pad.height - 1)).point(lambda v: 255 if v == 128 else 0)
    fg_mask = ImageOps.invert(bg).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba.putalpha(ImageChops.multiply(rgba.getchannel("A"), fg_mask))
    return rgba


def trim_alpha(im: Image.Image, pad: int = 8) -> Image.Image:
    box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    if not box:
        return im
    return im.crop((
        max(0, box[0] - pad),
        max(0, box[1] - pad),
        min(im.width, box[2] + pad),
        min(im.height, box[3] + pad),
    ))


def add_puppet_rim(im: Image.Image, cut: dict) -> tuple[Image.Image, dict]:
    rim = int(cut.get("rim", 3))
    sx, sy = cut.get("shadow", [8, 10])
    sa = float(cut.get("shadowAlpha", 0.32))
    rim_rgb = tuple(cut.get("rimColor", [250, 246, 238]))
    blur = 7
    margin = rim + max(abs(sx), abs(sy)) + blur * 2
    W, H = im.width + margin * 2, im.height + margin * 2

    alpha = Image.new("L", (W, H), 0)
    alpha.paste(im.getchannel("A"), (margin, margin))
    rim_a = alpha.filter(ImageFilter.MaxFilter(rim * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8)) if rim else alpha

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sa > 0:
        sh_a = ImageChops.offset(rim_a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * sa)), sx, sy)
        canvas.putalpha(sh_a)
    if rim > 0:
        rim_layer = Image.merge("RGBA", (*[Image.new("L", (W, H), c) for c in rim_rgb], rim_a))
        canvas = Image.alpha_composite(canvas, rim_layer)

    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    body.paste(im, (margin, margin))
    return Image.alpha_composite(canvas, body), {"padX": margin, "padY": margin}


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    style = cfg.get("style", STYLES["default"])
    cut_spec = STYLES["presets"][style]["cutout"]
    raw_dir = pathlib.Path(cfg.get("rawDir", "assets/raw"))
    out_dir = pathlib.Path(cfg.get("outDir", "assets/img"))
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = {}
    for item in cfg["items"]:
        im = Image.open(raw_dir / item["src"]).convert("RGBA")
        if "trimFrac" in item:
            fx, fy = item["trimFrac"]
            im = trim_fraction(im, fx, fy)
        meta = {}
        for op in item.get("ops", []):
            name, *args = op
            if name == "fit":
                im = fit_cover(im, int(args[0]), int(args[1]))
            elif name == "unwhite":
                im = unwhite(im, int(args[0]) if args else 232)
            elif name == "trim":
                im = trim_alpha(im, int(args[0]) if args else 8)
            elif name == "h":
                th = int(args[0])
                tw = max(1, int(round(im.width * th / im.height)))
                im = im.resize((tw, th), Image.Resampling.LANCZOS)
            elif name == "w":
                tw = int(args[0])
                th = max(1, int(round(im.height * tw / im.width)))
                im = im.resize((tw, th), Image.Resampling.LANCZOS)
            elif name == "puppet":
                im, meta = add_puppet_rim(im, cut_spec)
            else:
                raise SystemExit(f"Unknown op: {name}")
        out_path = out_dir / f"{item['out']}.png"
        im.save(out_path)
        manifest[item["out"]] = {"w": im.width, "h": im.height, **meta}
        print(f"{item['out']:18s} {im.width}x{im.height}")

    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
