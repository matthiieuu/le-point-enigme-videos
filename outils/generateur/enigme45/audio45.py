import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100
TL = json.load(open('timeline.json'))
T = TL['T']; N = int(T * SR) + 1
rng = np.random.default_rng(7)
t = np.arange(N) / SR

def lp(x, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def add(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n] * g
def env(n, a=0.005, dcy=0.5):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / dcy)

mus = np.zeros(N)
bed = np.zeros(N)
# nappe grave (Ré mineur)
for f, g in [(36.71, 0.32), (73.42, 0.18), (110.0, 0.09), (87.31, 0.07)]:
    lfo = 0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t + f)
    bed += g * lfo * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.2 * t))
bed = lp(bed, 400)
# ambiance : grondement + crépitement torches + gouttes
rum = lp(rng.standard_normal(N), 120) * 0.25
crk = hp(rng.standard_normal(N) * (rng.random(N) < 0.0009) * 1.0, 2000)
crk = lp(crk, 6000) * 0.25
mus += rum + crk
# gouttes d'eau du cachot
for at in np.arange(0.7, T, 1.7) + rng.random(len(np.arange(0.7, T, 1.7))) * 0.8:
    n = int(0.12 * SR); tt = np.arange(n) / SR
    add(mus, np.sin(2 * np.pi * (1400 - 600 * tt / 0.12) * tt) * np.exp(-tt * 40), at, 0.05)

def bell(f0=392.0):
    n = int(2.5 * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for r, g, dc in [(1, 1, 1.4), (2.0, 0.5, 0.9), (2.76, 0.35, 0.6), (5.4, 0.2, 0.3)]:
        s += g * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / dc)
    return s * np.minimum(1, tt / 0.003)
def taiko():
    n = int(0.9 * SR); tt = np.arange(n) / SR
    f = 48 + 90 * np.exp(-tt * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
    s += lp(rng.standard_normal(n), 900) * np.exp(-tt * 30) * 0.6
    return s
def impact():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    f = 40 + 120 * np.exp(-tt * 10)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3) * 1.1
    s += lp(rng.standard_normal(n), 3000) * np.exp(-tt * 14) * 0.7
    return s
def thump():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (55 + 30 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 18)
def tick(f):
    n = int(0.05 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + hp(rng.standard_normal(n), 3000) * 0.5) * np.exp(-tt * 120)

for k, st in enumerate(TL['starts']):
    if k == 0 or st >= TL['CS'] - 0.5:
        add(mus, bell([392, 440, 466, 523, 349, 392, 523][k % 7]), st, 0.16)
        add(mus, taiko(), st, 0.55)
add(mus, impact(), TL['FAUXT'], 0.3)  # « 100 € ! »
# #34 : « pop » à chaque numéro de sœur (1-2-3-4), grincement + choc du panneau T34, pièces à la réponse #33
def coin(f0=2400):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * d) for r, g, d in [(1, 1, 8), (1.5, 0.5, 10), (2.7, 0.3, 14)]) * np.minimum(1, tt / 0.002)
def pop(f0):
    n = int(0.15 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f0 + 500 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30)
# #36 : roulement de charrette à l'aller (lent) et au retour (rapide, whoosh), « tchac » du tampon FAUX ? (T36)
def rumble(dur, rate):
    n = int(dur * SR); tt = np.arange(n) / SR
    r = lp(rng.standard_normal(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * rate * tt)) * np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.1)
    for k in np.arange(0, dur, 1 / rate): 
        i = int(k * SR); m = min(int(0.04 * SR), n - i); r[i:i + m] += np.sin(2 * np.pi * 180 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 80) * 0.6
    return r
# #39 : 6 « dong » de l'horloge (cloche grave) sur les 6 ronds, « tok » à « 5 secondes » et à « 12 coups », pièce à la réponse #38
# #41 (T40) : à 0,0 s le seau tombe sur le peson — clang métallique + éclaboussure + « boing » du ressort ;
# glouglou d'écoulement quand l'eau baisse (moitié, puis vide) ; pop à « 10 kilos » ; 3 pops (Léa, Hugo, Nina) à la réponse #40
def clang():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s_ = sum(g * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dc) for f, g, dc in [(523, 1, 3), (1187, 0.6, 4), (1873, 0.4, 6), (2650, 0.25, 9)])
    return s_ * np.minimum(1, tt / 0.001) + hp(rng.standard_normal(n), 2500) * np.exp(-tt * 40) * 0.5
