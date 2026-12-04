import json, math, random, sys, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import soundfile as sf

W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
_fc = {}
def F(s):
    s = max(1, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FB, s)
    return _fc[s]


# #40 QUI A OUVERT LA CELLULE ? (04/12) — dérivée de video39.py.
# Gardés : T23 (3 choix visibles dès 0,0 s). T39 (hook question + enjeu) très prometteur (548 vues en 21 h) -> reconduit.
# Test du jour : T33 — énigme « qui est coupable » à 3 suspects humains (format #08), piège : Hugo.
NUM = "40"; TITRE = "QUI A OUVERT LA CELLULE ?"; CONTRAINTE = "UN INNOCENT EN JEU"
TITRE_HIER = "L'HORLOGE DU DONJON"
HOOK = ["QUI A OUVERT", "LA CELLULE ?", "UN INNOCENT", "RISQUE LA PRISON !"]
CHR = 6.0
D = json.load(open('durees.json'))
SUBS = ["Qui a ouvert la cellule ? Un innocent risque la prison !",
        "Un seul des 3 dit la vérité.",
        "LÉA : C'est Hugo !",
        "HUGO : Ce n'est pas moi !",
        "NINA : Ce n'est pas moi !",
        "Qui a ouvert la cellule : Léa, Hugo, ou Nina ?",
        "Écris ta réponse en commentaire !",
        "Hier : 11 secondes ! 12 coups, 11 écarts d'1 seconde."]
NL = len(SUBS)
GAP = 0.25
s0 = 0.0
s1 = s0 + D[0] + 0.15
s2 = s1 + D[1] + 0.25
s3 = s2 + D[2] + 0.25
s4 = s3 + D[3] + 0.2
sQ = s4 + D[4] + GAP
CS = sQ + D[5] - 0.2
CE = CS + CHR
sC = CE + 0.05
STAMP = sC + D[6] * 0.55
ANS = sC + D[6] + 0.15
sA = ANS + 0.1
FADE = sA + D[7] + 0.15
T = FADE + 0.4
STARTS = [s0, s1, s2, s3, s4, sQ, sC, sA]
NF = int(round(T * FPS))
KEY = [["cellule", "innocent", "prison"], ["seul", "3", "vérité"], ["hugo"], ["pas", "moi"], ["pas", "moi"],
       ["léa", "hugo", "nina"], ["commentaire"], ["11", "12", "secondes", "seconde"]]
TORCH = [(70, 640), (1010, 430)]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts.py')).read())

T_RULE = wtime(1, 'seul') - 0.1
T_FAUX = s2          # Léa accuse Hugo (piège)
T_REP = sA
STRIKES = []
CHRONO_XY = (540, 560)
HOOK_END = 1.4; HOOK_UP = 1.75
PY = 700
FLOOR = 930
SUS = [('LÉA', 200), ('HUGO', 540), ('NINA', 880)]
for nm, x in SUS: CHAR[nm]['x'] = x
ORANGE = (255, 150, 40)
GREEN = (90, 200, 120); RED = (230, 60, 50)
BLUE = (90, 160, 255); YEL = (255, 206, 40)

