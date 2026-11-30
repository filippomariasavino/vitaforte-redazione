"""VF_C02 L'ansia: modello standard C01 v4 + gruppi "colpo" (frasi chiave da sole, grandi, in oro, con piccolo scatto dell'immagine)."""
import subprocess, numpy as np, json, sys, re, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INK = np.array([0x12, 0x14, 0x1B], float)
PAPER = np.array([0xED, 0xE6, 0xD6], float)
GOLD = (0xC9, 0xA4, 0x5C)
PERG = (0xED, 0xE6, 0xD6)
INKT = (0x12, 0x14, 0x1B)

def prep(name):
    im = Image.open("v4/" + name).convert("L")
    w, h = im.size
    mx, my = int(w * 0.075), int(h * 0.045)
    im = im.crop((mx, my, w - mx, h - my))
    w, h = im.size
    th = w * 16 / 9
    if th <= h:
        top = (h - th) / 2; im = im.crop((0, int(top), w, int(top + th)))
    else:
        tw = h * 9 / 16; left = (w - tw) / 2; im = im.crop((int(left), 0, int(left + tw), h))
    a = np.asarray(im).astype(float) / 255.0
    lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)
    rgb = INK + (PAPER - INK) * a[..., None]
    return Image.fromarray(rgb.astype(np.uint8)).resize((W * 2, H * 2), Image.LANCZOS)

# ---------------- voice timeline ----------------
dur = [2.211, 9.211, 6.691, 6.011, 2.491, 2.771]
TRIM0 = 0.25
GAP = 0.05
starts, t = [], -TRIM0
for d in dur:
    starts.append(round(t, 3)); t += d + GAP
VOICE_END = starts[-1] + 2.60
END_HOLD = 1.1
TOTAL = round(VOICE_END + END_HOLD, 3)

chunks = [
    [(0.29, 1.99, "Hai paura | di una cosa | che | *non c'è.")],
    [(0.25, 1.59, "L'ansia | è questo:"), (1.71, 3.77, "un male | che oggi | non esiste."), (4.09, 4.97, "Forse arriverà."),
     (5.20, 5.69, "Forse no."), (5.83, 8.32, "Intanto | ti ruba | l'unico tempo | che hai:"), (8.66, 9.07, "*oggi.")],
    [(0.14, 2.02, "Gesù | lo diceva | duemila anni fa:"), (2.32, 3.97, "non affannatevi | per il | *domani."),
     (4.31, 5.33, "A ciascun giorno"), (5.51, 6.54, "basta | la sua pena.")],
    [(0.26, 0.92, "La paura"), (1.06, 1.74, "è | *un'ombra."), (2.11, 4.59, "E un'ombra | non la cacci | rimuginandoci | sopra:"),
     (4.91, 5.88, "accendi | *la luce.")],
    [(0.34, 1.26, "Quella luce | ha un nome."), (1.71, 2.18, "*Coraggio.")],
    [(0.26, 1.24, "Cosa farai | oggi,"), (1.58, 2.60, "*anche se hai paura?")],
]
KEY = {"ansia", "paura", "gesù", "oggi", "oggi,", "luce"}
BIG = {"coraggio."}

def weight(w):
    return max(1, len(re.findall(r"[aeiouàèéìòù]", w.lower())))

words, punch_gid = [], set()
gid = 0
for si, sent in enumerate(chunks):
    for (a, b, txt) in sent:
        parts = [p.strip() for p in txt.split("|")]
        plist = []
        for p in parts:
            if p.startswith("*"): punch_gid.add(gid + len(plist)); p = p[1:]
            plist.append(p.split())
        ws = [w for p in plist for w in p]
        tot = sum(weight(w) for w in ws)
        x = a
        for p in plist:
            for w in p:
                d = (b - a) * weight(w) / tot
                words.append((starts[si] + x, starts[si] + x + d, w, si, gid))
                x += d
            gid += 1
