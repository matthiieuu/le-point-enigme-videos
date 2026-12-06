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


# #42 L'ÂGE DE LA SŒUR (06/12) — dérivée de video41.py.
# Gardés : T23 (3 choix visibles dès 0,0 s), T24 (prisonnier enchaîné + gardien).
# À confirmer -> conservés : T32 (hook sans bandeau), T37 (légende courte), T39 (hook question chiffrée + enjeu),
# T40 (objet animé et sonore dès 0,0 s : les 2 cadres tombent et se balancent sur le mur, « clac » de bois).
# Test du jour : T41 — transformation visuelle : Paul vieillit / rajeunit sous nos yeux dans son cadre
# (70 ans au hook -> retour à 6 ans au mot « 6 » -> 70 ans au mot « 70 »), compteur d'âge qui défile + tic-tac rapide.
NUM = "42"; TITRE = "L'ÂGE DE LA SŒUR"; CONTRAINTE = "SA LIBERTÉ EN JEU"
TITRE_HIER = "LE SEAU DU PUITS"
HOOK = ["PAUL A 70 ANS :", "ET SA SŒUR ?", "SINON, PRISON !"]
CHR = 6.0
D = json.load(open('durees.json'))
SUBS = ["Paul a 70 ans : et sa sœur ? Sinon, prison !",
        "Paul a 6 ans.",
        "Sa sœur a la moitié de son âge.",
        "GARDIEN : Quand Paul aura 70 ans, quel âge aura sa sœur ?",
        "PRISONNIER : 35 ! GARDIEN : Ha ha ! Tu es sûr ?",
        "35, 67, ou 64 ans ?",
        "Écris ta réponse en commentaire !",
        "Hier : 2 kilos ! L'eau pesait 8 kilos."]
SPLIT4 = json.load(open('split.json'))['split4']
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
FADE = sA + D[7] + 0.25
T = FADE + 0.4
STARTS = [s0, s1, s2, s3, s4, sQ, sC, sA]
NF = int(round(T * FPS))
KEY = [["paul", "70", "sœur", "prison"], ["paul", "6"], ["moitié", "âge"], ["70", "âge", "sœur"],
       ["35", "sûr"], ["35", "67", "64"], ["commentaire"], ["2", "kilos", "8"]]
TORCH = [(70, 640), (1010, 430)]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts.py')).read())
def _spread(sub, a, b): return [a + (b - a) * j / len(sub) * 0.9 for j in range(len(sub))]
def _wt4():
    ws = SUBS[4].split(); kg = ws.index('GARDIEN')
    return ws, _spread(ws[:kg], s4, s4 + SPLIT4 - 0.15) + _spread(ws[kg:], s4 + SPLIT4 - 0.1, s4 + D[4])
WT[4] = _wt4()

T_6 = wtime(1, '6') - 0.15
T_HALF = wtime(2, 'moitié') - 0.05
T_70 = wtime(3, '70') - 0.1
STRIKES = []
T_Q = s3 - 0.05
T_FAUX = s4
T_SOURIT = s4 + SPLIT4
T_REP = sA
CHRONO_XY = (540, 1075)
HOOK_END = 1.4; HOOK_UP = 1.75
FAUX_T0 = 0.0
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


CHAR['PAUL'] = dict(x=11, col=(80, 150, 230), hair=(110, 70, 40), style='short', skin=(226, 172, 128))
CHAR['SŒUR'] = dict(x=23, col=(230, 110, 160), hair=(150, 80, 40), style='bun', skin=(236, 186, 140))
GREY = (215, 215, 222)
T_DOWN = T_6 - 0.35          # 70 -> 6 (retour en arrière)
def paul_age(t):
    if t < T_DOWN: return 70.0
    if t < T_70: return 70.0 - 64.0 * ss((t - T_DOWN) / 0.6)
    return 6.0 + 64.0 * ss((t - T_70) / 1.2)

def swing(t):
    """T40 : les 2 cadres tombent sur le mur à 0,0 s puis se balancent ; petit sursaut à chaque changement d'âge"""
    ang = 9 * math.exp(-t * 3.2) * math.cos(t * 11)
    dy = -80 * math.exp(-t * 9) * math.cos(t * 17) if t < 1.2 else 0
    for t0 in (T_DOWN, T_70):
        if 0 <= t - t0 < 1.2: ang += 3 * math.exp(-(t - t0) * 4) * math.sin((t - t0) * 14)
    return ang, dy