def wall(S):
    """mur de pierre brun-violet du donjon"""
    rnd = random.Random(5)
    im = Image.new('RGB', (W * S, H * S), (30, 21, 30))
    d = ImageDraw.Draw(im)
    y = 330 * S
    while y < FLOOR * S:
        hgt = rnd.randint(78, 96) * S
        x = -rnd.randint(0, 120) * S
        while x < W * S:
            w = rnd.randint(130, 210) * S
            b = rnd.randint(-10, 10)
            col = (62 + b, 44 + b, 58 + b + rnd.randint(-4, 6))
            d.rounded_rectangle([x + 4 * S, y + 4 * S, x + w - 4 * S, y + hgt - 4 * S], radius=12 * S, fill=col)
            d.rounded_rectangle([x + 10 * S, y + 8 * S, x + w - 14 * S, y + 18 * S], radius=5 * S, fill=(col[0] + 9, col[1] + 7, col[2] + 9))
            x += w
        y += hgt
    d.rectangle([0, 830 * S, W * S, FLOOR * S], fill=(52, 38, 40))
    d.rectangle([0, FLOOR * S, W * S, H * S], fill=(26, 18, 25))
    for i in range(22):
        yy = (FLOOR + 20 + i * 48) * S
        d.line([0, yy, W * S, yy], fill=(36, 26, 34), width=3 * S)
    d.rectangle([0, 0, W * S, 330 * S], fill=(22, 15, 22))
    for (tx, ty) in TORCH:
        d.polygon([(tx - 18) * S, (ty + 20) * S, (tx + 18) * S, (ty + 20) * S, (tx + 8) * S, (ty + 110) * S, (tx - 8) * S, (ty + 110) * S], fill=(70, 46, 30))
        d.rounded_rectangle([(tx - 26) * S, (ty + 8) * S, (tx + 26) * S, (ty + 30) * S], radius=6 * S, fill=(96, 66, 40))
    return im

def pop_at(t, times, dur=0.3, amp=0.3):
    for td in times:
        if 0 <= t - td < dur: return 1 + amp * (1 - (t - td) / dur)
    return 1.0


def cell(d):
    """cellule au fond, porte de barreaux grande ouverte (dessinée dans le décor, 1x)"""
    x0, x1, y0, y1 = 330, 700, 400, 935
    d.rectangle([x0, y0, x1, y1], fill=(14, 9, 14))
    d.rectangle([x0 - 16, y0 - 22, x1 + 16, y0], fill=(96, 96, 108), outline=(30, 24, 30), width=4)
    d.rectangle([x0 - 16, y0, x0, y1], fill=(96, 96, 108)); d.rectangle([x1, y0, x1 + 16, y1], fill=(96, 96, 108))
    # porte ouverte vers la droite (parallélogramme en perspective)
    dx0, dx1 = x1 + 16, x1 + 200
    d.polygon([(dx0, y0 + 6), (dx1, y0 + 60), (dx1, y1 - 30), (dx0, y1)], outline=(130, 130, 142), width=10)
    for k in range(1, 5):
        xx = dx0 + (dx1 - dx0) * k / 5
        ya = y0 + 6 + 54 * k / 5; yb = y1 - 30 * k / 5
        d.line([xx, ya, xx, yb], fill=(130, 130, 142), width=10)
    d.line([dx0, (y0 + y1) / 2, dx1, (y0 + y1) / 2 + 15], fill=(130, 130, 142), width=10)
    d.ellipse([dx1 - 30, (y0 + y1) / 2 - 10, dx1 - 6, (y0 + y1) / 2 + 30], fill=(200, 170, 60))

def badges(d, t):
    if T_RULE <= t < CS:
        badge(d, 540, 425, "1 SEUL DIT LA VÉRITÉ", ease_back((t - T_RULE) / 0.3), fill=YEL, size=62)
    if CS <= t < CE + 0.3:
        badge(d, 540, 425, "1 SEUL DIT VRAI : QUI A OUVERT ?", 1.0, fill=YEL, size=46)

# --- réponse #39 : 11 secondes (12 coups = 11 écarts d'1 seconde)
DOTX = [78 + 84 * k for k in range(12)]
def answer_scene(img, t):
    d = ImageDraw.Draw(img)
    y = 1000
    t0 = ANS + 0.1
    for k in range(12):
        u = ease_back((t - t0 - 0.05 * k) / 0.2)
        if u <= 0: continue
        r = 32 * clamp(u, 0, 1.2)
        d.ellipse([DOTX[k] - r - 4, y - r - 4, DOTX[k] + r + 4, y + r + 4], fill=(16, 10, 16))
        d.ellipse([DOTX[k] - r, y - r, DOTX[k] + r, y + r], fill=YEL)
        if r > 10: d.text((DOTX[k], y + 2), str(k + 1), font=F(int(r * 1.05)), fill=(24, 14, 20), anchor='mm')
    t1 = t0 + 0.75
    for k in range(11):
        if t >= t1 + 0.07 * k:
            d.line([DOTX[k] + 36, y + 62, DOTX[k + 1] - 36, y + 62], fill=ORANGE, width=10)
    badge(d, 540, 1150, "11 ÉCARTS DE 1 SECONDE", ease_back((t - t1 - 0.6) / 0.3), fill=ORANGE, tcol=(255, 255, 255), size=52)
    badge(d, 540, 450, "12 COUPS", ease_back((t - ANS) / 0.25), fill=YEL, size=64)
    badge(d, 540, 700, "11 SECONDES !", ease_back((t - T_REP - 0.45) / 0.3), fill=GREEN, tcol=(255, 255, 255), size=110)

