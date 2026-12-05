# Vérification par calcul / énumération de la banque #42-#45 (ajoutée le 05/12/2026)
from fractions import Fraction as Fr
res = {}
# #42 L'ÂGE DE LA SŒUR : Paul a 6 ans, sa sœur a la moitié de son âge. Quand Paul aura 70 ans, quel âge aura-t-elle ? Choix 35 / 67 / 64
paul, soeur = 6, Fr(6, 2); res[42] = 70 - (paul - soeur); assert res[42] == 67
# #43 LE PRIX DU MARCHAND : 100 €, prix monté de 50 %, puis baissé de 50 %. Nouveau prix ? Choix 100 / 75 / 125 €
res[43] = Fr(100) * Fr(3, 2) * Fr(1, 2); assert res[43] == 75
# #44 LES DEUX ROBINETS : A remplit le tonneau en 3 h, B en 6 h. Les deux ensemble ? Choix 4,5 / 2 / 3 h
res[44] = 1 / (Fr(1, 3) + Fr(1, 6)); assert res[44] == 2
# #45 QUI A VOLÉ LA CLÉ ? Léa : « C'est Hugo. » Hugo : « C'est Nina. » Nina : « Ce n'est pas moi. » UN SEUL MENT. Choix LÉA / HUGO / NINA
sol = []
for c in ['LÉA', 'HUGO', 'NINA']:
    v = [c == 'HUGO', c == 'NINA', c != 'NINA']
    if v.count(False) == 1: sol.append(c)
assert sol == ['HUGO']; res[45] = sol[0]
for k, v in res.items(): print(f'#{k} ->', v)
print('ok : solution unique parmi les choix')