groups = []
for w in words:
    if not groups or groups[-1][-1][4] != w[4]: groups.append([])
    groups[-1].append(w)
gtimes = []
for i, g in enumerate(groups):
    st = max(g[0][0] - 0.05, 0)
    en = groups[i + 1][0][0] - 0.05 if i + 1 < len(groups) else VOICE_END + 0.3
    hold = 0.9 if g[0][4] in punch_gid else 0.6
    if en - g[-1][1] > hold: en = g[-1][1] + hold
    gtimes.append((st, en))
punch_times = [gtimes[i][0] for i, g in enumerate(groups) if g[0][4] in punch_gid]

# ---------------- images ----------------
S = starts
segs = [  # (inizio, fine, immagine, zoom da, zoom a, fuoco x, fuoco y, altezza sottotitoli)
    (0, S[1], "I1.jpg", 1.00, 1.10, .5, .62, .27),
    (S[1], S[1] + 4.00, "I2a.jpg", 1.00, 1.08, .5, .68, .27),
    (S[1] + 4.00, S[1] + 5.76, "I3b.jpg", 1.02, 1.10, .5, .66, .27),
    (S[1] + 5.76, S[2], "I4b.jpg", 1.00, 1.08, .5, .66, .27),
    (S[2], S[2] + 4.20, "I3a.jpg", 1.00, 1.08, .45, .68, .27),
    (S[2] + 4.20, S[3], "I5.jpg", 1.00, 1.08, .5, .70, .27),
    (S[3], S[3] + 4.78, "I1.jpg", 1.25, 1.45, .42, .30, .62),
    (S[3] + 4.78, S[4], "I2b.jpg", 1.00, 1.10, .5, .62, .27),
    (S[4], S[5], "I7.jpg", 1.00, 1.12, .55, .70, .27),
    (S[5], TOTAL + 1, "I8.jpg", 1.00, 1.08, .5, .72, .27),
]

LORA = "fonts/Lora-SemiBold.ttf"
fonts = {}
def F(size):
    size = int(size)
    if size not in fonts: fonts[size] = ImageFont.truetype(LORA, size)
    return fonts[size]