# bulles : chaque suspect garde sa phrase affichée jusqu'à la fin du chrono (compréhensible sans le son)
BUBS = [
    ('LÉA', "C'est Hugo !", lambda: s2 - 0.05, lambda: CE + 0.3, 205, 735, 200),
    ('HUGO', "Ce n'est pas moi !", lambda: s3 - 0.05, lambda: CE + 0.3, 540, 735, 540),
    ('NINA', "Ce n'est pas moi !", lambda: s4 - 0.05, lambda: CE + 0.3, 875, 735, 880),
]

def cam(t):
    z, x, y = cam0(t)
    for st in STARTS[:6]:
        if 0 <= t - st < 0.3:
            z *= 1 + 0.07 * (1 - ss((t - st) / 0.3))
    return z, x, y

def cam0(t):
    keys = [(0, 1.10, 540, 920), (0.4, 1.0, 540, 960), (s1 - 0.1, 1.0, 540, 960),
            (s1 + 0.3, 1.03, 540, 940), (s2 - 0.2, 1.03, 540, 940), (s2 + 0.2, 1.06, 380, 960), (s3 - 0.2, 1.06, 380, 960),
            (s3 + 0.2, 1.06, 540, 960), (s4 - 0.2, 1.06, 540, 960), (s4 + 0.2, 1.06, 700, 960), (sQ - 0.2, 1.06, 700, 960),
            (sQ + 0.4, 1.0, 540, 960), (CE, 1.03, 540, 1000), (CE + 0.6, 1.02, 540, 980), (ANS, 1.02, 540, 980)]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(1e-6, b[0] - a[0]))
            if a[0] == 0: u = 1 - (1 - clamp((t - a[0]) / (b[0] - a[0]))) ** 3
            return tuple(a[k] + (b[k] - a[k]) * u for k in (1, 2, 3))
    return keys[-1][1:]

def shake(t):
    sx = sy = 0
    for hh, amp in [(0.0, 16), (0.15, 10), (T_RULE, 5), (s2, 12), (s3, 6), (s4, 6), (sQ, 8), (STAMP, 18)]:
        if 0 <= t - hh < 0.35:
            a = (1 - (t - hh) / 0.35) * amp
            sx += a * math.sin((t - hh) * 90 + 1.0); sy += a * math.cos((t - hh) * 77)
    return sx, sy
def mouth_at(i, t):
    st = STARTS[i]
    if not (st + 0.02 <= t < st + D[i]): return 0
    k = int((t - st) * FPS); e = G[f'env{i}']
    v = clamp(e[k] * 1.6) if k < len(e) else 0
    # le nom du suspect est dit par la narratrice : la bouche s'ouvre après le nom
    return v if t - st > 0.38 else 0