def face_img(name, t, u_age, scale):
    c = CHAR[name]; base = dict(c)
    if name == 'PAUL':
        c['hair'] = tuple(int(base['hair'][k] + (GREY[k] - base['hair'][k]) * clamp(u_age)) for k in range(3))
    im = draw_person(name, t, 0, (t % 3.4) < 0.12, 0, label=' ')
    CHAR[name] = base
    im = im.crop((0, 110, 300, 400))
    if name == 'PAUL' and u_age > 0.3:
        dd = ImageDraw.Draw(im); a = int(255 * clamp((u_age - 0.3) / 0.4))
        for k in range(3):   # rides + moustache blanche + lunettes
            dd.arc([110, 52 + k * 12, 190, 78 + k * 12], 200, 340, fill=(150, 100, 80, a), width=3)
        dd.chord([112, 158, 188, 196], 180, 360, fill=GREY + (a,))
        for sgn in (-1, 1):
            dd.ellipse([150 + sgn * 30 - 20, 108, 150 + sgn * 30 + 20, 136], outline=(40, 30, 30, a), width=4)
        dd.line([160, 122, 140, 122], fill=(40, 30, 30, a), width=4)
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)

FR = [('PAUL', 410, 600, 230, 250, 0.72), ('SŒUR', 670, 625, 200, 225, 0.56)]
def frame_box(img, t, name, cx, top, fw, fh, sc, ang, dy, inner):
    lay = Image.new('RGBA', (fw + 60, fh + 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 30, 40
    d.line([ox + fw / 2, 0, ox + 20, oy], fill=(150, 130, 100), width=4); d.line([ox + fw / 2, 0, ox + fw - 20, oy], fill=(150, 130, 100), width=4)
    d.rounded_rectangle([ox, oy, ox + fw, oy + fh], radius=14, fill=(150, 96, 44), outline=(50, 30, 14), width=6)
    d.rectangle([ox + 18, oy + 18, ox + fw - 18, oy + fh - 18], fill=(58, 50, 74))
    inner(lay, d, ox + 18, oy + 18, fw - 36, fh - 36)
    lay = lay.rotate(ang, resample=Image.BICUBIC, center=(ox + fw / 2, 0))
    img.alpha_composite(lay, (int(cx - fw / 2 - ox), int(top - oy + dy)))

def plate(d, cx, y, name, age_txt, col, qcol=None, u=1.0):
    f1, f2 = F(38), F(60)
    w = max(d.textlength(age_txt, font=f2), d.textlength(name, font=f1)) + 50
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + 128], radius=20, fill=(250, 240, 220), outline=col, width=7)
    d.text((cx, y + 30), name, font=f1, fill=col, anchor='mm')
    d.text((cx, y + 88), age_txt, font=F(60 * u), fill=qcol or (30, 20, 26), anchor='mm')

def portraits(img, d, t):
    ang, dy = swing(t)
    age = paul_age(t); ua = (age - 6) / 64
    # Paul
    def inner_p(lay, dd, x, y, w, h):
        fi = face_img('PAUL', t, ua, 0.6 + 0.12 * ua)
        lay.alpha_composite(fi, (int(x + w / 2 - fi.width / 2), int(y + h - fi.height + 6)))
    cx, top, fw, fh, _ = FR[0][1:]
    frame_box(img, t, 'PAUL', cx, top, fw, fh, 1, ang, dy, inner_p)
    # sœur : visible seulement quand Paul a 6 ans ; sinon « ? »
    hidden = not (T_DOWN + 0.4 <= t < T_70 + 0.3)
    def inner_s(lay, dd, x, y, w, h):
        if not hidden:
            fi = face_img('SŒUR', t + 1, 0, 0.5)
            lay.alpha_composite(fi, (int(x + w / 2 - fi.width / 2), int(y + h - fi.height + 6)))
        else:
            pul = 1 + 0.08 * math.sin(t * 7)
            text_stroke(dd, (x + w / 2, y + h / 2 + 6), "?", F(int(130 * pul)), (235, 50, 45), sw=6)
    cx2, top2, fw2, fh2, _ = FR[1][1:]
    frame_box(img, t, 'SŒUR', cx2, top2, fw2, fh2, 1, -ang * 0.8, dy * 0.9, inner_s)
    d = ImageDraw.Draw(img)
    a_int = int(round(age))
    spin = (T_DOWN <= t < T_DOWN + 0.6) or (T_70 <= t < T_70 + 1.2)
    plate(d, 410, 865, "PAUL", f"{a_int} ANS", (60, 120, 210), u=1.12 if spin else 1.0)
    plate(d, 670, 865, "SŒUR", "? ANS" if hidden else "PETITE", (210, 80, 140), qcol=(220, 40, 40) if hidden else None)

