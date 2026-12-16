"""VF_C04 la promessa rovesciata (16/12/2026), stile BOTTEGA. Novita rispetto a monta_bottega.py: per ogni clip velocita, specchio (flip) e spostamento in basso (dy) per lasciare libero il posto dei sottotitoli."""
import subprocess, sys, re, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
STEP = 1 / 12                      # le animazioni del testo vanno a passo stop-motion
INK = (0x12, 0x14, 0x1B)
PAPER = (0xEF, 0xE7, 0xD4)
PAPER_DARK = (0xD9, 0xCB, 0xAE)
TERRA = (0xA4, 0x4E, 0x2E)
OLIVE = (0x5E, 0x66, 0x3A)
TRIM0 = 0.18

raw = [
    (0.22, 1.01, "Un vecchio è a letto,"), (1.13, 1.98, "pieno di piaghe."),
    (2.28, 3.32, "Si lamenta | dal dolore."), (3.91, 4.90, "Poi entra | sua moglie."),
    (5.43, 6.08, "Lui smette,"), (6.39, 7.56, "le sorride | e dice:"),
    (8.05, 9.59, "«Perché non vai | a prendere | un po' d'aria?»"),
    (10.22, 11.57, "Alle nozze | si promette:"), (11.67, 13.06, "nella gioia | e nel dolore,"),
    (13.31, 14.93, "nella salute | e nella malattia."),
    (15.52, 17.13, "Tutti pensiamo | al dolore dell'altro."), (17.67, 19.15, "Però la frase | finisce con"),
    (19.40, 20.75, "«tutti i giorni | della mia vita»."), (21.25, 21.58, "*Mia."),
    (22.16, 23.62, "Allora anche | *il dolore è il mio."), (24.02, 24.89, "Anche | la malattia."),
    (25.40, 26.62, "Quando | a stare male | sarò io,"), (26.92, 28.06, "penserò ancora | al tuo bene."),
    (28.58, 30.35, "Una promessa | serve per | quei giorni lì."),
    (30.81, 32.33, "Quelli in cui | l'amore non lo senti:"), (32.77, 33.37, "*lo decidi."),
]
KEY = {"dolore", "malattia", "promessa", "mia", "promette"}
VOICE_END = 33.37 - TRIM0
TOTAL = round(VOICE_END + 1.45, 3)
# (file, inizio clip, inizio uscita, fine uscita, velocita, specchio, dy, altezza sottotitoli)
segs = [
    ("S1.mp4", 1.40, 0.00, 4.35, 1.00, 0, 0, .155),
    ("S2.mp4", 0.00, 4.35, 9.85, 0.90, 0, 0, .155),
    ("S3.mp4", 0.60, 9.85, 15.20, 1.00, 0, 0, .155),
    ("S4.mp4", 1.00, 15.20, 21.85, 1.00, 0, 110, .145),
    ("S5.mp4", 0.60, 21.85, 28.25, 1.00, 1, 0, .155),
    ("S6.mp4", 0.60, 28.25, TOTAL, 1.00, 0, 120, .145),
]
def sub_y(t):
    return next((x[7] for x in segs if x[2] <= t < x[3]), .145)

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

fonts = {}
def F(size):
    size = int(size)
    if size not in fonts: fonts[size] = ImageFont.truetype("fonts/Lora-SemiBold.ttf", size)
    return fonts[size]

def torn_poly(x0, y0, x1, y1, rnd, amp=7, step=26):
    pts = []
    x = x0
    while x < x1: pts.append((x, y0 + rnd.uniform(-amp, amp * .4))); x += rnd.uniform(step * .6, step)
    y = y0
    while y < y1: pts.append((x1 + rnd.uniform(-amp * .4, amp * .6), y)); y += rnd.uniform(step * .6, step)
    x = x1
    while x > x0: pts.append((x, y1 + rnd.uniform(-amp * .4, amp))); x -= rnd.uniform(step * .6, step)
    y = y1
    while y > y0: pts.append((x0 + rnd.uniform(-amp * .6, amp * .4), y)); y -= rnd.uniform(step * .6, step)
    return pts