def init():
    random.seed(1)
    w = wall(2).resize((W, H), Image.LANCZOS)
    cell(ImageDraw.Draw(w))
    base = np.asarray(w).astype(np.float32)
    for key in ('c', 'a'):
        G[key + 'dark'] = Image.fromarray(np.clip(base * 0.85 + glow_layer(0.26) * 0.6, 0, 255).astype(np.uint8))
        G[key + 'lit'] = Image.fromarray(np.clip(base * 1.0 + glow_layer(0.48) * 0.7, 0, 255).astype(np.uint8))
    base2 = np.asarray(wall(2).resize((W, H), Image.LANCZOS)).astype(np.float32)
    G['adark'] = Image.fromarray(np.clip(base2 * 0.85 + glow_layer(0.26) * 0.6, 0, 255).astype(np.uint8))
    G['alit'] = Image.fromarray(np.clip(base2 * 1.0 + glow_layer(0.48) * 0.7, 0, 255).astype(np.uint8))
    G['vig'] = vignette()
    G['red'] = vignette((200, 0, 0), 1.6, 1.0)
    G['top'] = grad_band(0, 380, 0.92, top_solid=True)
    G['sub'] = grad_band(1360, 1600, 0.75)
    G['sil'] = silhouette()
    G['rd'] = stamp_img('RÉPONSE DEMAIN', (230, 46, 46), 76, 30, rot=-9)
    for i in (2, 3, 4): G[f'env{i}'] = mouth_env(i)

def bg(t, key='c'):
    f = 0.5 + 0.22 * math.sin(t * 7.1) + 0.12 * math.sin(t * 13.7 + 1) + 0.08 * math.sin(t * 29)
    img = Image.blend(G[key + 'dark'], G[key + 'lit'], clamp(f)).convert('RGBA')
    d = ImageDraw.Draw(img)
    for k, (tx, ty) in enumerate(TORCH): flame(d, tx, ty + 8, t, k * 3)
    return img

def scene(t):
    img = bg(t)
    for i, (nm, x) in enumerate(SUS):
        m = mouth_at(2 + i, t)
        mood = 0
        if nm == 'HUGO' and t >= T_FAUX + 0.3: mood = -1
        im = draw_person(nm, t + i * 0.7, m, (t + i) % 3.1 < 0.12, mood, label=nm)
        img.alpha_composite(im, (int(x - 150), PY))
    d = ImageDraw.Draw(img)
    # flèche rouge de l'accusation : Léa -> Hugo
    if T_FAUX + 0.35 <= t < s3:
        u = clamp((t - T_FAUX - 0.35) / 0.25)
        xa, xb, ya = 290, 290 + 130 * u, 1000
        d.line([xa, ya, xb, ya], fill=RED, width=14)
        if u >= 1: d.polygon([(xb + 30, ya), (xb - 6, ya - 26), (xb - 6, ya + 26)], fill=RED)
    badges(d, t)
    for (who, txt, t0f, t1f, cx, cy, tx) in BUBS:
        t0, t1 = t0f(), t1f()
        if t0 <= t < t1:
            small_bubble(img, d, cx, cy, txt, CHAR[who]['col'], ease_back((t - t0) / 0.25), int((t - t0 - 0.15) * 30), tail_x=tx, maxw=290)
    img.alpha_composite(G['sil'], (-70, 1250))
    return img