def ease_out(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def ease_back(x):  # piccolo rimbalzo oltre la misura, poi si assesta
    x = min(max(x, 0), 1); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def spaced_w(d, s, font, spacing):
    return sum(d.textlength(c, font=font) for c in s) + spacing * (len(s) - 1)

def draw_spaced(d, x, y, s, font, fill, spacing):
    for c in s:
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + spacing

def seg_at(t):
    for s in segs:
        if s[0] <= t < s[1]: return s
    return segs[-1]

def sub_layer(gi, t):
    g = groups[gi]; st, en = gtimes[gi]
    punch = g[0][4] in punch_gid
    age, remain = t - st, en - t
    a = min(age / (0.06 if punch else 0.1), 1.0, remain / 0.08)
    sc = (0.55 + 0.45 * ease_back(age / 0.28)) if punch else (0.92 + 0.08 * ease_out(age / 0.14))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    items = []
    for (ws, we, w, si, c) in g:
        key = punch or re.sub(r"[^\wàèéìòù']", "", w.lower()) in KEY
        active = ws - 0.03 <= t < we + 0.05
        base = 96 * sc * ((1.6 if w.lower() in BIG else 1.45) if punch else (1.15 if key else 1.0))
        if active and not punch: base *= 1.10
        col = GOLD if key else ((0xF6, 0xF0, 0xE2) if active else PERG)
        items.append((w.upper(), F(base), col))
    sp_word = 22
    widths = [d.textlength(s, font=f) for s, f, _ in items]
    total = sum(widths) + sp_word * (len(items) - 1)
    lines = [list(range(len(items)))]
    if total > W * 0.86 and len(items) > 1:
        k = max(1, len(items) // 2); lines = [list(range(k)), list(range(k, len(items)))]
    lh = (150 if punch else 132) * sc
    y0 = H * seg_at(st)[7] - lh * len(lines) / 2
    for li, idxs in enumerate(lines):
        lw = sum(widths[i] for i in idxs) + sp_word * (len(idxs) - 1)
        x = (W - lw) / 2
        for i in idxs:
            s, f, col = items[i]
            yb = y0 + li * lh + (lh - f.size) * 0.55
            d.text((x, yb), s, font=f, fill=col + (int(255 * a),), stroke_width=5 if not punch else 6,
                   stroke_fill=INKT + (int(235 * a),))
            x += widths[i] + sp_word
    maxw = max(sum(widths[i] for i in idxs) + sp_word * (len(idxs) - 1) for idxs in lines)
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle([(W - maxw) / 2 - 34, y0 - 6, (W + maxw) / 2 + 34, y0 + lh * len(lines) + 10],
                         radius=26, fill=INKT + (int((165 if punch else 140) * a),))
    out = Image.alpha_composite(pill, lay)
    if punch:  # filo d'oro sotto il colpo, che si allarga
        dl = ImageDraw.Draw(out); r = ease_out(age / 0.35) * maxw * 0.30; yy = y0 + lh * len(lines) + 26
        dl.line([(W / 2 - r, yy), (W / 2 + r, yy)], fill=GOLD + (int(255 * a),), width=5)
    return out

def kick(t):  # piccolo scatto di zoom all'arrivo di ogni colpo
    k = 0.0
    for pt in punch_times:
        dt = t - pt
        if 0 <= dt < 0.6: k += 0.035 * math.exp(-dt / 0.15) * min(dt / 0.05, 1)
    return k

def frame_from(big, z, fx, fy):
    bw, bh = big.size; cw, ch = bw / z, bh / z
    cx = min(max(fx * bw, cw / 2), bw - cw / 2); cy = min(max(fy * bh, ch / 2), bh - ch / 2)
    return big.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

if __name__ == "__main__":
    only = sys.argv[1:]  # tempi per i fotogrammi di prova
    cache = {s[2]: prep(s[2]) for s in segs}
    def render(t):
        st, en, img, z0, z1, fx, fy, _ = seg_at(t)
        p = (t - st) / (min(en, TOTAL) - st)
        fr = frame_from(cache[img], z0 + (z1 - z0) * p + kick(t), fx, fy).convert("RGBA")
        for gi, (a, b) in enumerate(gtimes):
            if a <= t < b:
                fr = Image.alpha_composite(fr, sub_layer(gi, t)); break
        if t > VOICE_END + 0.15:
            a = min((t - VOICE_END - 0.15) / 0.3, 1.0)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); font = F(76)
            s = "VITAFORTE"; sw = spaced_w(d, s, font, 14); x = (W - sw) / 2; y = H * 0.27 - 40
            d.rounded_rectangle([x - 40, y - 20, x + sw + 40, y + 112], radius=26, fill=INKT + (int(190 * a),))
            draw_spaced(d, x, y, s, font, PERG + (int(255 * a),), 14)
            fr = Image.alpha_composite(fr, lay)
        return fr.convert("RGB")
    if only:
        for tt in only: render(float(tt)).save(f"v4/prova_{tt}.jpg", quality=85)
        sys.exit()
    n = int(round(TOTAL * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt",
                           "yuv420p", "v4/video_muto.mp4"], stdin=subprocess.PIPE)
    for f in range(n):
        ff.stdin.write(render(f / FPS).tobytes())
        if f % 300 == 0: print(f, "/", n, file=sys.stderr)
    ff.stdin.close(); ff.wait()
    json.dump({"starts": starts, "total": TOTAL, "voice_end": VOICE_END, "punch": punch_times,
               "groups": [[" ".join(w[2] for w in g), round(gtimes[i][0], 2)] for i, g in enumerate(groups)]},
              open("v4/timeline.json", "w"), ensure_ascii=False, indent=0)
    print("TOTAL", TOTAL, "starts", starts)