grain_cache = {}
def grain(w, h):
    k = (w // 8, h // 8)
    if k not in grain_cache:
        n = Image.effect_noise((w, h), 18).convert("L")
        grain_cache[k] = n
    return grain_cache[k].resize((w, h))

label_cache = {}
def make_label(gi, punch):
    """Etichetta di carta (RGBA) con il gruppo di parole; restituisce immagine e posizioni delle parole."""
    key = (gi, punch)
    if key in label_cache: return label_cache[key]
    rnd = random.Random(1000 + gi)
    g = groups[gi]
    size = 104 if punch else 80
    items = []
    for (_, _, w, _) in g:
        k = punch or re.sub(r"[^\wàèéìòù']", "", w.lower()) in KEY
        items.append((w, F(size), TERRA if k else INK))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    sp = int(size * .28)
    widths = [tmp.textlength(s, font=f) for s, f, _ in items]
    lines = [list(range(len(items)))]
    if sum(widths) + sp * (len(items) - 1) > W * 0.80 and len(items) > 1:
        k = max(1, len(items) // 2); lines = [list(range(k)), list(range(k, len(items)))]
    lw = max(sum(widths[i] for i in L) + sp * (len(L) - 1) for L in lines)
    if lw > W * 0.80:
        s_ = W * 0.80 / lw
        items = [(s, F(f.size * s_), c) for s, f, c in items]
        widths = [tmp.textlength(s, font=f) for s, f, _ in items]; lw *= s_
        size = int(size * s_)
    lh = int(size * 1.3)
    padx, pady = 46, 26
    bw, bh = int(lw + 2 * padx), int(lh * len(lines) + 2 * pady)
    m = 30
    im = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    poly = torn_poly(m, m, m + bw, m + bh, rnd)
    # ombra
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).polygon([(x + 6, y + 9) for x, y in poly], fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    im.paste((40, 30, 20, 255), (0, 0), sh)
    # carta con grana e bordo un po' piu scuro
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
    paper = Image.new("RGB", im.size, PAPER)
    edge = mask.filter(ImageFilter.GaussianBlur(5))
    inner = Image.eval(edge, lambda v: 255 if v > 250 else int(v * .6))
    paper = Image.composite(paper, Image.new("RGB", im.size, PAPER_DARK), inner)
    gr = grain(*im.size)
    paper = Image.blend(paper, Image.merge("RGB", (gr, gr, gr)), 0.06)
    im.paste(paper, (0, 0), mask)
    d = ImageDraw.Draw(im)
    if punch:   # striscia di nastro di carta in alto
        tx = m + bw * rnd.uniform(.35, .55); ang = rnd.uniform(-8, 8)
        tape = Image.new("RGBA", (150, 44), (226, 214, 180, 200))
        tape = tape.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tape, (int(tx - 75), max(0, m - 22)))
    pos = []
    for li, L in enumerate(lines):
        w_ = sum(widths[i] for i in L) + sp * (len(L) - 1)
        x = m + (bw - w_) / 2
        y = m + pady + li * lh + (lh - size) * 0.35
        for i in L:
            s, f, c = items[i]
            d.text((x, y), s, font=f, fill=c + (255,))
            pos.append((i, x, y + f.size * 1.08, widths[i], c))
            x += widths[i] + sp
    rot = rnd.uniform(-2.2, 2.2)
    label_cache[key] = (im, pos, rot)
    return label_cache[key]

def q(t):  # tempo a passo stop-motion
    return math.floor(t / STEP) * STEP

def sub_layer(gi, t):
    g = groups[gi]; st, en = gtimes[gi]
    punch = g[0][3] in punch_gid
    im, pos, rot = make_label(gi, punch)
    age = q(t - st)
    # cambio netto da un foglio al successivo, senza vuoti
    if punch:
        sc = [1.22, 1.08, 0.97, 1.0][min(int(age / STEP), 3)]
    else:
        sc = [0.94, 1.0][min(int(age / STEP), 1)]
    lab = im.copy()
    # parola detta: sottolineatura a mano in oliva
    d = ImageDraw.Draw(lab)
    for (i, x, y, w, c) in pos:
        ws, we = g[i][0], g[i][1]
        if not punch and ws <= t < we:
            r = random.Random(int(ws * 1000))
            d.line([(x - 2, y + r.uniform(-2, 2)), (x + w + 2, y + r.uniform(-2, 2))], fill=OLIVE + (255,), width=5)
    if punch and age >= STEP:
        r = random.Random(gi)
        y0 = max(p[2] for p in pos) + 6; xs = min(p[1] for p in pos); xe = max(p[1] + p[3] for p in pos)
        d.line([(xs, y0 + r.uniform(-3, 3)), (xe, y0 + r.uniform(-3, 3))], fill=TERRA + (255,), width=6)
    jitter = random.Random(int(q(t) / STEP)).uniform(-0.35, 0.35)
    lab = lab.resize((int(lab.width * sc), int(lab.height * sc)), Image.BICUBIC)
    lab = lab.rotate(rot + jitter, expand=True, resample=Image.BICUBIC)
    return lab

def end_label(t):
    a = t - (VOICE_END + 0.15)
    if a < 0: return None
    rnd = random.Random(7)
    f = F(84); s = "VITAFORTE"; sp = 12
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = sum(tmp.textlength(c, font=f) for c in s) + sp * (len(s) - 1)
    m, bw, bh = 30, int(tw + 100), 150
    im = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    poly = torn_poly(m, m, m + bw, m + bh, rnd)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).polygon([(x + 6, y + 9) for x, y in poly], fill=110)
    im.paste((40, 30, 20, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).polygon(poly, fill=PAPER + (255,))
    d = ImageDraw.Draw(im); x = m + 50
    for c in s:
        d.text((x, m + 28), c, font=f, fill=INK + (255,)); x += tmp.textlength(c, font=f) + sp
    sc = [1.18, 1.05, 1.0][min(int(q(a) / STEP), 2)]
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC).rotate(-1.2, expand=True, resample=Image.BICUBIC)
    return im

