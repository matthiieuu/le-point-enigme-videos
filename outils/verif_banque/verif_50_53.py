# Vérification des énigmes #50-#53 (ajoutées le 12/12) : une seule bonne réponse parmi les 3 choix.
from itertools import combinations, product
res = {}

# #50 LES TARTINES : 3 tartines à griller des 2 côtés, la poêle tient 2 tartines, 1 face = 1 minute.
# Minimum de minutes ? -> recherche exhaustive (à chaque minute on choisit ≤ 2 faces de tartines différentes).
def min_minutes():
    faces = [(i, f) for i in range(3) for f in range(2)]
    for m in range(1, 7):
        for plan in product([c for k in (1, 2) for c in combinations(faces, k) if len({x[0] for x in c}) == k], repeat=m):
            if len({f for step in plan for f in step}) == 6: return m
res['#50'] = ([4, 3, 6], min_minutes())

# #51 LES POIGNÉES DE MAIN : 4 personnes, chacune serre la main de chaque autre une seule fois. Combien de poignées ?
res['#51'] = ([12, 6, 8], len(list(combinations(range(4), 2))))

# #52 L'ÉCHELLE DU BATEAU : échelle fixée au bateau, 2 barreaux sous l'eau ; la marée monte de 30 cm/h pendant 3 h.
# Le bateau flotte : il monte avec l'eau -> la partie immergée ne change pas.
eau = 0.0; bateau = 0.0; immerges0 = 2
for h in range(3): eau += 0.30; bateau += 0.30   # flottaison : le bateau suit le niveau
res['#52'] = ([5, 2, 3], immerges0 + round((eau - bateau) / 0.30))

# #53 LES CHATS DE LA SALLE : salle carrée, un chat dans chaque coin, chaque chat voit 3 chats. Combien de chats ?
coins = [(0, 0), (0, 1), (1, 0), (1, 1)]
assert all(len([c for c in coins if c != x]) == 3 for x in coins)
res['#53'] = ([16, 4, 12], len(coins))

for k, (ch, sol) in res.items():
    assert sum(c == sol for c in ch) == 1, k
    print(k, '->', sol)
print('ok : solution unique parmi les choix')
