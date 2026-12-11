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


# #47 LES CANARDS EN FILE (11/12) — dérivée de video46.py (énigme #48 de la banque du 08/12).
# Gardés : T23 (3 choix dès 0,0 s), T24 (prisonnier enchaîné + gardien), T39 (hook question chiffrée + enjeu).
# T44 (hook « 6 SECONDES : … ») et T45 (légende question chiffrée) reconduits en attendant leur verdict.
# Test du jour T46 : animaux mignons animés au centre (canards qui se dandinent, « COIN ! » + coin-coin sonore).
NUM = "47"; TITRE = "LES CANARDS EN FILE"; CONTRAINTE = "SA LIBERTÉ EN JEU"
TITRE_HIER = "LE POISSON DU GARDIEN"
HOOK = ["6 SECONDES :", "COMBIEN DE CANARDS ?", "SINON, PRISON !"]
CHR = 6.0
D = json.load(open('durees.json'))
SUBS = ["6 secondes : combien de canards ? Sinon, prison !",
        "Des canards marchent en file.",
        "1 canard a 2 canards devant lui.",
        "1 canard a 2 canards derrière lui.",
        "Et 1 canard est au milieu.",
        "GARDIEN : Combien de canards, au minimum ?",
        "PRISONNIER : 5 ! GARDIEN : Ha ha ! Tu es sûr ?",
        "5, 3, ou 7 canards ?",
        "Écris ta réponse en commentaire !",
        "Hier : 2 kilos ! La moitié du poisson pèse 1 kilo."]
SPLIT6 = json.load(open('split.json'))['split6']
NL = len(SUBS)
GAP = 0.25
s0 = 0.0
s1 = s0 + D[0] + 0.2
s2 = s1 + D[1] + 0.25
s3 = s2 + D[2] + 0.3
s4 = s3 + D[3] + 0.3
s5 = s4 + D[4] + 0.25
s6 = s5 + D[5] + 0.2
sQ = s6 + D[6] + GAP
CS = sQ + D[7] - 0.2
CE = CS + CHR
sC = CE + 0.05
STAMP = sC + D[8] * 0.55
ANS = sC + D[8] + 0.15
sA = ANS + 0.1
FADE = sA + D[9] + 0.25
T = FADE + 0.4
STARTS = [s0, s1, s2, s3, s4, s5, s6, sQ, sC, sA]
NF = int(round(T * FPS))
KEY = [["6", "secondes", "canards", "prison"], ["canards", "file"], ["2", "devant"], ["2", "derrière"], ["1", "milieu"],
       ["combien", "minimum"], ["5", "sûr"], ["5", "3", "7", "canards"], ["commentaire"], ["2", "kilos", "moitié", "1", "kilo"]]
TORCH = [(70, 640), (1010, 430)]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts.py')).read())
def _spread(sub, a, b): return [a + (b - a) * j / len(sub) * 0.9 for j in range(len(sub))]
def _wt6():
    ws = SUBS[6].split(); kg = ws.index('GARDIEN')
    return ws, _spread(ws[:kg], s6, s6 + SPLIT6 - 0.15) + _spread(ws[kg:], s6 + SPLIT6 - 0.1, s6 + D[6])
WT[6] = _wt6()

T_FILE = s1 + 0.3
T_R1 = wtime(2, 'devant') - 0.2
T_R2 = wtime(3, 'derrière') - 0.2
T_R3 = wtime(4, 'milieu') - 0.2
T_Q = s5 - 0.05
# compat audio
T_100, T_UP, T_DN = T_R1, T_R2, T_R3
FLASH = []
def flash_amt(t): return 0.0

T_FAUX = s6
T_SOURIT = s6 + SPLIT6
T_REP = sA
CHRONO_XY = (540, 450)
HOOK_END = 1.4; HOOK_UP = 1.75
PY = 700
FLOOR = 930
XP, XG = 150, 930
CHAR['PRISONNIER']['x'] = XP; CHAR['GARDIEN']['x'] = XG
ORANGE = (255, 150, 40)
GREEN = (90, 200, 120); RED = (230, 60, 50)
BLUE = (90, 160, 255); YEL = (255, 206, 40)
CX1, CX2, CY, CR = 400, 680, 1040, 108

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


