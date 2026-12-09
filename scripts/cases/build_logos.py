"""Fetch company favicons (Google s2 service, 128px) for the incident companies and classify them:
mono = transparent background (rendered as an ink-coloured mask, follows the theme)
tile = opaque background (rendered as-is on its own rounded tile)
Missing / generic icons are left out (the page falls back to a monogram).
Writes web/data/logos.json with data URIs."""
import json, urllib.request, base64, io, hashlib, sys
from PIL import Image
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # item1c-pipeline

OUT = str(ROOT / "web" / "data" / "logos.json")
DOM = {
 "VFC": "vfc.com", "FAF": "firstam.com", "MSFT": "microsoft.com", "HPE": "hpe.com", "SSB": "southstatebank.com",
 "PRU": "prudential.com", "UNH": "unitedhealthgroup.com", "COR": "cencora.com", "OSUR": "orasure.com", "DBX": "dropbox.com",
 "BDN": "brandywinerealty.com", "SAH": "sonicautomotive.com", "T": "att.com", "HAL": "halliburton.com", "DNUT": "krispykreme.com",
 "NPK": "nationalpresto.com", "ST": "sensata.com", "CNDT": "conduent.com", "NUE": "nucor.com", "COIN": "coinbase.com",
 "UNFI": "unfi.com", "FFIV": "f5.com", "CPNG": "coupang.com", "UFPT": "ufpt.com", "SYK": "stryker.com",
 "WST": "westpharma.com", "IRTC": "irhythmtech.com", "EGHT": "8x8.com", "AHCO": "adapthealth.com", "AMGN": "amgen.com",
 "NUTX": "nutexhealth.com", "BSX": "bostonscientific.com", "ASTH": "astranahealth.com",
}
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
ALT = {"UNH": ["www.unitedhealthgroup.com", "uhg.com", "unitedhealthcare.com"], "ST": ["www.sensata.com"], "AMGN": ["www.amgen.com"],
       "FAF": ["www.firstam.com", "firstamerican.com"], "SAH": ["www.sonicautomotive.com"], "NPK": ["www.nationalpresto.com", "gopresto.com"],
       "NUTX": ["www.nutexhealth.com"]}
def fetch(tk, dom):
    urls = []
    for d in [dom] + ALT.get(tk, []):
        urls += [f"https://www.google.com/s2/favicons?domain={d}&sz=128", f"https://icons.duckduckgo.com/ip3/{d.replace('www.', '')}.ico"]
    for u in urls:
        try:
            raw = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
            im = Image.open(io.BytesIO(raw))
            if getattr(im, "n_frames", 1) > 1 or im.format == "ICO":
                sizes = sorted(im.info.get("sizes", [im.size]), key=lambda s: s[0]) if im.format == "ICO" else [im.size]
                if im.format == "ICO": im.size = sizes[-1]
            im = im.convert("RGBA")
            if im.size[0] >= 32: return raw, im, u
        except Exception:
            continue
    return None, None, None
out, seen_hash = {}, {}
for tk, dom in DOM.items():
    raw, im, u = fetch(tk, dom)
    if im is None:
        print(tk, dom, "no usable icon"); continue
    h = hashlib.md5(raw).hexdigest()
    seen_hash.setdefault(h, []).append(tk)
    w, hgt = im.size
    px = im.load()
    border = [px[x, y] for x in range(w) for y in (0, hgt - 1)] + [px[x, y] for y in range(hgt) for x in (0, w - 1)]
    transparent = sum(1 for p in border if p[3] < 40) / len(border)
    solid = [p for p in im.getdata() if p[3] > 128]
    sat = sum(max(p[:3]) - min(p[:3]) for p in solid) / max(1, len(solid))
    lum = sum(sum(p[:3]) / 3 for p in solid) / max(1, len(solid))
    # ink: transparent background and a near-grey, dark mark -> draw as a mask in the theme's ink colour
    # solid: carries its own background -> shown as a rounded tile in both themes
    # dark:  dark mark on transparency -> lightness-inverted (hue kept) in the dark theme
    # pale:  near-white mark on transparency -> lightness-inverted in the light theme
    # color: mid-tone mark -> shown as-is
    if transparent < 0.6: mode = "solid"
    elif lum < 110: mode = "dark"
    elif lum > 200: mode = "pale"
    else: mode = "color"
    print(" ", u, "sat", round(sat), "lum", round(lum))
    im = im.resize((96, 96), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    out[tk] = {"m": mode, "src": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}
    print(tk, dom, im.size, mode, round(transparent, 2), len(buf.getvalue()))
# identical images across different domains = generic placeholder icon -> drop
for h, tks in seen_hash.items():
    if len(tks) > 1:
        print("generic icon, dropped:", tks)
        for tk in tks: out.pop(tk, None)
json.dump(out, open(OUT, "w"), separators=(",", ":"))
print("wrote", len(out), "logos")
