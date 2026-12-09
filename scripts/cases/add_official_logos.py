"""Add official logos (from company sites / Wikipedia infoboxes) to web/data/logos.json.
Each image is trimmed, a white background is made transparent, and wide wordmarks are kept
wide (flag w=1) instead of being squeezed into a square.
Usage: python -I add_official_logos.py <raw_dir> <raw_dir2> <logos.json>"""
import json, sys, os, io, base64
from PIL import Image, ImageChops
R1, R2, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SRC = {  # ticker: (file, notes)
    "AMGN": (os.path.join(R1, "AMGN_wiki.png"), {}),
    "NPK":  (os.path.join(R1, "NPK_wiki.png"), {"white": True}),
    "NUTX": (os.path.join(R1, "NUTX_wiki.png"), {"emblem": True}),
    "ST":   (os.path.join(R1, "ST_c0.png"), {"white": True, "border": 12}),
    "STLN": (os.path.join(R2, "STLN_2.webp"), {}),
    "UNH":  (os.path.join(R1, "UNH_wiki.png"), {}),
}

def white_to_alpha(im):
    """Near-white pixels become transparent; anti-aliased edges get partial alpha."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            m = min(r, g, b)
            if m > 170:
                k = max(0.0, (228 - m) / 58)  # 0 at >=228 (paper white in JPGs), 1 at 170
                if k <= 0.04: px[x, y] = (r, g, b, 0)
                else:
                    # un-premultiply against white so the edge colour stays true
                    f = lambda c: max(0, min(255, round(255 - (255 - c) / k)))
                    px[x, y] = (f(r), f(g), f(b), round(a * k))
    return im

def trim(im):
    bbox = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(bbox) if bbox else im

def emblem(im):
    """Keep only strongly saturated pixels' bounding box (the coloured badge in a lockup)."""
    px = im.load(); xs, ys = [], []
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 100 and max(r, g, b) - min(r, g, b) > 90: xs.append(x); ys.append(y)
    pad = 2
    return im.crop((max(0, min(xs) - pad), max(0, min(ys) - pad), min(im.width, max(xs) + pad + 1), min(im.height, max(ys) + pad + 1)))

def classify(im):
    solid = [p for p in im.get_flattened_data() if p[3] > 128]
    lum = sum(sum(p[:3]) / 3 for p in solid) / max(1, len(solid))
    sat = sum(max(p[:3]) - min(p[:3]) for p in solid) / max(1, len(solid))
    if lum < 110: return "dark", lum, sat
    if lum > 200: return "pale", lum, sat
    return "color", lum, sat

logos = json.load(open(OUT))
for tk, (path, opt) in SRC.items():
    im = Image.open(path).convert("RGBA")
    if opt.get("border"): b = opt["border"]; im = im.crop((b, b, im.width - b, im.height - b))
    if opt.get("white"): im = white_to_alpha(im)
    im = trim(im)
    if opt.get("emblem"): im = emblem(im)
    w, h = im.size
    wide = w / h > 1.6
    if wide:  # 2x of a 32px-high slot, width capped
        H = 64; W = min(400, round(w * H / h))
        if W == 400: H = round(h * W / w)
        im = im.resize((W, H), Image.LANCZOS)
    else:     # centre in a 96px square
        s = 96 / max(w, h); im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
        c = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); c.paste(im, ((96 - im.width) // 2, (96 - im.height) // 2)); im = c
    mode, lum, sat = classify(im)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    e = {"m": mode, "src": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), "o": 1}
    if wide: e["w"] = 1
    logos[tk] = e
    print(tk, im.size, "wide" if wide else "square", mode, round(lum), round(sat), len(buf.getvalue()))
    im.save(os.path.join(os.path.dirname(path), f"_{tk}_final.png"))
json.dump(logos, open(OUT, "w"), separators=(",", ":"))
print("logos:", len(logos))