def splash(dur=0.7):
    n = int(dur * SR); tt = np.arange(n) / SR
    return lp(hp(rng.standard_normal(n), 400), 5000) * np.exp(-tt * 6) * np.minimum(1, tt / 0.01)
def boing(at, g=0.3):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    add(mus, np.sin(2 * np.pi * np.cumsum(140 + 60 * np.sin(2 * np.pi * 7 * tt) * np.exp(-tt * 3)) / SR) * np.exp(-tt * 4), at, g)
def gurgle(dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR; s_ = np.zeros(n)
    for k in np.sort(rng.random(14) * (dur - 0.08)):
        i = int(k * SR); m = int(0.06 * SR); u = np.arange(m) / SR
        s_[i:i + m] += np.sin(2 * np.pi * (300 + 900 * u / 0.06 + rng.random() * 200) * u) * np.exp(-u * 50)
    return s_ + lp(rng.standard_normal(n), 900) * 0.25
# #42 (T40 reconduit + T41) : à 0,0 s les 2 cadres tombent sur le mur (clac de bois + grincement) ;
# compteur d'âge : tic-tac rapide + whoosh inversé quand Paul rajeunit (70 -> 6), tic-tac qui accélère quand il vieillit (6 -> 70) ;
# pop sur « 6 », clang du seau à la réponse #41
def clack():
    n = int(0.4 * SR); tt = np.arange(n) / SR
    return (lp(rng.standard_normal(n), 2500) * np.exp(-tt * 35) + np.sin(2 * np.pi * 210 * tt) * np.exp(-tt * 25) * 0.8)
def creak(dur=0.8):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 320 + 120 * np.sin(2 * np.pi * 1.3 * tt)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt)), 2200) * np.exp(-tt * 3) * 0.4
# #43 : pièce + « tchac » d'autocollant à « 100 € », « +50 % », « −50 % » ; pop au « ? € » ; pops à la réponse #42
def slap():
    n = int(0.2 * SR); tt = np.arange(n) / SR
    return lp(rng.standard_normal(n), 3000) * np.exp(-tt * 40) + np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 30) * 0.6
# #44/#45 (T43 orage, reconduit) : pluie continue, tonnerre à chaque éclair ; eau qui coule (A fort, B plus fin) ; pièce à la réponse #43
def thunder(dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    crack = hp(rng.standard_normal(n), 1500) * np.exp(-tt * 18) * 0.8
    roll = lp(rng.standard_normal(n), 160) * (np.exp(-tt * 1.6) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * tt))) * 2.5
    return crack + roll
for f_ in TL['FLASH']: add(mus, thunder(), f_, 0.5 if f_ > 0.5 else 0.35)
rain = lp(hp(rng.standard_normal(N), 1200), 7000) * 0.05
mus += rain
def stream(t0, t1, g, fc):
    if t1 <= t0: return
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    s_ = lp(hp(rng.standard_normal(n), fc), fc * 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * tt))
    s_ *= np.minimum(1, tt / 0.08) * np.minimum(1, (t1 - t0 - tt) / 0.08)
    add(mus, s_, t0, g)