def build_base():
    parts, filt = [], ""
    for i, (f, c0, o0, o1, sp, fl, dy, _) in enumerate(segs):
        parts += ["-i", f]
        ex = ("hflip," if fl else "") + (f"crop={W}:{H - dy}:0:0,pad={W}:{H}:0:{dy},fillborders=top={dy}:mode=mirror," if dy else "")
        filt += (f"[{i}:v]trim=start={c0},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,{ex}"
                 f"tpad=stop_mode=clone:stop_duration=2,trim=0:{o1 - o0:.3f},setpts=PTS-STARTPTS[v{i}];")
    filt += "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + parts + ["-filter_complex", filt, "-map", "[v]",
                    "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "base.mp4"], check=True)

def render(fr, t):
    fr = fr.convert("RGBA")
    lab = None
    for gi, (a, b) in enumerate(gtimes):
        if a <= t < b: lab = sub_layer(gi, t); break
    e = end_label(t)
    if e is not None: lab = e
    if lab is not None:
        fr.alpha_composite(lab, (int((W - lab.width) / 2), int(H * sub_y(t) - lab.height / 2)))
    return fr.convert("RGB")

if __name__ == "__main__":
    build_base()
    n = int(round(TOTAL * FPS))
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", "base.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    probe = sys.argv[1:]
    ff = None if probe else subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "video_muto.mp4"],
        stdin=subprocess.PIPE)
    last = None
    for f in range(n):
        buf = rd.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = Image.frombytes("RGB", (W, H), buf)
        t = f / FPS
        if probe:
            if any(abs(t - float(p)) < 0.5 / FPS for p in probe): render(last, t).save(f"prova_{t:.2f}.jpg", quality=80)
        else:
            ff.stdin.write(render(last, t).tobytes())
    if ff: ff.stdin.close(); ff.wait()
    print("TOTAL", TOTAL)
