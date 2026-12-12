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


# #48 LES DEUX SOLDES (12/12) — dérivée de video47.py (énigme #49 de la banque du 08/12, dernière de la banque).
# Gardés : T23 (3 choix dès 0,0 s), T24 (prisonnier enchaîné + gardien), T39 (hook « objet : question ? SINON, PRISON ! »).
# T44 (hook « 6 SECONDES ») abandonné -> retour à la forme T39. T45 (légende question chiffrée) reconduit (non mesurable).
# T46 (canards animés) : non mesurable -> pas d'animaux. Test du jour T47 : légende avec 3 hashtags ciblés seulement.
NUM = "48"; TITRE = "LES DEUX SOLDES"; CONTRAINTE = "SA LIBERTÉ EN JEU"
TITRE_HIER = "LES CANARDS EN FILE"
HOOK = ["2 SOLDES :", "LE PRIX FINAL ?", "SINON, PRISON !"]
CHR = 6.0
D = json.load(open('durees.json'))
SUBS = ["2 soldes : le prix final ? Sinon, prison !",
        "Ce manteau coûte 100 euros.",
        "On baisse le prix de 20 %.",
        "Puis encore de 20 %.",
        "GARDIEN : Quel est le prix final ?",
        "PRISONNIER : 60 euros ! GARDIEN : Ha ha ! Tu es sûr ?",
        "60, 64, ou 80 euros ?",
        "Écris ta réponse en commentaire !",
        "Hier : 3 canards ! Le dernier a 2 canards devant lui."]
SPLIT6 = json.load(open('split.json'))['split5']
NL = len(SUBS)
GAP = 0.25
s0 = 0.0
s1 = s0 + D[0] + 0.25
s2 = s1 + D[1] + 0.3
s3 = s2 + D[2] + 0.3
s5 = s3 + D[3] + 0.3
s6 = s5 + D[4] + 0.2
sQ = s6 + D[5] + GAP
CS = sQ + D[6] - 0.2
CE = CS + CHR
sC = CE + 0.05
STAMP = sC + D[7] * 0.55
ANS = sC + D[7] + 0.15
sA = ANS + 0.1
FADE = sA + D[8] + 0.25
T = FADE + 0.4
STARTS = [s0, s1, s2, s3, s5, s6, sQ, sC, sA]
NF = int(round(T * FPS))
KEY = [["2", "soldes", "prix", "final", "prison"], ["manteau", "100", "euros"], ["baisse", "20", "%"], ["encore", "20", "%"],
       ["prix", "final"], ["60", "sûr"], ["60", "64", "80", "euros"], ["commentaire"], ["3", "canards", "dernier", "2", "devant"]]
TORCH = [(70, 640), (1010, 430)]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts.py')).read())
def _spread(sub, a, b): return [a + (b - a) * j / len(sub) * 0.9 for j in range(len(sub))]
def _wt6():
    ws = SUBS[5].split(); kg = ws.index('GARDIEN')
    return ws, _spread(ws[:kg], s6, s6 + SPLIT6 - 0.15) + _spread(ws[kg:], s6 + SPLIT6 - 0.1, s6 + D[6])
WT[5] = _wt6()

T_FILE = wtime(1, '100') - 0.1
T_R1 = wtime(2, '20') - 0.1
T_R2 = wtime(3, '20') - 0.1
T_Q = s5 - 0.05
# compat audio
T_100, T_UP, T_DN = T_FILE, T_R1, T_R2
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

COATC = (70, 110, 150); COATD = (30, 50, 74)
def coat_img(w=320, h=330):
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    cx = w / 2
    # cintre
    d.arc(P([(cx - 16, 0), (cx + 16, 30)]), 180, 360, fill=(190, 190, 200), width=5 * S)
    d.line(P([(cx + 16, 15), (cx + 16, 30)]), fill=(190, 190, 200), width=5 * S)
    d.line(P([(cx, 30), (cx - 120, 62)]), fill=(150, 110, 70), width=8 * S)
    d.line(P([(cx, 30), (cx + 120, 62)]), fill=(150, 110, 70), width=8 * S)
    # manches
    d.polygon(P([(cx - 112, 60), (cx - 150, 250), (cx - 108, 258), (cx - 82, 110)]), fill=(60, 96, 134), outline=COATD)
    d.polygon(P([(cx + 112, 60), (cx + 150, 250), (cx + 108, 258), (cx + 82, 110)]), fill=(60, 96, 134), outline=COATD)
    # corps
    d.polygon(P([(cx - 30, 44), (cx - 115, 62), (cx - 100, h - 8), (cx + 100, h - 8), (cx + 115, 62), (cx + 30, 44)]), fill=COATC, outline=COATD, width=3 * S)
    # col
    d.polygon(P([(cx - 32, 44), (cx, 120), (cx - 52, 92)]), fill=(96, 140, 184), outline=COATD)
    d.polygon(P([(cx + 32, 44), (cx, 120), (cx + 52, 92)]), fill=(96, 140, 184), outline=COATD)
    d.line(P([(cx, 120), (cx, h - 8)]), fill=COATD, width=3 * S)
    for k in range(4):
        y = 150 + k * 42
        d.ellipse(P([(cx - 26, y - 8), (cx - 10, y + 8)]), fill=(220, 190, 110), outline=COATD)
    d.rectangle(P([(cx - 85, 220), (cx - 40, 232)]), fill=COATD)
    d.rectangle(P([(cx + 40, 220), (cx + 85, 232)]), fill=COATD)
    return im.resize((w, h), Image.LANCZOS)

