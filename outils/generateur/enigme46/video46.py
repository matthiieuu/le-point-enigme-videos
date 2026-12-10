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


# #46 LE POISSON DU GARDIEN (10/12) — dérivée de video45.py (énigme #47 de la banque du 08/12).
# Gardés : T23 (3 choix dès 0,0 s), T24 (prisonnier enchaîné + gardien), T39 (hook question chiffrée + enjeu).
# Abandonnés le 10/12 : T42 (pas de nappe pendant la question) et T43 (orage derrière le soupirail) -> retirés.
# T44 (hook « 6 SECONDES : … ») reconduit en attendant son verdict ; test du jour T45 = légende TikTok qui commence par la question chiffrée (hors vidéo).
NUM = "46"; TITRE = "LE POISSON DU GARDIEN"; CONTRAINTE = "SA LIBERTÉ EN JEU"
TITRE_HIER = "LES TAS DE FOIN"
HOOK = ["6 SECONDES :", "LE POISSON PÈSE ?", "SINON, PRISON !"]
CHR = 6.0
D = json.load(open('durees.json'))
SUBS = ["6 secondes : le poisson pèse combien ? Sinon, prison !",
        "Le gardien a pêché un poisson.",
        "Il pèse 1 kilo…",
        "plus la moitié de son poids.",
        "GARDIEN : Il pèse combien ?",
        "PRISONNIER : 1 kilo et demi ! GARDIEN : Ha ha ! Tu es sûr ?",
        "1 kilo et demi, 2 kilos, ou 3 kilos ?",
        "Écris ta réponse en commentaire !",
        "Hier : 1 seul tas ! Tout le foin fait un gros tas."]
SPLIT5 = json.load(open('split.json'))['split5']
NL = len(SUBS)
GAP = 0.25
s0 = 0.0
s1 = s0 + D[0] + 0.2
s2 = s1 + D[1] + 0.25
s3 = s2 + D[2] + 0.25
s4 = s3 + D[3] + 0.25
s5 = s4 + D[4] + 0.2
sQ = s5 + D[5] + GAP
CS = sQ + D[6] - 0.2
CE = CS + CHR
sC = CE + 0.05
STAMP = sC + D[7] * 0.55
ANS = sC + D[7] + 0.15
sA = ANS + 0.1
FADE = sA + D[8] + 0.25
T = FADE + 0.4
STARTS = [s0, s1, s2, s3, s4, s5, sQ, sC, sA]
NF = int(round(T * FPS))
KEY = [["6", "secondes", "poisson", "prison"], ["gardien", "poisson"], ["1", "kilo"], ["moitié", "poids"], ["combien"],
       ["1", "demi", "sûr"], ["1", "2", "3", "kilos"], ["commentaire"], ["1", "seul", "tas", "gros"]]
TORCH = [(70, 640), (1010, 430)]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts.py')).read())
def _spread(sub, a, b): return [a + (b - a) * j / len(sub) * 0.9 for j in range(len(sub))]
def _wt5():
    ws = SUBS[5].split(); kg = ws.index('GARDIEN')
    return ws, _spread(ws[:kg], s5, s5 + SPLIT5 - 0.15) + _spread(ws[kg:], s5 + SPLIT5 - 0.1, s5 + D[5])
WT[5] = _wt5()

T_FISH = s1 + 0.6
T_1KG = wtime(2, '1') - 0.1
T_HALF = wtime(3, 'moitié') - 0.1
T_Q = s4 - 0.05
# compat audio
T_100, T_UP, T_DN = T_FISH, T_1KG, T_HALF
# T43 abandonné (10/12) : plus d'orage ni d'éclairs
FLASH = []
def flash_amt(t):
    a = 0.0
    for t0 in FLASH:
        dt = t - t0
        if 0 <= dt < 0.5:
            a = max(a, (1 - dt / 0.5) ** 2 * (0.6 + 0.4 * (dt > 0.12 or dt < 0.05)))
    return a

