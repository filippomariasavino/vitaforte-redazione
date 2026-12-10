"""VF_P01 prova Vito: clip video Flow (collage) + voce B4 + sottotitoli con colpi (modello colpi_c02 adattato a clip video)."""
import subprocess, numpy as np, json, sys, re, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
GOLD = (0xC9, 0xA4, 0x5C)
PERG = (0xED, 0xE6, 0xD6)
INKT = (0x12, 0x14, 0x1B)
TRIM0 = 0.18

# frasi: tempi assoluti nel file voce (silencedetect), poi spostati di -TRIM0
raw = [
    (0.20, 1.85, "Hai paura | di una cosa | che | *non c'è."),
    (2.27, 3.24, "L'ansia | è questo:"), (3.45, 4.92, "un male | che oggi | non esiste."),
    (5.24, 6.03, "Forse arriverà."), (6.27, 6.76, "Forse no."),
    (7.05, 8.96, "Intanto | ti ruba | l'unico tempo | che hai:"), (9.22, 9.58, "*oggi."),
    (10.03, 11.65, "Gesù | lo diceva | duemila anni fa:"), (11.91, 13.44, "non affannatevi | per il | *domani."),
    (13.72, 15.46, "A ciascun giorno | basta | la sua pena."),
    (15.92, 17.00, "La paura | è | *un'ombra."), (17.39, 19.60, "E un'ombra | non la cacci | rimuginandoci | sopra:"),
    (19.88, 20.73, "accendi | *la luce."),
    (21.16, 22.20, "Quella luce | ha un nome."), (22.62, 23.18, "*Coraggio."),
    (23.61, 24.54, "Cosa farai | oggi,"), (24.73, 25.68, "*anche se hai paura?"),
]
KEY = {"ansia", "paura", "gesù", "oggi", "luce"}
BIG = {"coraggio."}
VOICE_END = 25.68 - TRIM0
TOTAL = round(VOICE_END + 1.1, 3)

# clip: (file, inizio clip, fine clip, inizio uscita, fine uscita, altezza sottotitoli)
segs = [
    ("S1.mp4", 0.90, 3.90, 0.00, 2.09, .17),
    ("S2.mp4", 0.00, 6.00, 2.09, 6.87, .245),
    ("S3.mp4", 0.00, 4.00, 6.87, 9.85, .17),
    ("S4.mp4", 0.00, 6.00, 9.85, 15.74, .14),
    ("S5.mp4", 0.00, 6.00, 15.74, 20.98, .14),
    ("S6.mp4", 0.80, 4.00, 20.98, 23.43, .17),
    ("S7.mp4", 0.00, 4.00, 23.43, TOTAL, .14),
]

def weight(w):
    return max(1, len(re.findall(r"[aeiouàèéìòù]", w.lower())))

words, punch_gid, gid = [], set(), 0
for (a, b, txt) in raw:
    a -= TRIM0; b -= TRIM0
    plist = []
    for p in [p.strip() for p in txt.split("|")]:
        if p.startswith("*"): punch_gid.add(gid + len(plist)); p = p[1:]
        plist.append(p.split())
    ws = [w for p in plist for w in p]
    tot = sum(weight(w) for w in ws); x = a
    for p in plist:
        for w in p:
            d = (b - a) * weight(w) / tot
            words.append((x, x + d, w, gid)); x += d
        gid += 1
groups = []
for w in words:
    if not groups or groups[-1][-1][3] != w[3]: groups.append([])
    groups[-1].append(w)
gtimes = []
for i, g in enumerate(groups):
    st = max(g[0][0] - 0.05, 0)
    en = groups[i + 1][0][0] - 0.05 if i + 1 < len(groups) else VOICE_END + 0.3
    hold = 0.9 if g[0][3] in punch_gid else 0.6
    if en - g[-1][1] > hold: en = g[-1][1] + hold
    gtimes.append((st, en))
punch_times = [gtimes[i][0] for i, g in enumerate(groups) if g[0][3] in punch_gid]

fonts = {}
def F(size):
    size = int(size)
    if size not in fonts: fonts[size] = ImageFont.truetype("fonts/Lora-SemiBold.ttf", size)
    return fonts[size]