CTX, CTY = 540, 1015   # centre du manteau
def sticker(d, x, y, txt, u, rot=0):
    if u <= 0: return
    r = 62 * clamp(u, 0, 1.25)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 40, 40), outline=(255, 255, 255), width=5)
    d.text((x, y), txt, font=F(max(4, int(40 * clamp(u, 0, 1.25)))), fill=(255, 255, 255), anchor='mm')

def coat_scene(img, t):
    if 'coat' not in G: G['coat'] = coat_img()
    d = ImageDraw.Draw(img)
    # tringle + crochet
    d.rounded_rectangle([330, 838, 750, 852], radius=7, fill=(110, 80, 50), outline=(40, 26, 20), width=3)
    ang = 3.0 * math.sin(t * 1.9) * (1 + 1.5 * max(0, 1 - t / 1.2))
    c = G['coat'].rotate(ang, resample=Image.BICUBIC, center=(160, 15), expand=False)
    img.alpha_composite(c, (int(CTX - 160), 845))
    d = ImageDraw.Draw(img)
    # étiquette de prix accrochée devant le manteau
    tx, ty = CTX + int(4 * math.sin(t * 1.9)), 1080
    sc = pop_at(t, [0.0, T_FILE, T_Q], 0.35, 0.18)
    q = t >= T_Q
    tw, th = 250 * sc, 110 * sc
    d.line([CTX, 975, tx, ty - th / 2], fill=(240, 230, 200), width=3)
    d.rounded_rectangle([tx - tw / 2, ty - th / 2, tx + tw / 2, ty + th / 2], radius=18, fill=(255, 246, 220), outline=(60, 40, 30), width=5)
    lab = "? €" if q else "100 €"
    d.text((tx, ty + 2), lab, font=F(int(76 * sc)), fill=(220, 40, 40) if q else (30, 20, 24), anchor='mm')
    sticker(d, tx - 150, ty - 70, "−20 %", ease_back((t - T_R1) / 0.25) if t >= T_R1 else 0)
    sticker(d, tx + 150, ty - 70, "−20 %", ease_back((t - T_R2) / 0.25) if t >= T_R2 else 0)

def badges(d, t):
    if t >= STAMP - 0.1: return
    if T_FILE <= t < T_Q:
        badge(d, 540, 640, "PRIX : 100 €", ease_back((t - T_FILE) / 0.3), fill=YEL, size=48)
    if T_R1 <= t < ANS:
        badge(d, 540, 720, "1. −20 %", ease_back((t - T_R1) / 0.3), fill=YEL, size=48)
    if T_R2 <= t < ANS:
        badge(d, 540, 800, "2. PUIS ENCORE −20 %", ease_back((t - T_R2) / 0.3), fill=YEL, size=48)
    if T_Q <= t < ANS:
        badge(d, 540, 640, "PRIX FINAL = ?", ease_back((t - T_Q) / 0.3), fill=RED, tcol=(255, 255, 255), size=54)