def badges(d, t):
    if T_6 <= t < ANS:
        badge(d, 270, 455, "PAUL : 6 ANS", ease_back((t - T_6) / 0.3), fill=(40, 100, 220), tcol=(255, 255, 255), size=44)
    if T_HALF <= t < ANS:
        badge(d, 780, 455, "SŒUR : LA MOITIÉ", ease_back((t - T_HALF) / 0.3), fill=YEL, size=44)
    if T_70 + 0.9 <= t < ANS:
        badge(d, 540, 548, "PAUL 70 ANS : SŒUR = ?", ease_back((t - T_70 - 0.9) / 0.3), fill=RED, tcol=(255, 255, 255), size=52)

# --- réponse #41 : 2 KG (plein 10, moitié 6 -> la moitié de l'eau pèse 4, toute l'eau 8, le seau vide 2)
def answer_scene(img, t):
    d = ImageDraw.Draw(img)
    cx, cy, r = 540, 760, 110
    u0 = ease_back((t - ANS - 0.05) / 0.35)
    if u0 <= 0: return
    for yy in range(340, cy - r - 10, 26):
        d.ellipse([cx - 8, yy, cx + 8, yy + 22], outline=(170, 170, 182), width=4)
    d.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=(120, 74, 40), outline=(40, 24, 14), width=6)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 234, 206), outline=(70, 44, 20), width=5)
    for k in range(13):
        a = math.radians(-135 + 270 * k / 12); r0 = r * (0.72 if k % 2 == 0 else 0.8)
        d.line([cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r * 0.9 * math.sin(a), cy - r * 0.9 * math.cos(a)], fill=(60, 40, 30), width=5 if k % 2 == 0 else 3)
    kg = 2 + 4 * math.exp(-max(0, t - ANS) * 5) * math.cos((t - ANS) * 14)
    a = math.radians(-135 + 270 * kg / 12)
    d.line([cx, cy, cx + r * 0.78 * math.sin(a), cy - r * 0.78 * math.cos(a)], fill=(210, 40, 40), width=8)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(200, 40, 40))
    d.text((cx, cy + r * 0.45), "2 KG", font=F(44), fill=(30, 20, 20), anchor='mm')
    d.line([cx, cy + r + 12, cx, 905], fill=(170, 170, 182), width=7)
    d.arc([cx - 135, 920, cx + 135, 1080], 180, 360, fill=(120, 120, 132), width=9)
    tl, tr, bl, br, top, bot = cx - 140, cx + 140, cx - 108, cx + 108, 995, 1190
    d.polygon([(tl, top), (tr, top), (br, bot), (bl, bot)], fill=(70, 72, 84), outline=(30, 30, 38))
    for yy in (top + 30, bot - 30):
        x0 = tl + (bl - tl) * (yy - top) / (bot - top); x1 = tr + (br - tr) * (yy - top) / (bot - top)
        d.line([x0, yy, x1, yy], fill=(130, 132, 146), width=8)
    d.line([tl - 6, top, tr + 6, top], fill=(150, 152, 166), width=10)
    badge(d, 540, 450, "VIDE = 2 KG !", ease_back((t - T_REP - 0.25) / 0.3), fill=GREEN, tcol=(255, 255, 255), size=96)
    badge(d, 540, 1300, "L'EAU PÈSE 8 KG", ease_back((t - T_REP - 1.0) / 0.3), fill=(40, 100, 220), tcol=(255, 255, 255), size=56)
    badge(d, 540, 590, "10 − 8 = 2", ease_back((t - T_REP - 1.3) / 0.3), fill=YEL, size=50)

BUBS = [
    ('GARDIEN', "Et à 70 ans ?", lambda: s3 - 0.1, lambda: s4 - 0.05, 870, 730, 930),
    ('PRISONNIER', "35 ans !", lambda: T_FAUX - 0.1, lambda: sQ, 170, 730, 160),
    ('GARDIEN', "HA HA ! Tu es sûr ?", lambda: T_SOURIT, lambda: sQ, 870, 730, 930),
]