def hook(img, t):
    if t >= HOOK_UP: return
    # T32 (23/11) : pas de bandeau sombre derrière le hook -> le cheval et les personnages restent visibles
    sc = 1 + 0.25 * max(0, 1 - t / 0.15)
    y0 = 800
    if t >= HOOK_END:
        u = ss((t - HOOK_END) / (HOOK_UP - HOOK_END))
        sc = 1 - 0.6 * u; y0 = 800 - 620 * u
    a = 255 if t < HOOK_UP - 0.15 else int(255 * clamp((HOOK_UP - t) / 0.15))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    fs = int(124 * sc)
    while max(dl.textlength(l, font=F(fs)) for l in HOOK) > 1010: fs -= 2
    for k, ln in enumerate(HOOK):
        col = (255, 214, 50) if k < 2 else (255, 80, 60)
        dl.text((W / 2, y0 + (k - (len(HOOK) - 1) / 2) * fs * 1.08), ln, font=F(fs), fill=col + (255,), stroke_width=max(3, int(12 * sc)), stroke_fill=(10, 6, 12, 255), anchor='mm')
    if a < 255: lay.putalpha(lay.getchannel('A').point(lambda v: v * a // 255))
    img.alpha_composite(lay)

def ui_top(img, d, t, answer=False):
    img.alpha_composite(G['top'])
    d.rectangle([0, 0, int(W * t / T), 12], fill=(255, 206, 40))
    pill = "RÉPONSE D'HIER" if answer else f"ÉNIGME #{NUM}"
    f = F(38); tw = d.textlength(pill, font=f)
    d.rounded_rectangle([40, 40, 40 + tw + 44, 98], radius=29, fill=(255, 206, 40) if not answer else (90, 200, 120))
    d.text((62, 69), pill, font=f, fill=(24, 14, 20), anchor='lm')
    if not answer:
        px = 40 + tw + 44 + 16; pul = 1 + 0.06 * math.sin(t * 8)
        fp = F(int(34 * pul)); pw = d.textlength("PIÈGE", font=fp)
        d.rounded_rectangle([px, 69 - 29 * pul, px + pw + 40, 69 + 29 * pul], radius=29, fill=(220, 40, 40), outline=(255, 255, 255), width=3)
        d.text((px + 20 + pw / 2, 70), "PIÈGE", font=fp, fill=(255, 255, 255), anchor='mm')
        f2 = F(30); lab = "DIFFICULTÉ "
        x = W - 40 - d.textlength(lab, font=f2) - 5 * 30
        d.text((x, 69), lab, font=f2, fill=(255, 255, 255), anchor='lm')
        x += d.textlength(lab, font=f2)
        for k in range(5):
            d.ellipse([x + k * 30 + 2, 57, x + k * 30 + 24, 79], fill=(255, 80, 60) if k < 4 else (90, 80, 90))
    title = TITRE_HIER if answer else TITRE
    tu = 1.0 if answer else (ease_back((t - (HOOK_UP - 0.15)) / 0.3) if t >= HOOK_UP - 0.15 else 0)
    if tu > 0:
        ft = F(80 * clamp(tu, 0.05, 1.15))
        tw = sum(d.textlength(ch, font=ft) for ch in title)
        while tw > 1000:
            ft = F(ft.size - 2); tw = sum(d.textlength(ch, font=ft) for ch in title)
        x = W / 2 - tw / 2
        for k, ch in enumerate(title):
            cw = d.textlength(ch, font=ft)
            y = 175 + 7 * math.sin(t * 4 + k * 0.45)
            d.text((x + cw / 2, y), ch, font=ft, fill=(255, 214, 50), stroke_width=7, stroke_fill=(20, 10, 16), anchor='mm')
            x += cw
    if not answer:
        f3 = F(38); tw = d.textlength(CONTRAINTE, font=f3)
        d.rounded_rectangle([W / 2 - tw / 2 - 26, 252, W / 2 + tw / 2 + 26, 312], radius=30, fill=(200, 44, 44))
        d.text((W / 2, 283), CONTRAINTE, font=f3, fill=(255, 255, 255), anchor='mm')

def outro_cta(img, d, t):
    if not (sC - 0.05 <= t < ANS): return
    u = ease_back((t - sC) / 0.3)
    f = F(int(56 * clamp(u, 0, 1.2)) + 1)
    y = 560
    d.rounded_rectangle([60, y - 120, W - 60, y + 120], radius=40, fill=(16, 10, 16))
    d.rounded_rectangle([60, y - 120, W - 60, y + 120], radius=40, outline=(255, 206, 40), width=6)
    d.text((W / 2, y - 40), "ÉCRIS TA RÉPONSE", font=f, fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, y + 44), "EN COMMENTAIRE", font=f, fill=(255, 214, 50), anchor='mm')
    if t >= STAMP:
        sc = 1 + 1.6 * max(0, 1 - (t - STAMP) / 0.13)
        st = G['rd']; s = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR)
        img.alpha_composite(s, (int(W / 2 - s.width / 2), int(800 - s.height / 2)))