def pop_at(t, times, dur=0.3, amp=0.3):
    for td in times:
        if 0 <= t - td < dur: return 1 + amp * (1 - (t - td) / dur)
    return 1.0

DUCKY = (255, 214, 60); DUCKO = (255, 140, 30)
def duck_img(w=150):
    """canard de profil, tête à gauche (il regarde vers l'avant = la gauche)"""
    S = 2; h = int(w * 0.9)
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    out = (90, 60, 10)
    d.ellipse(P([(w * 0.2, h * 0.42), (w * 0.98, h * 0.92)]), fill=DUCKY, outline=out, width=3 * S)      # corps
    d.polygon(P([(w * 0.86, h * 0.55), (w * 1.0, h * 0.36), (w * 0.95, h * 0.62)]), fill=DUCKY, outline=out)  # queue
    d.chord(P([(w * 0.42, h * 0.5), (w * 0.86, h * 0.8)]), 180, 360, fill=(240, 186, 40), outline=out, width=2 * S)  # aile
    d.ellipse(P([(w * 0.1, h * 0.06), (w * 0.5, h * 0.48)]), fill=DUCKY, outline=out, width=3 * S)       # tête
    d.polygon(P([(w * 0.14, h * 0.26), (w * -0.0 + 2, h * 0.3), (w * 0.15, h * 0.37)]), fill=DUCKO, outline=out)  # bec
    d.ellipse(P([(w * 0.22, h * 0.17), (w * 0.31, h * 0.27)]), fill=(20, 14, 20))
    d.ellipse(P([(w * 0.24, h * 0.185), (w * 0.27, h * 0.215)]), fill=(255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

CLX, CLY = 540, 1010    # nuage de poussière qui cache la file
def cloud(d, x, y, sc, t):
    rnd = random.Random(4)
    for k in range(9):
        a = k / 9 * 2 * math.pi
        rx = 170 * sc * math.cos(a) + 6 * math.sin(t * 2 + k); ry = 70 * sc * math.sin(a) + 5 * math.cos(t * 2.3 + k)
        r = (70 + rnd.random() * 30) * sc
        d.ellipse([x + rx - r, y + ry - r, x + rx + r, y + ry + r], fill=(196, 182, 168), outline=(120, 104, 96), width=3)
    d.ellipse([x - 200 * sc, y - 95 * sc, x + 200 * sc, y + 95 * sc], fill=(206, 192, 178))

def duck_scene(img, t):
    if 'duck' not in G: G['duck'] = duck_img(170); G['duckf'] = G['duck'].transpose(Image.FLIP_LEFT_RIGHT)
    d = ImageDraw.Draw(img)
    # sol de paille + flèche de marche
    d.rounded_rectangle([250, CLY + 40, 830, CLY + 100], radius=24, fill=(120, 92, 40), outline=(60, 44, 20), width=4)
    # canards qui sortent du nuage par les côtés et y rentrent (on ne voit jamais combien ils sont)
    dk = G['duck']; dkf = G['duckf']
    for k, (side, ph) in enumerate([(-1, 0.0), (1, 1.6)]):
        u = clamp((math.sin(t * 2.2 + ph * 2) + 0.2) / 1.0)
        hop = abs(math.sin(t * 9 + k)) * 8
        im = dk if side < 0 else dkf
        x = CLX + side * (150 + 110 * u)
        img.alpha_composite(im, (int(x - im.width / 2), int(CLY - 20 - im.height / 2 - hop)))
    d = ImageDraw.Draw(img)
    sc = pop_at(t, [0.0, T_FILE, T_Q], 0.35, 0.12)
    cloud(d, CLX, CLY, sc, t)
    d.text((CLX, CLY - 20), "?", font=F(int(140 * sc)), fill=(220, 40, 40), stroke_width=8, stroke_fill=(255, 255, 255), anchor='mm')
    # sens de la file : DEVANT à gauche (là où regardent les canards), DERRIÈRE à droite
    if t >= T_FILE:
        u = clamp(ease_back((t - T_FILE) / 0.3), 0.05, 1.2)
        f = F(max(4, int(32 * u))); y = CLY + 58
        d.text((CLX - 36, y), "DEVANT", font=f, fill=(40, 26, 30), anchor='rm')
        d.text((CLX + 36, y), "DERRIÈRE", font=f, fill=(40, 26, 30), anchor='lm')
        wl = d.textlength("DEVANT", font=f); wr = d.textlength("DERRIÈRE", font=f)
        xl = CLX - 36 - wl - 38; xr = CLX + 36 + wr + 38
        d.polygon([(xl, y), (xl + 26 * u, y - 16 * u), (xl + 26 * u, y + 16 * u)], fill=(40, 26, 30))
        d.polygon([(xr, y), (xr - 26 * u, y - 16 * u), (xr - 26 * u, y + 16 * u)], fill=(40, 26, 30))
    # « COIN ! » qui sautille
    for t0 in [0.15, T_FILE + 0.2, T_R3 + 0.4]:
        if 0 <= t - t0 < 0.7:
            u = ease_back((t - t0) / 0.25)
            d.text((CLX + 150, CLY - 170 - 20 * (t - t0)), "COIN !", font=F(max(4, int(54 * u))), fill=DUCKY, stroke_width=6, stroke_fill=(16, 10, 16), anchor='mm')

def badges(d, t):
    if t >= STAMP - 0.1: return
    if T_R1 <= t < ANS:
        badge(d, 540, 720, "1 CANARD : 2 DEVANT LUI", ease_back((t - T_R1) / 0.3), fill=YEL, size=48)
    if T_R2 <= t < ANS:
        badge(d, 540, 800, "1 CANARD : 2 DERRIÈRE LUI", ease_back((t - T_R2) / 0.3), fill=YEL, size=48)
    if T_R3 <= t < ANS:
        badge(d, 540, 880, "1 CANARD : AU MILIEU", ease_back((t - T_R3) / 0.3), fill=YEL, size=48)
    if T_Q <= t < ANS:
        badge(d, 540, 630, "COMBIEN AU MINIMUM ?", ease_back((t - T_Q) / 0.3), fill=RED, tcol=(255, 255, 255), size=54)

FISHC = (96, 168, 186); FISHD = (40, 80, 96)
def fish_img(w=300, h=130):
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    tail = 0.26 * w
    d.polygon(P([(tail + 6, h / 2), (4, h * 0.12), (w * 0.08, h / 2), (4, h * 0.88)]), fill=(70, 140, 160), outline=FISHD)
    d.polygon(P([(w * 0.42, h * 0.2), (w * 0.55, 2), (w * 0.66, h * 0.2)]), fill=(70, 140, 160), outline=FISHD)
    d.ellipse(P([(tail - 10, h * 0.14), (w - 4, h * 0.86)]), fill=FISHC, outline=FISHD, width=4 * S)
    d.chord(P([(tail - 6, h * 0.5), (w - 8, h * 0.84)]), 0, 180, fill=(196, 222, 228))
    d.ellipse(P([(w * 0.86, h * 0.3), (w * 0.93, h * 0.46)]), fill=(255, 255, 255), outline=FISHD, width=2 * S)
    d.ellipse(P([(w * 0.885, h * 0.34), (w * 0.915, h * 0.42)]), fill=(20, 14, 20))
    return im.resize((w, h), Image.LANCZOS)

# --- réponse #46 : 2 kg (la moitié du poisson = 1 kg, donc 1 kg + 1 kg)
def answer_scene(img, t):
    u0 = ease_back((t - ANS - 0.05) / 0.35)
    if u0 <= 0: return
    if 'fish' not in G: G['fish'] = fish_img(560, 240)
    f = G['fish']; sc = clamp(u0, 0.05, 1.1) * pop_at(t, [T_REP + 0.2], 0.35, 0.1)
    fi = f.resize((int(f.width * sc), int(f.height * sc)), Image.BILINEAR)
    img.alpha_composite(fi, (int(540 - fi.width / 2), int(820 - fi.height / 2)))
    d = ImageDraw.Draw(img)
    if t >= T_REP + 0.9:  # trait de coupe : 2 moitiés de 1 kg
        for y in range(700, 945, 22): d.line([540, y, 540, y + 12], fill=(255, 70, 50), width=7)
        u = ease_back((t - T_REP - 0.9) / 0.3)
        badge(d, 390, 990, "1 KG", u, fill=YEL, size=56); badge(d, 690, 990, "1 KG", u, fill=YEL, size=56)
    badge(d, 540, 520, "2 KILOS !", ease_back((t - T_REP - 0.2) / 0.3), fill=GREEN, tcol=(255, 255, 255), size=96)
    badge(d, 540, 1120, "LA MOITIÉ = 1 KG", ease_back((t - T_REP - 1.3) / 0.3), fill=(60, 170, 90), tcol=(255, 255, 255), size=52)
    badge(d, 540, 1220, "1 KG + 1 KG = 2 KG", ease_back((t - T_REP - 1.8) / 0.3), fill=(60, 170, 90), tcol=(255, 255, 255), size=52)

BUBS = [
    ('GARDIEN', "Combien au minimum ?", lambda: s5 - 0.1, lambda: s6 - 0.05, 850, 470, 930),
    ('PRISONNIER', "5 canards !", lambda: T_FAUX - 0.1, lambda: sQ, 230, 470, 160),
    ('GARDIEN', "HA HA ! Tu es sûr ?", lambda: T_SOURIT, lambda: sQ, 850, 470, 930),
]


def cam(t):
    z, x, y = cam0(t)
    for st in STARTS[:8]:
        if 0 <= t - st < 0.3:
            z *= 1 + 0.07 * (1 - ss((t - st) / 0.3))
    return z, x, y

def cam0(t):
    keys = [(0, 1.10, XP, 920), (0.4, 1.0, 540, 960), (s1 - 0.1, 1.0, 540, 960),
            (s1 + 0.3, 1.05, 540, 930), (s5 - 0.2, 1.05, 540, 930), (s5 + 0.2, 1.04, 620, 960), (s6 - 0.2, 1.04, 620, 960),
            (s6 + 0.3, 1.04, 460, 960), (T_SOURIT - 0.1, 1.04, 460, 960), (T_SOURIT + 0.3, 1.04, 620, 960), (sQ - 0.1, 1.04, 620, 960),
            (sQ + 0.4, 1.0, 540, 960), (CE, 1.03, 540, 1000), (CE + 0.6, 1.02, 540, 980), (ANS, 1.02, 540, 980)]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(1e-6, b[0] - a[0]))
            if a[0] == 0: u = 1 - (1 - clamp((t - a[0]) / (b[0] - a[0]))) ** 3
            return tuple(a[k] + (b[k] - a[k]) * u for k in (1, 2, 3))
    return keys[-1][1:]

def shake(t):
    sx = sy = 0
    for hh, amp in [(0.0, 16), (0.15, 10), (T_100, 5), (T_UP, 8), (T_DN, 8), (T_FAUX, 12), (T_SOURIT, 14), (sQ, 8), (STAMP, 18)] + [(f, 7) for f in FLASH[1:]]:
        if 0 <= t - hh < 0.35:
            a = (1 - (t - hh) / 0.35) * amp
            sx += a * math.sin((t - hh) * 90 + 1.0); sy += a * math.cos((t - hh) * 77)
    return sx, sy
def mouth_at(i, t):
    st = STARTS[i]
    if not (st + 0.02 <= t < st + D[i]): return 0
    k = int((t - st) * FPS); e = G[f'env{i}']
    return clamp(e[k] * 1.6) if k < len(e) else 0

def init():
    random.seed(1)
    base = np.asarray(wall(2).resize((W, H), Image.LANCZOS)).astype(np.float32)
    for key in ('c', 'a'):
        G[key + 'dark'] = Image.fromarray(np.clip(base * 0.85 + glow_layer(0.26) * 0.6, 0, 255).astype(np.uint8))
        G[key + 'lit'] = Image.fromarray(np.clip(base * 1.0 + glow_layer(0.48) * 0.7, 0, 255).astype(np.uint8))
    G['vig'] = vignette()
    G['red'] = vignette((200, 0, 0), 1.6, 1.0)
    G['top'] = grad_band(0, 380, 0.92, top_solid=True)
    G['sub'] = grad_band(1360, 1600, 0.75)
    G['sil'] = silhouette()
    G['rd'] = stamp_img('RÉPONSE DEMAIN', (230, 46, 46), 76, 30, rot=-9)
    for i in (5, 6): G[f'env{i}'] = mouth_env(i)

def chains(d):
    x0 = XP - 40; y0 = PY + 500
    for k in range(6):
        cx = 6 + k * (x0 - 6) / 5; cy = y0 + 14 * math.sin(k / 5 * math.pi)
        if k % 2: d.ellipse([cx - 12, cy - 6, cx + 12, cy + 6], outline=(160, 160, 172), width=5)
        else: d.ellipse([cx - 7, cy - 10, cx + 7, cy + 10], outline=(160, 160, 172), width=5)
    d.rounded_rectangle([x0 - 6, y0 - 12, x0 + 30, y0 + 12], radius=6, fill=(120, 120, 132), outline=(30, 24, 30), width=3)

def bg(t, key='c'):
    f = 0.5 + 0.22 * math.sin(t * 7.1) + 0.12 * math.sin(t * 13.7 + 1) + 0.08 * math.sin(t * 29)
    img = Image.blend(G[key + 'dark'], G[key + 'lit'], clamp(f)).convert('RGBA')
    d = ImageDraw.Draw(img)
    for k, (tx, ty) in enumerate(TORCH): flame(d, tx, ty + 8, t, k * 3)
    return img

def scene(t):
    img = bg(t)
    pm = mouth_at(6, t) if T_FAUX <= t < T_SOURIT - 0.1 else 0
    gm = mouth_at(5, t) or (mouth_at(6, t) if t >= T_SOURIT - 0.05 else 0)
    mood = -1 if t < T_FAUX - 0.6 else 0
    im = draw_person('GARDIEN', t + 1, gm, (t % 2.9) < 0.12, 1 if t >= T_SOURIT else 0, label='GARDIEN')
    img.alpha_composite(im, (int(XG - 150), PY))
    im = draw_person('PRISONNIER', t, pm, (t % 3.2) < 0.12, mood, label='PRISONNIER')
    img.alpha_composite(im, (int(XP - 150), PY))
    d = ImageDraw.Draw(img)
    duck_scene(img, t)
    d = ImageDraw.Draw(img)
    chains(d)
    badges(d, t)
    for (who, txt, t0f, t1f, cx, cy, tx) in BUBS:
        t0, t1 = t0f(), t1f()
        if t0 <= t < t1:
            small_bubble(img, d, cx, cy, txt, CHAR[who]['col'], ease_back((t - t0) / 0.25), int((t - t0 - 0.15) * 30), tail_x=tx, maxw=360)
    img.alpha_composite(G['sil'], (-70, 1250))
    fa = flash_amt(t)
    if fa > 0: img = Image.blend(img, Image.new('RGBA', (W, H), (200, 215, 255, 255)), 0.38 * fa)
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
        col = (255, 214, 50) if k != len(HOOK) - 1 else (255, 80, 60)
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

CHN = [('5', 'CANARDS', '5', 0), ('3', 'CANARDS', '3', 0), ('7', 'CANARDS', '7', 0)]
CHC = [(255, 150, 40), (80, 150, 230), (180, 110, 230)]
def choices(img, d, t):
    """T23 (gardé) : les 3 choix sont visibles dès 0,0 s ; chaque choix grossit quand la voix le dit"""
    if not (t < ANS): return
    for k, (big, small, w_, nth) in enumerate(CHN):
        col = CHC[k]
        u = 1 + 0.1 * max(0, 1 - t / 0.2)
        ts = wtime(7, w_, nth) - 0.1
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
        print('T', T, 'CS', CS, 'ANS', ANS, 'starts', [round(x, 2) for x in STARTS], 'faux', T_FAUX)
    else:
        json.dump({'T': T, 'starts': STARTS, 'CS': CS, 'CE': CE, 'CHR': CHR, 'STAMP': STAMP, 'ANS': ANS, 'FADE': FADE, 'FAUXT': T_FAUX,
                   'T100': T_100, 'TUP': T_UP, 'TDN': T_DN, 'TQ': T_Q, 'TREP': T_REP, 'FLASH': FLASH, 'SPLIT': T_SOURIT, 'NF': NF}, open('timeline.json', 'w'))
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '26', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'video_seule.mp4'], stdin=subprocess.PIPE)
        with mp.Pool(mp.cpu_count(), initializer=init) as pool:
            for k, b in enumerate(pool.imap(work, range(NF), chunksize=4)):
                p.stdin.write(b)
                if k % 150 == 0: print(k, NF, flush=True)
        p.stdin.close(); p.wait()
        print('ok')