def cam(t):
    z, x, y = cam0(t)
    for st in STARTS[:6]:
        if 0 <= t - st < 0.3:
            z *= 1 + 0.07 * (1 - ss((t - st) / 0.3))
    return z, x, y

def cam0(t):
    keys = [(0, 1.10, XP, 920), (0.4, 1.0, 540, 960), (s1 - 0.1, 1.0, 540, 960),
            (s1 + 0.3, 1.04, 540, 930), (s3 - 0.2, 1.04, 540, 930), (s3 + 0.2, 1.04, 620, 960), (s4 - 0.2, 1.04, 620, 960),
            (s4 + 0.3, 1.04, 460, 960), (T_SOURIT - 0.1, 1.04, 460, 960), (T_SOURIT + 0.3, 1.04, 620, 960), (sQ - 0.1, 1.04, 620, 960),
            (sQ + 0.4, 1.0, 540, 960), (CE, 1.03, 540, 1000), (CE + 0.6, 1.02, 540, 980), (ANS, 1.02, 540, 980)]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(1e-6, b[0] - a[0]))
            if a[0] == 0: u = 1 - (1 - clamp((t - a[0]) / (b[0] - a[0]))) ** 3
            return tuple(a[k] + (b[k] - a[k]) * u for k in (1, 2, 3))
    return keys[-1][1:]

def shake(t):
    sx = sy = 0
    for hh, amp in [(0.0, 16), (0.15, 10), (T_DOWN, 6), (T_70, 8), (T_HALF, 4), (T_FAUX, 12), (T_SOURIT, 14), (sQ, 8), (STAMP, 18)]:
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
    for i in (3, 4): G[f'env{i}'] = mouth_env(i)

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
    pm = mouth_at(4, t) if T_FAUX <= t < T_SOURIT - 0.1 else 0
    gm = mouth_at(3, t) or (mouth_at(4, t) if t >= T_SOURIT - 0.05 else 0)
    mood = -1 if t < T_FAUX - 0.6 else 0
    portraits(img, ImageDraw.Draw(img), t)
    im = draw_person('GARDIEN', t + 1, gm, (t % 2.9) < 0.12, 1 if t >= T_SOURIT else 0, label='GARDIEN')
    img.alpha_composite(im, (int(XG - 150), PY))
    im = draw_person('PRISONNIER', t, pm, (t % 3.2) < 0.12, mood, label='PRISONNIER')
    img.alpha_composite(im, (int(XP - 150), PY))
    d = ImageDraw.Draw(img)
    chains(d)
    badges(d, t)
    for (who, txt, t0f, t1f, cx, cy, tx) in BUBS:
        t0, t1 = t0f(), t1f()
        if t0 <= t < t1:
            small_bubble(img, d, cx, cy, txt, CHAR[who]['col'], ease_back((t - t0) / 0.25), int((t - t0 - 0.15) * 30), tail_x=tx, maxw=360)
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

CHN = [('35', 'ANS', '35', 0), ('67', 'ANS', '67', 0), ('64', 'ANS', '64', 0)]
CHC = [(255, 150, 40), (80, 150, 230), (180, 110, 230)]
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
        print('T', T, 'CS', CS, 'ANS', ANS, 'starts', [round(x, 2) for x in STARTS], 'faux', T_FAUX)
    else:
        json.dump({'T': T, 'starts': STARTS, 'CS': CS, 'CE': CE, 'CHR': CHR, 'STAMP': STAMP, 'ANS': ANS, 'FADE': FADE, 'FAUXT': T_FAUX,
                   'T6': T_6, 'TDOWN': T_DOWN, 'THALF': T_HALF, 'T70': T_70, 'TREP': T_REP, 'SPLIT': T_SOURIT, 'NF': NF}, open('timeline.json', 'w'))
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'video_seule.mp4'], stdin=subprocess.PIPE)
        with mp.Pool(mp.cpu_count(), initializer=init) as pool:
            for k, b in enumerate(pool.imap(work, range(NF), chunksize=4)):
                p.stdin.write(b)
                if k % 150 == 0: print(k, NF, flush=True)
        p.stdin.close(); p.wait()
        print('ok')