def ease_out(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def seg_at(t):
    for s in segs:
        if s[3] <= t < s[4]: return s
    return segs[-1]

def sub_layer(gi, t):
    g = groups[gi]; st, en = gtimes[gi]
    punch = g[0][3] in punch_gid
    age, remain = t - st, en - t
    a = max(0.0, min(age / (0.06 if punch else 0.1), 1.0, remain / 0.08))
    sc = (0.55 + 0.45 * ease_back(age / 0.28)) if punch else (0.92 + 0.08 * ease_out(age / 0.14))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    items = []
    for (ws, we, w, c) in g:
        key = punch or re.sub(r"[^\wàèéìòù']", "", w.lower()) in KEY
        active = ws - 0.03 <= t < we + 0.05
        base = 92 * sc * ((1.6 if w.lower() in BIG else 1.45) if punch else (1.15 if key else 1.0))
        if active and not punch: base *= 1.10
        col = GOLD if key else ((0xFF, 0xFB, 0xF2) if active else PERG)
        items.append((w.upper(), F(base), col))
    sp = 22
    widths = [d.textlength(s, font=f) for s, f, _ in items]
    total = sum(widths) + sp * (len(items) - 1)
    lines = [list(range(len(items)))]
    if total > W * 0.86 and len(items) > 1:
        k = max(1, len(items) // 2); lines = [list(range(k)), list(range(k, len(items)))]
    lh = (150 if punch else 132) * sc
    y0 = H * seg_at(st)[5] - lh * len(lines) / 2
    for li, idxs in enumerate(lines):
        lw = sum(widths[i] for i in idxs) + sp * (len(idxs) - 1); x = (W - lw) / 2
        for i in idxs:
            s, f, col = items[i]; yb = y0 + li * lh + (lh - f.size) * 0.55
            d.text((x, yb), s, font=f, fill=col + (int(255 * a),), stroke_width=6 if punch else 5,
                   stroke_fill=INKT + (int(235 * a),))
            x += widths[i] + sp
    maxw = max(sum(widths[i] for i in idxs) + sp * (len(idxs) - 1) for idxs in lines)
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle([(W - maxw) / 2 - 34, y0 - 6, (W + maxw) / 2 + 34, y0 + lh * len(lines) + 10],
                         radius=26, fill=INKT + (int((165 if punch else 140) * a),))
    out = Image.alpha_composite(pill, lay)
    if punch:
        dl = ImageDraw.Draw(out); r = ease_out(age / 0.35) * maxw * 0.30; yy = y0 + lh * len(lines) + 26
        dl.line([(W / 2 - r, yy), (W / 2 + r, yy)], fill=GOLD + (int(255 * a),), width=5)
    return out

def kick(t):
    k = 0.0
    for pt in punch_times:
        dt = t - pt
        if 0 <= dt < 0.6: k += 0.035 * math.exp(-dt / 0.15) * min(dt / 0.05, 1)
    return k

def build_base():
    parts, filt = [], ""
    for i, (f, c0, c1, o0, o1, _) in enumerate(segs):
        sp = (c1 - c0) / (o1 - o0)
        parts += ["-i", f]
        filt += (f"[{i}:v]trim={c0}:{c1},setpts=(PTS-STARTPTS)/{sp:.4f},fps={FPS},"
                 f"scale={W}:{H}:flags=lanczos,setsar=1,trim=0:{o1 - o0:.3f},setpts=PTS-STARTPTS,"
                 f"tpad=stop_mode=clone:stop_duration=1,trim=0:{o1 - o0:.3f}[v{i}];")
    filt += "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + parts + ["-filter_complex", filt, "-map", "[v]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "base.mp4"], check=True)

def render(fr, t):
    z = 1 + kick(t)
    if z > 1.0001:
        cw, ch = W / z, H / z
        fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    fr = fr.convert("RGBA")
    for gi, (a, b) in enumerate(gtimes):
        if a <= t < b:
            fr = Image.alpha_composite(fr, sub_layer(gi, t)); break
    if t > VOICE_END + 0.15:
        a = min((t - VOICE_END - 0.15) / 0.3, 1.0)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); font = F(76)
        s = "VITAFORTE"; sw = sum(d.textlength(c, font=font) for c in s) + 14 * (len(s) - 1)
        x = (W - sw) / 2; y = H * 0.14 - 40
        d.rounded_rectangle([x - 40, y - 20, x + sw + 40, y + 112], radius=26, fill=INKT + (int(190 * a),))
        for c in s:
            d.text((x, y), c, font=font, fill=PERG + (int(255 * a),)); x += d.textlength(c, font=font) + 14
        fr = Image.alpha_composite(fr, lay)
    return fr.convert("RGB")

if __name__ == "__main__":
    build_base()
    n = int(round(TOTAL * FPS))
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", "base.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    probe = sys.argv[1:]
    ff = None if probe else subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "video_muto.mp4"],
        stdin=subprocess.PIPE)
    last = None
    for f in range(n):
        buf = rd.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = Image.frombytes("RGB", (W, H), buf)
        t = f / FPS
        out = render(last, t)
        if probe:
            if any(abs(t - float(p)) < 0.5 / FPS for p in probe): out.save(f"prova_{t:.2f}.jpg", quality=80)
        else:
            ff.stdin.write(out.tobytes())
    if ff: ff.stdin.close(); ff.wait()
    print("TOTAL", TOTAL, "punch", [round(p, 2) for p in punch_times])