DUCKY = (255, 214, 60); DUCKO = (255, 140, 30)
def duck_img(w=150):
    """canard de profil, tête à gauche (il regarde vers l'avant = la gauche)"""
    S = 2; h = int(w * 0.9)
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    out = (90, 60, 10)
    d.ellipse(P([(w * 0.2, h * 0.42), (w * 0.98, h * 0.92)]), fill=DUCKY, outline=out, width=3 * S)
    d.polygon(P([(w * 0.86, h * 0.55), (w * 1.0, h * 0.36), (w * 0.95, h * 0.62)]), fill=DUCKY, outline=out)
    d.chord(P([(w * 0.42, h * 0.5), (w * 0.86, h * 0.8)]), 180, 360, fill=(240, 186, 40), outline=out, width=2 * S)
    d.ellipse(P([(w * 0.1, h * 0.06), (w * 0.5, h * 0.48)]), fill=DUCKY, outline=out, width=3 * S)
    d.polygon(P([(w * 0.14, h * 0.26), (2, h * 0.3), (w * 0.15, h * 0.37)]), fill=DUCKO, outline=out)
    d.ellipse(P([(w * 0.22, h * 0.17), (w * 0.31, h * 0.27)]), fill=(20, 14, 20))
    d.ellipse(P([(w * 0.24, h * 0.185), (w * 0.27, h * 0.215)]), fill=(255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

# --- réponse #47 : 3 canards en file (le 1er a 2 canards derrière, le dernier 2 devant, 1 au milieu)
def answer_scene(img, t):
    if 'duck' not in G: G['duck'] = duck_img(200)
    dk = G['duck']
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([110, 930, 970, 975], radius=20, fill=(120, 92, 40), outline=(60, 44, 20), width=4)
    for k, x in enumerate([250, 540, 830]):
        u = ease_back((t - ANS - 0.05 - 0.12 * k) / 0.3)
        if u <= 0: continue
        hop = abs(math.sin(t * 8 + k)) * 10
        di = dk.resize((max(1, int(dk.width * clamp(u, 0.05, 1.15))), max(1, int(dk.height * clamp(u, 0.05, 1.15)))), Image.BILINEAR)
        img.alpha_composite(di, (int(x - di.width / 2), int(860 - di.height / 2 - hop)))
    d = ImageDraw.Draw(img)
    badge(d, 540, 560, "3 CANARDS !", ease_back((t - T_REP - 0.2) / 0.3), fill=GREEN, tcol=(255, 255, 255), size=96)
    d.text((560, 720), "DEVANT", font=F(44), fill=(255, 255, 255), stroke_width=4, stroke_fill=(16, 10, 16), anchor='lm')
    d.polygon([(470, 720), (540, 690), (540, 750)], fill=(255, 255, 255), outline=(16, 10, 16))
    u = ease_back((t - T_REP - 1.0) / 0.3)
    badge(d, 250, 1040, "2 DERRIÈRE", u, fill=YEL, size=40)
    badge(d, 540, 1120, "AU MILIEU", u, fill=YEL, size=40)
    badge(d, 830, 1040, "2 DEVANT", u, fill=YEL, size=40)
    badge(d, 540, 1230, "LE DERNIER : 2 DEVANT LUI", ease_back((t - T_REP - 1.6) / 0.3), fill=(60, 170, 90), tcol=(255, 255, 255), size=48)

BUBS = [
    ('GARDIEN', "Le prix final ?", lambda: s5 - 0.1, lambda: s6 - 0.05, 850, 470, 930),
    ('PRISONNIER', "60 euros !", lambda: T_FAUX - 0.1, lambda: sQ, 230, 470, 160),
    ('GARDIEN', "HA HA ! Tu es sûr ?", lambda: T_SOURIT, lambda: sQ, 850, 470, 930),
]


def cam(t):
    z, x, y = cam0(t)
    for st in STARTS[:7]:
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
    for i in (4, 5): G[f'env{i}'] = mouth_env(i)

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
    pm = mouth_at(5, t) if T_FAUX <= t < T_SOURIT - 0.1 else 0
    gm = mouth_at(4, t) or (mouth_at(5, t) if t >= T_SOURIT - 0.05 else 0)
    mood = -1 if t < T_FAUX - 0.6 else 0
    im = draw_person('GARDIEN', t + 1, gm, (t % 2.9) < 0.12, 1 if t >= T_SOURIT else 0, label='GARDIEN')
    img.alpha_composite(im, (int(XG - 150), PY))
    im = draw_person('PRISONNIER', t, pm, (t % 3.2) < 0.12, mood, label='PRISONNIER')
    img.alpha_composite(im, (int(XP - 150), PY))
    d = ImageDraw.Draw(img)
    coat_scene(img, t)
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

CHN = [('60', 'EUROS', '60', 0), ('64', 'EUROS', '64', 0), ('80', 'EUROS', '80', 0)]
CHC = [(255, 150, 40), (80, 150, 230), (180, 110, 230)]
def choices(img, d, t):
    """T23 (gardé) : les 3 choix sont visibles dès 0,0 s ; chaque choix grossit quand la voix le dit"""
    if not (t < ANS): return
    for k, (big, small, w_, nth) in enumerate(CHN):
        col = CHC[k]
        u = 1 + 0.1 * max(0, 1 - t / 0.2)
        ts = wtime(6, w_, nth) - 0.1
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
