---
tags: [auto-encodeur, entraînement, adam]
---
# Fonctionnement interne et entraînement

- À quoi sert l'optimiseur **Adam** dans un auto-encodeur ? :: À mettre à jour les poids de l'encodeur et du décodeur après chaque lot, pour faire baisser l'erreur de reconstruction.
- Pourquoi l'encodeur et le décodeur s'entraînent-ils **ensemble** ? :: Une seule perte est calculée en sortie : son gradient traverse le décodeur, puis l'encodeur.
- À quoi sert **`model.summary()`** sur un auto-encodeur ? :: À vérifier la forme de sortie de chaque couche, le nombre de paramètres et la taille du goulot.
- Pourquoi mettre une **`sigmoid`** en sortie du décodeur ? :: Elle borne chaque valeur entre 0 et 1, comme les pixels normalisés.
- Que se passe-t-il si le **prétraitement** diffère entre entraînement et production ? :: Les images normales paraissent inhabituelles : l'erreur monte partout, d'où des fausses alertes.
- Que surveiller sur la **courbe d'apprentissage** d'un auto-encodeur ? :: Les pertes d'entraînement et de validation : si celle de validation remonte, il surapprend.

***

Que se passe-t-il dans un auto-encodeur à **chaque lot** d'entraînement ?
::
1. L'**encodeur** transforme le lot $x$ en codes $z$
2. Le **décodeur** produit les reconstructions $\hat{x}$
3. La **perte** (MSE, SSIM…) compare $x$ et $\hat{x}$
4. La **rétropropagation** calcule le gradient de chaque poids
5. **Adam** met à jour les poids

***

Suivre une image **256×256×3** dans un auto-encodeur à 3 convolutions et 3 convolutions transposées (pas de 2 ; 32, 64 puis 128 filtres).
::
| Étape | Forme de sortie |
|---|---|
| Entrée | 256×256×3 |
| Convolution 1 | 128×128×32 |
| Convolution 2 | 64×64×64 |
| Convolution 3 (goulot) | 32×32×128 |
| Transposée 1 | 64×64×64 |
| Transposée 2 | 128×128×32 |
| Transposée 3 | 256×256×3 |

***

À quoi sert une **convolution transposée**, et comment fonctionne-t-elle ?
::
Elle **agrandit** les feature maps, avec des poids appris.

1. Chaque valeur d'entrée multiplie tout le filtre
2. Le résultat est posé sur la sortie, en avançant du pas (*stride*)
3. Là où les copies se recouvrent, on additionne

***

D'où vient le **motif en damier** des convolutions transposées, et comment l'éviter ?
::
Quand la taille du filtre n'est pas un multiple du pas, les recouvrements sont inégaux : certains pixels reçoivent plus de contributions.

- Choisir un filtre multiple du pas (4×4 avec un pas de 2)
- Ou utiliser `UpSampling2D` puis `Conv2D`

***

Comment détecter une anomalie avec un auto-encodeur, **de l'entraînement à la décision** ?
::
1. **Entraîner** sur des exemples normaux seulement
2. **Mesurer** l'erreur de reconstruction de chaque exemple
3. **Fixer un seuil** sur une validation normale (95ᵉ ou 99ᵉ percentile)
4. **Décider** : erreur au-dessus du seuil → anomalie
5. **Localiser** avec la carte $\lvert x - \hat{x} \rvert$

***

Quel effet ont les **réglages** d'un auto-encodeur, trop petits ou trop grands ?
::
| Réglage | Trop petit | Trop grand |
|---|---|---|
| Goulot | tout est flou | recopie aussi les anomalies |
| Filtres, profondeur | rate les détails | apprend même l'inhabituel, plus lent |
| Époques | sous-apprentissage | surapprentissage |

***

Comment fonctionne l'**early stopping** avec `patience=5` et `restore_best_weights=True` ?
::
1. Après chaque époque, on mesure la perte de validation
2. Si elle ne s'améliore pas pendant **5 époques** de suite, on arrête
3. On remet les poids de la **meilleure** époque

***

Comment obtenir **un score par image** à partir de l'erreur de reconstruction ?
::
On réduit la carte d'erreur $(x - \hat{x})^2$ à un seul nombre :

- **Moyenne** : bonne pour une anomalie étendue
- **Maximum** ou percentile élevé : bon pour une petite anomalie, mais plus sensible au bruit