# #45 : froissement de foin + pops sur « 3 tas » / « 5 tas », whoosh + « pouf » de poussière au regroupement, pop au « combien de tas ? »
def rustle(dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    return lp(hp(rng.standard_normal(n), 2500), 9000) * (0.5 + 0.5 * (rng.random(n) < 0.3)) * np.exp(-tt * 9) * np.minimum(1, tt / 0.01)
TG3, TP5, TM = TL['T100'], TL['TUP'], TL['TDN']
for k in range(3): add(mus, pop(600 + 80 * k), TG3 + 0.08 * k, 0.25); add(mus, rustle(), TG3 + 0.08 * k, 0.18)
for k in range(5): add(mus, pop(500 + 60 * k), TP5 + 0.08 * k, 0.25); add(mus, rustle(), TP5 + 0.08 * k, 0.18)
nw2 = int(0.8 * SR); tw2 = np.arange(nw2) / SR
add(mus, lp(hp(rng.standard_normal(nw2), 500), 4000) * np.sin(np.pi * tw2 / 0.8) * 0.8, TM, 0.6)
add(mus, rustle(1.0), TM + 0.1, 0.35)
add(mus, lp(rng.standard_normal(int(0.9 * SR)), 700) * np.exp(-np.arange(int(0.9 * SR)) / SR * 5), TM + 0.6, 0.7)
add(mus, thump(), TM + 0.6, 0.5)
add(mus, pop(700), TL['TQ'], 0.35)
# réponse #44 : l'eau coule dans le tonneau jusqu'à « plein »
stream(TL['TREP'] + 0.1, TL['TREP'] + 1.9, 0.25, 600)
add(mus, coin(2400), TL['TREP'] + 0.25, 0.25); add(mus, coin(2000), TL['TREP'] + 1.75, 0.25)
add(mus, thump(), TL['TREP'] + 0.45, 0.6)
# HOOK : impact + whoosh dès 0,0 s
add(mus, impact(), 0.0, 1.0)
nw = int(0.45 * SR); tw = np.arange(nw) / SR
wh = hp(rng.standard_normal(nw), 900); wh = lp(wh, 5000) * np.exp(-tw * 7) * 0.9
add(mus, wh, 0.0, 1.0)
add(mus, impact(), TL['STAMP'], 0.75)
add(mus, impact(), TL['ANS'], 0.4)
# chrono : cordes tendues, tic-tac, coeur
CS, CE = TL['CS'], TL['CE']
n = int((CE - CS) * SR); tt = np.arange(n) / SR
strings = np.zeros(n)
for f in [146.83, 155.56, 220.0, 233.08, 293.66]:
    ph = 2 * np.pi * f * tt + 0.004 * f * np.sin(2 * np.pi * 5.5 * tt)
    strings += (2 * ((ph / (2 * np.pi)) % 1) - 1)
strings = lp(strings, 1800) * (0.25 + 0.75 * tt / tt[-1]) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * tt)) * 0.07
add(mus, strings, CS)
for s in range(int(TL['CHR'])): add(mus, tick(1800 if s % 2 == 0 else 1300), CS + s, 0.35)
x = 0.0
while x < CE - CS:
    rate = 1.2 + x * 0.25
    add(mus, thump(), CS + x, 0.7); add(mus, thump(), CS + x + 0.16, 0.45)
    x += 1 / rate
# T16 : musique plus rythmée au chrono — pulsation en croches qui accélère (150 -> 190 BPM),
# grosse caisse sur les temps, charleston sur les croches, basse ostinato Ré-Ré-Fa-Mi
def hat():
    n = int(0.06 * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n), 6000) * np.exp(-tt * 70)
def kick():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-tt * 35)) / SR) * np.exp(-tt * 12)
def bassn(f, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    s_ = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt)
    return lp(s_, 500) * np.minimum(1, tt / 0.005) * np.exp(-tt * 6)
x = 0.0; k8 = 0; BASS = [73.42, 73.42, 87.31, 82.41]
while x < CE - CS:
    bpm = 150 + 40 * x / (CE - CS); e8 = 30 / bpm
    if k8 % 2 == 0:
        add(mus, kick(), CS + x, 0.55)
        add(mus, bassn(BASS[(k8 // 2) % 4], e8 * 2), CS + x, 0.35)
    add(mus, hat(), CS + x, 0.16 if k8 % 2 else 0.08)
    x += e8; k8 += 1
# T42 : la nappe ne joue que pendant le hook (fondu 1,8 -> 2,4 s) et à partir du chrono
gate = np.clip((2.4 - t) / 0.6, 0, 1) + np.clip((t - (TL['CS'] - 0.4)) / 0.4, 0, 1)
mus += bed * np.clip(gate, 0, 1)
# réverb légère
ir_n = int(1.3 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / 0.35); ir = lp(ir, 5000); ir /= np.abs(ir).sum() / 6
mus = mus + 0.25 * fftconvolve(mus, ir)[:N]

# voix
voice = np.zeros(N); act = np.zeros(N)
for k, st in enumerate(TL['starts']):
    v, sr = sf.read(f'v{k}.wav')
    v = v + 0.45 * lp(v, 260); v = lp(v, 8500)
    add(voice, v, st); add(act, np.ones(len(v)), st)
vrev = fftconvolve(voice, ir * 0.5)[:N]
voice = voice + 0.12 * vrev
# ducking -60 %
k = int(0.15 * SR); sm = np.convolve(act, np.ones(k) / k, 'same')
duck = 1 - 0.6 * np.clip(sm, 0, 1)
mus *= duck
mus /= np.abs(mus).max() + 1e-9
voice /= np.abs(voice).max() + 1e-9
mix = 0.5 * mus + 0.9 * voice
# fondu de bouclage
F0 = TL['FADE']; fi = t >= F0
mix[fi] *= np.clip(1 - (t[fi] - F0) / 0.4, 0, 1) * 0.7 + 0.3
mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= 0.89 / np.abs(mix).max()
sf.write('mix.wav', np.stack([mix, mix], 1).astype(np.float32), SR)
print('ok', len(mix) / SR)