T_FAUX = s5
T_SOURIT = s5 + SPLIT5
T_REP = sA
CHRONO_XY = (540, 560)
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

VX, VTOP, VBOT = 540, 640, 905   # vase (réponse d'hier)
def vase_img():
    S = 2; w, h = 260, VBOT - VTOP + 10
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    cx = w / 2
    body = []
    for k in range(41):
        y = k / 40 * (h - 10)
        u = y / (h - 10)
        if u < 0.12: r = 34
        elif u < 0.22: r = 34 - 8 * (u - 0.12) / 0.1
        else: r = 26 + 74 * math.sin(math.pi * clamp((u - 0.22) / 0.78) * 0.95) ** 0.8
        if u > 0.93: r = max(r, 50)
        body.append((cx + r, y))
    pts = body + [(2 * cx - x, y) for x, y in reversed(body)]
    d.polygon(P(pts), fill=(40, 120, 150), outline=(14, 30, 40))
    for yy, col in [(0.4, (230, 180, 70)), (0.62, (230, 180, 70)), (0.08, (230, 180, 70))]:
        y = yy * (h - 10); r = [x for x, y2 in body if y2 >= y][0] - cx
        d.line(P([(cx - r + 3, y), (cx + r - 3, y)]), fill=col, width=7 * S)
    d.ellipse(P([(cx - 36, -4), (cx + 36, 12)]), fill=(20, 60, 80), outline=(14, 30, 40), width=3 * S)
    for sgn in (-1, 1):
        d.arc(P([(cx + sgn * 30 - 26 + (sgn > 0) * 0, 30), (cx + sgn * 30 + 26, 110)]), 270 if sgn > 0 else 90, 90 if sgn > 0 else 270, fill=(30, 100, 130), width=9 * S)
    d.ellipse(P([(cx - 60, 120), (cx - 30, 190)]), fill=(120, 200, 220))
    return im.resize((w, h), Image.LANCZOS)

# ---------- #44 : tonneau + 2 robinets + soupirail sous l'orage (T43)
BX, BTOP, BBOT, BR = 540, 700, 925, 118
AX, BXP, SPY = 470, 610, 612        # becs des robinets A et B, hauteur des tuyaux
BLUEW = (70, 150, 230)

def flowing(t):
    return G.get('flow', (True, True))

def level(t):
    return G.get('lv', 0.5)

# ---------- #45 : tas de foin (3 du gardien à droite, 5 du prisonnier à gauche) qui se réunissent
HAY_P = [(330, 1015), (440, 1015), (300, 1115), (405, 1115), (510, 1115)]   # prisonnier : 5 tas
HAY_G = [(660, 1015), (770, 1015), (715, 1115)]                              # gardien : 3 tas
MX, MY = 540, 1080
HAYC = (226, 182, 74)
def hay_img(sc=1.0):
    S = 2; w, h = 150, 100
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10 * S, 70 * S, 140 * S, 96 * S], fill=(0, 0, 0, 90))
    d.chord([12 * S, 8 * S, 138 * S, 172 * S], 180, 360, fill=HAYC, outline=(90, 60, 20), width=4 * S)
    d.rectangle([14 * S, 88 * S, 136 * S, 90 * S], fill=(90, 60, 20))
    rnd = random.Random(2)
    for k in range(26):
        x = rnd.uniform(26, 124); y = rnd.uniform(26, 84)
        if (x - 75) ** 2 / 63 ** 2 + (y - 90) ** 2 / 82 ** 2 > 0.9: continue
        a = rnd.uniform(-0.9, 0.9)
        d.line([x * S, y * S, (x + 16 * math.sin(a)) * S, (y - 14 * math.cos(a)) * S], fill=(250, 220, 120) if k % 2 else (170, 126, 40), width=3 * S)
    return im.resize((w, h), Image.LANCZOS)

def hay_pos(t, x, y):
    u = ss((t - T_MERGE) / 0.9) if t >= T_MERGE else 0
    return x + (MX - x) * u, y + (MY - y) * u, 1 - 0.35 * u

