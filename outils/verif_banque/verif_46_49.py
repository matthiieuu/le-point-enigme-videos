# Vérification des énigmes #46-#49 (ajoutées le 08/12) : une seule bonne réponse parmi les 3 choix.
from fractions import Fraction as Fr
from itertools import product
res = {}
# #46 LES TAS DE FOIN : 3 tas + 5 tas réunis en un seul endroit -> combien de tas ? (on réunit = 1 tas)
tas = [3, 5]; reunis = 1 if sum(tas) > 0 else 0
res['#46'] = ([8, 1, 2], reunis)
# #47 LE POISSON : il pèse 1 kg + la moitié de son poids. x = 1 + x/2
sols = [x for x in [Fr(k, 2) for k in range(1, 20)] if x == 1 + x / 2]
assert len(sols) == 1; res['#47'] = ([Fr(3, 2), 2, 3], sols[0])
# #48 LES CANARDS EN FILE : un canard a exactement 2 canards devant lui, un canard a exactement 2 canards derrière lui,
# un canard est au milieu (1 devant, 1 derrière). Nombre MINIMUM de canards ?
def ok(n):
    pos = range(n)
    return any(p == 2 for p in pos) and any(n - 1 - p == 2 for p in pos) and any(p >= 1 and n - 1 - p >= 1 and p == n - 1 - p for p in pos)
mini = min(n for n in range(1, 20) if ok(n))
res['#48'] = ([5, 3, 7], mini)
# #49 LES DEUX SOLDES : 100 €, −20 % puis encore −20 % -> prix final ?
p = Fr(100) * Fr(80, 100) * Fr(80, 100)
res['#49'] = ([60, 64, 80], p)
for k, (ch, sol) in res.items():
    good = [c for c in ch if c == sol]
    assert len(good) == 1, (k, ch, sol)
    print(k, '->', sol)
print('ok : solution unique parmi les choix')