CHN = [('LÉA', '', 'léa', 0), ('HUGO', '', 'hugo', 0), ('NINA', '', 'nina', 0)]
CHC = [CHAR['LÉA']['col'], CHAR['HUGO']['col'], CHAR['NINA']['col']]
def choices(img, d, t):
    """T23 (gardé) : les 3 choix sont visibles dès 0,0 s ; chaque choix grossit quand la voix le dit"""
    if not (t < ANS): return
    for k, (big, small, w_, nth) in enumerate(CHN):
        col = CHC[k]
        u = 1 + 0.1 * max(0, 1 - t / 0.2)
        ts = wtime(5, w_, nth) - 0.1
        pul = 1.0
        if ts <= t < ts + 0.45: pul = 1 + 0.14 * math.sin(math.pi * (t - ts) / 0.45)
        if CS <= t < CE and int((t - CS) * 3) % 3 == k: pul = 1.08
        s = u * pul
        x = 190 + k * 350; y = 1290
        bw, bh = 330 * s, 160 * s
        d.rounded_rectangle([x - bw / 2 - 7, y - bh / 2 - 7, x + bw / 2 + 7, y + bh / 2 + 7], radius=int(46 * s) + 7, fill=col)
        d.rounded_rectangle([x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2], radius=int(46 * s), fill=(26, 18, 30))
        fs = 78 * s
        while d.textlength(big, font=F(fs)) > bw - 34: fs -= 2
        d.text((x, y + (24 if small else 0) * s), big, font=F(fs), fill=(255, 255, 255), anchor='mm')
        if small: d.text((x, y - 50 * s), small, font=F(32 * s), fill=col, anchor='mm')

def answer_frame(t):
    img = bg(t, 'a')
    answer_scene(img, t)
    img.alpha_composite(G['sil'], (-70, 1250))
    return img

def frame(fi):
    t = fi / FPS
    if t < ANS:
        img = camera(scene(t), t)
        img.alpha_composite(G['vig'])
        red_vig(img, t)
        d = ImageDraw.Draw(img)
        ui_top(img, d, t)
        chrono(img, d, t)
        outro_cta(img, d, t)
        choices(img, d, t)
        if t < ANS - 0.3: img.alpha_composite(G['sub'])
        d = ImageDraw.Draw(img)
        if t < ANS - 0.05: draw_subs(img, d, t)
        hook(img, t)
        if ANS - 0.25 < t: img = Image.blend(img, Image.new('RGBA', (W, H), (0, 0, 0, 255)), clamp((t - (ANS - 0.25)) / 0.25))
    else:
        img = answer_frame(t)
        img.alpha_composite(G['vig'])
        d = ImageDraw.Draw(img)
        ui_top(img, d, t, answer=True)
        img.alpha_composite(G['sub'])
        d = ImageDraw.Draw(img)
        draw_subs(img, d, t)
        if t < ANS + 0.25: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, clamp((t - ANS) / 0.25))
    if t >= FADE:
        if 'f0' not in G: G['f0'] = frame(0)
        img = Image.blend(img.convert('RGB'), G['f0'], clamp((t - FADE) / 0.4))
    return img.convert('RGB')

def work(fi):
    return frame(fi).tobytes()

if __name__ == '__main__':
    import multiprocessing as mp
    mode = sys.argv[1]
    if mode == 'still':
        init()
        for tt in sys.argv[2:]:
            fi = min(NF - 1, int(float(tt) * FPS))
            frame(fi).save(f'f_{tt}.png')
        print('T', T, 'CS', CS, 'ANS', ANS, 'starts', [round(x, 2) for x in STARTS])
    else:
        json.dump({'T': T, 'starts': STARTS, 'CS': CS, 'CE': CE, 'CHR': CHR, 'STAMP': STAMP, 'ANS': ANS, 'FADE': FADE, 'FAUXT': T_FAUX,
                   'RULE': T_RULE, 'TREP': T_REP, 'NF': NF}, open('timeline.json', 'w'))
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'video_seule.mp4'], stdin=subprocess.PIPE)
        with mp.Pool(mp.cpu_count(), initializer=init) as pool:
            for k, b in enumerate(pool.imap(work, range(NF), chunksize=4)):
                p.stdin.write(b)
                if k % 150 == 0: print(k, NF, flush=True)
        p.stdin.close(); p.wait()
        print('ok')