FISHC = (96, 168, 186); FISHD = (40, 80, 96)
def fish_img(w=300, h=130, half=False):
    """poisson horizontal, tête à droite"""
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    tail = 0.26 * w
    d.polygon(P([(tail + 6, h / 2), (4, h * 0.12), (w * 0.08, h / 2), (4, h * 0.88)]), fill=(70, 140, 160), outline=FISHD)
    d.polygon(P([(w * 0.42, h * 0.2), (w * 0.55, 2), (w * 0.66, h * 0.2)]), fill=(70, 140, 160), outline=FISHD)
    d.ellipse(P([(tail - 10, h * 0.14), (w - 4, h * 0.86)]), fill=FISHC, outline=FISHD, width=4 * S)
    d.chord(P([(tail - 6, h * 0.5), (w - 8, h * 0.84)]), 0, 180, fill=(196, 222, 228))
    for k in range(5):
        x = tail + 30 + k * (w - tail - 110) / 4
        d.arc(P([(x - 18, h * 0.3), (x + 18, h * 0.62)]), 300, 60, fill=FISHD, width=3 * S)
    d.arc(P([(w * 0.74, h * 0.22), (w * 0.86, h * 0.8)]), 290, 70, fill=FISHD, width=4 * S)
    d.ellipse(P([(w * 0.86, h * 0.3), (w * 0.93, h * 0.46)]), fill=(255, 255, 255), outline=FISHD, width=2 * S)
    d.ellipse(P([(w * 0.885, h * 0.34), (w * 0.915, h * 0.42)]), fill=(20, 14, 20))
    d.line(P([(w - 6, h * 0.58), (w * 0.93, h * 0.6)]), fill=FISHD, width=3 * S)
    im = im.resize((w, h), Image.LANCZOS)
    if half:  # moitié avant (tête) + trait de coupe en pointillés
        im = im.crop((w // 2, 0, w, h)); d2 = ImageDraw.Draw(im)
        for y in range(4, h - 4, 14): d2.line([2, y, 2, y + 7], fill=(255, 80, 60), width=5)
    return im

HX, HY0, HY1 = 540, 318, 400   # chaîne + crochet
def swing_ang(t):
    a = 14 * math.exp(-t * 1.2) * math.cos(t * 5.5) + 2.5 * math.sin(t * 1.7)
    a += 9 * math.exp(-max(0, t - T_FISH) * 2.5) * math.sin(max(0, t - T_FISH) * 9) if t >= T_FISH else 0
    return a

def fish_scene(img, t):
    if 'fish' not in G:
        G['fish'] = fish_img(); G['fish_s'] = fish_img(210, 90); G['half_s'] = fish_img(210, 90, half=True)
    d = ImageDraw.Draw(img)
    for k in range(6):  # chaîne
        y = HY0 + k * 14
        d.ellipse([HX - 7, y - 9, HX + 7, y + 9], outline=(160, 160, 172), width=5)
    d.arc([HX - 22, HY1 - 10, HX + 18, HY1 + 30], 0, 200, fill=(190, 190, 200), width=7)
    # poisson suspendu tête en haut, qui se balance
    ang = swing_ang(t)
    pop = pop_at(t, [T_FISH], 0.35, 0.12)
    f = G['fish'].rotate(90, expand=True)
    if pop != 1: f = f.resize((int(f.width * pop), int(f.height * pop)), Image.BILINEAR)
    f = f.rotate(ang, expand=True, resample=Image.BICUBIC, center=(f.width / 2, 0))
    img.alpha_composite(f, (int(HX - f.width / 2), int(HY1 + 6)))
    # étiquette « ? KG » accrochée au crochet
    d = ImageDraw.Draw(img)
    d.line([HX + 10, HY1 + 6, 648, 420], fill=(220, 210, 180), width=3)
    sc = pop_at(t, [0.0, T_Q], 0.35, 0.3)
    d.rounded_rectangle([600, 418, 600 + 140 * sc, 418 + 74 * sc], radius=12, fill=(240, 226, 190), outline=(60, 40, 20), width=4)
    d.text((600 + 70 * sc, 418 + 37 * sc), "? KG", font=F(int(50 * sc)), fill=(210, 40, 40), anchor='mm')
    # équation qui se construit : POISSON = 1 KG + ½ POISSON
    y = 1052
    if t >= T_1KG - 0.2:
        img.alpha_composite(G['fish_s'], (232, y - 45))
        d.text((466, y), "=", font=F(76), fill=(255, 255, 255), stroke_width=6, stroke_fill=(16, 10, 16), anchor='mm')
    if t >= T_1KG:
        u = ease_back((t - T_1KG) / 0.3); bw, bh = 150 * u, 104 * u
        d.polygon([(545 - bw * 0.38, y - bh / 2), (545 + bw * 0.38, y - bh / 2), (545 + bw / 2, y + bh / 2), (545 - bw / 2, y + bh / 2)], fill=(80, 80, 92), outline=(20, 16, 22))
        d.arc([545 - 22 * u, y - bh / 2 - 26 * u, 545 + 22 * u, y - bh / 2 + 14 * u], 180, 360, fill=(80, 80, 92), width=max(1, int(9 * u)))
        d.text((545, y + 6 * u), "1 KG", font=F(max(4, int(50 * u))), fill=(255, 214, 50), anchor='mm')
    if t >= T_HALF:
        u = ease_back((t - T_HALF) / 0.3)
        d.text((648, y), "+", font=F(max(4, int(76 * u))), fill=(255, 255, 255), stroke_width=6, stroke_fill=(16, 10, 16), anchor='mm')
        hs = G['half_s']
        if u > 0.05:
            hh = hs.resize((max(2, int(hs.width * u)), max(2, int(hs.height * u))), Image.BILINEAR)
            img.alpha_composite(hh, (int(745 - hh.width / 2), int(y - hh.height / 2)))
        d = ImageDraw.Draw(img)
        d.text((745, y - 72), "½", font=F(max(4, int(58 * u))), fill=(255, 90, 70), stroke_width=5, stroke_fill=(16, 10, 16), anchor='mm')

def window(img, t):
    """soupirail à barreaux : pluie + éclairs"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 468, 340, 612, 470
    fa = flash_amt(t)
    sky = tuple(int(c + (235 - c) * fa) for c in (18, 26, 52))
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], radius=16, fill=(40, 30, 38), outline=(16, 10, 16), width=5)
    d.rectangle([x0, y0, x1, y1], fill=sky)
    if fa > 0.25:  # zigzag de l'éclair
        rnd = random.Random(int(t * 3)); px, py = x0 + 60 + rnd.random() * 100, y0
        while py < y1:
            nx, ny = px + rnd.uniform(-28, 28), py + rnd.uniform(18, 32)
            d.line([px, py, nx, min(ny, y1)], fill=(255, 255, 230), width=5); px, py = nx, ny
    rnd = random.Random(3)
    for k in range(34):
        sp = 900 + rnd.random() * 400; ph = rnd.random()
        xx = x0 + rnd.random() * (x1 - x0); yy = y0 + ((ph + t * sp / 400) % 1) * (y1 - y0 + 40) - 20
        d.line([xx, yy, xx - 8, yy + 26], fill=(150, 175, 220), width=3)
    for bx in range(x0 + 36, x1, 46):
        d.rectangle([bx - 6, y0, bx + 6, y1], fill=(70, 66, 78), outline=(20, 16, 22), width=2)
    # eau qui ruisselle sous le soupirail
    for k, xx in enumerate((490, 545, 590)):
        yy = y1 + 18 + ((t * 0.6 + k * 0.37) % 1) * 160
        d.ellipse([xx - 5, yy - 8, xx + 5, yy + 8], fill=(120, 160, 220))

def pipe(d, xs, xe, spx, lab, t, on):
    col, dark = (150, 150, 162), (40, 36, 46)
    d.rounded_rectangle([min(xs, xe), SPY - 22, max(xs, xe), SPY + 22], radius=10, fill=col, outline=dark, width=4)
    d.rounded_rectangle([spx - 22, SPY - 22, spx + 22, SPY + 52], radius=10, fill=col, outline=dark, width=4)
    d.rectangle([spx - 30, SPY + 44, spx + 30, SPY + 62], fill=(120, 120, 132), outline=dark, width=3)
    # volant du robinet (tourne quand il coule)
    ang = t * 8 if on else 0
    for k in range(3):
        a = ang + k * math.pi / 3
        d.line([spx + 46 * math.cos(a), SPY - 52 + 14 * math.sin(a), spx - 46 * math.cos(a), SPY - 52 - 14 * math.sin(a)], fill=(200, 50, 45), width=9)
    d.line([spx, SPY - 52, spx, SPY - 22], fill=dark, width=8)
    d.ellipse([spx - 10, SPY - 62, spx + 10, SPY - 42], fill=(200, 50, 45), outline=dark, width=3)
    # pastille lettre (≥ 46 px)
    lx = (xs + spx) / 2 + (0 if lab == 'A' else 0)
    d.ellipse([lx - 40, SPY - 40, lx + 40, SPY + 40], fill=(255, 206, 40) if lab == 'A' else (80, 150, 230), outline=(16, 10, 16), width=5)
    d.text((lx, SPY + 2), lab, font=F(58), fill=(20, 12, 18), anchor='mm')

def barrel(img, t):
    d = ImageDraw.Draw(img)
    fa, fb = flowing(t)
    pipe(d, 250, AX, AX, 'A', t, fa)
    pipe(d, 830, BXP, BXP, 'B', t, fb)
    # filets d'eau (A 2 fois plus épais que B)
    for on, x, wd in ((fa, AX, 22), (fb, BXP, 11)):
        if on:
            for k in range(3):
                off = math.sin(t * 25 + k) * 2
                d.line([x + off + (k - 1) * wd / 3, SPY + 62, x + off + (k - 1) * wd / 3, BTOP + 30], fill=(110, 180, 245) if k == 1 else BLUEW, width=int(wd / 2) + 2)
            for k in range(4):  # éclaboussures
                u = (t * 3 + k * 0.25) % 1
                d.ellipse([x - 4 + (k - 1.5) * 26 * u, BTOP + 22 - 40 * u * (1 - u) * 2, x + 4 + (k - 1.5) * 26 * u, BTOP + 30 - 40 * u * (1 - u) * 2], fill=(150, 200, 255))
    # tonneau
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    pts = []
    for k in range(31):
        u = k / 30; y = BTOP + 20 + u * (BBOT - BTOP - 20)
        r = BR + 18 * math.sin(math.pi * u)
        pts.append((BX + r, y))
    poly = pts + [(2 * BX - x, y) for x, y in reversed(pts)]
    dl.polygon(poly, fill=(140, 88, 44), outline=(50, 30, 14))
    for k in range(-3, 4):  # douelles
        dl.line([BX + k * 34, BTOP + 22, BX + k * 38, BBOT - 2], fill=(110, 68, 34), width=3)
    for yy in (BTOP + 50, BBOT - 40):  # cerclages
        u = (yy - BTOP - 20) / (BBOT - BTOP - 20); r = BR + 18 * math.sin(math.pi * u)
        dl.rectangle([BX - r - 2, yy - 9, BX + r + 2, yy + 9], fill=(90, 90, 100), outline=(30, 26, 34), width=3)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    # ouverture + surface d'eau
    d.ellipse([BX - BR, BTOP, BX + BR, BTOP + 44], fill=(40, 24, 14), outline=(50, 30, 14), width=5)
    lv = level(t)
    d.ellipse([BX - BR + 14, BTOP + 8, BX + BR - 14, BTOP + 38], fill=tuple(int(c * (0.45 + 0.55 * lv)) for c in BLUEW))
    # jauge vitrée sur le devant : niveau + « PLEIN » en haut
    gx0, gx1, gy0, gy1 = BX - 30, BX + 30, BTOP + 70, BBOT - 58
    d.rounded_rectangle([gx0 - 6, gy0 - 6, gx1 + 6, gy1 + 6], radius=14, fill=(30, 20, 14))
    d.rounded_rectangle([gx0, gy0, gx1, gy1], radius=10, fill=(200, 220, 235))
    yl = gy1 - (gy1 - gy0) * lv
    wav = 3 * math.sin(t * 6)
    d.rounded_rectangle([gx0, yl + wav, gx1, gy1], radius=8, fill=BLUEW)
    d.line([gx0 - 14, gy0, gx1 + 14, gy0], fill=(255, 80, 60), width=5)

def badges(d, t):
    if T_1KG <= t < ANS:
        pass
    if T_HALF <= t < ANS:
        badge(d, 540, 772, "+ LA MOITIÉ DE SON POIDS", ease_back((t - T_HALF) / 0.3), fill=RED, tcol=(255, 255, 255), size=48)
    if T_Q <= t < ANS:
        badge(d, 540, 862, "COMBIEN DE KILOS ?", ease_back((t - T_Q) / 0.3), fill=YEL, size=56)

# --- réponse #45 : 1 seul tas (tout le foin réuni au même endroit)
def answer_scene(img, t):
    u0 = ease_back((t - ANS - 0.05) / 0.35)
    if u0 <= 0: return
    if 'hay' not in G: G['hay'] = hay_img()
    tt = t - T_REP
    sc = 2.7 * pop_at(t, [T_REP + 0.2], 0.35, 0.15) * clamp(u0, 0.05, 1.1)
    hi = G['hay'].resize((int(150 * sc), int(100 * sc)), Image.BILINEAR)
    img.alpha_composite(hi, (int(540 - hi.width / 2), int(1010 - hi.height)))
    d = ImageDraw.Draw(img)
    badge(d, 540, 470, "1 TAS !", ease_back((t - T_REP - 0.2) / 0.3), fill=GREEN, tcol=(255, 255, 255), size=96)
    badge(d, 540, 1090, "3 TAS + 5 TAS RÉUNIS", ease_back((t - T_REP - 0.8) / 0.3), fill=YEL, size=50)
    badge(d, 540, 1200, "= 1 GROS TAS", ease_back((t - T_REP - 1.4) / 0.3), fill=(60, 170, 90), tcol=(255, 255, 255), size=56)

BUBS = [
    ('GARDIEN', "Il pèse combien ?", lambda: s4 - 0.1, lambda: s5 - 0.05, 850, 610, 930),
    ('PRISONNIER', "1 kilo et demi !", lambda: T_FAUX - 0.1, lambda: sQ, 230, 610, 160),
    ('GARDIEN', "HA HA ! Tu es sûr ?", lambda: T_SOURIT, lambda: sQ, 850, 610, 930),
]


def cam(t):
    z, x, y = cam0(t)
    for st in STARTS[:7]:
        if 0 <= t - st < 0.3:
            z *= 1 + 0.07 * (1 - ss((t - st) / 0.3))
    return z, x, y

def cam0(t):
    keys = [(0, 1.10, XP, 920), (0.4, 1.0, 540, 960), (s1 - 0.1, 1.0, 540, 960),
            (s1 + 0.3, 1.05, 540, 930), (s4 - 0.2, 1.05, 540, 930), (s4 + 0.2, 1.04, 620, 960), (s5 - 0.2, 1.04, 620, 960),
            (s5 + 0.3, 1.04, 460, 960), (T_SOURIT - 0.1, 1.04, 460, 960), (T_SOURIT + 0.3, 1.04, 620, 960), (sQ - 0.1, 1.04, 620, 960),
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
    fish_scene(img, t)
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

CHN = [('1,5 KG', 'KILO ET DEMI', '1', 0), ('2 KG', 'KILOS', '2', 0), ('3 KG', 'KILOS', '3', 0)]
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
