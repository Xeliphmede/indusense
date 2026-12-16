---
tags: [auto-encodeur, perte, ssim]
---
# Pertes de reconstruction : MSE, MAE, SSIM

- À quoi sert la **perte** dans un auto-encodeur ? :: À mesurer l'écart entre l'entrée et sa reconstruction. L'entraînement la minimise, et elle peut ensuite servir de score d'anomalie.
- Que veut dire **SSIM** ? :: *Structural Similarity Index Measure*, un indice de similarité de structure entre deux images.
- À quoi sert la **SSIM** ? :: À mesurer si deux images se ressemblent pour l'œil humain, en comparant de petites zones et non des pixels isolés.
- Comment lire une valeur de **SSIM** ? :: 1 : images identiques. Proche de 0 : aucune structure commune. Elle peut être négative si les structures sont inversées.
- Comment transformer la SSIM en **perte** à minimiser ? :: $L = 1 - SSIM(x, \hat{x})$, car la SSIM augmente quand les images se ressemblent.
- Pourquoi donner `max_val=1.0` à **`tf.image.ssim`** quand les pixels sont dans $[0, 1]$ ? :: C'est l'étendue des valeurs possibles. Elle fixe les constantes $C_1$ et $C_2$ : une mauvaise étendue fausse le score.

***

Comment la **MSE** de reconstruction est-elle calculée, et à quoi est-elle sensible ?
::
$$MSE = \frac{1}{n}\sum_{i=1}^{n}(x_i - \hat{x}_i)^2$$

- $n$ : nombre de valeurs (hauteur × largeur × canaux)
- Chaque pixel est comparé **seul**, sans regarder ses voisins
- Le carré donne beaucoup de poids aux grands écarts

***

Quelle différence entre **MSE** et **MAE** comme perte de reconstruction ?
::
- **MSE** (écarts au carré) : punit surtout les grands écarts, tend à produire des images floues
- **MAE** (écarts absolus) : punit les écarts en proportion, donne souvent des contours un peu plus nets

Les deux comparent pixel à pixel et ignorent la structure.

***

Quelles **trois choses** la SSIM compare-t-elle dans chaque petite zone ?
::
1. La **luminance** : les moyennes $\mu_x$ et $\mu_y$
2. Le **contraste** : les écarts-types $\sigma_x$ et $\sigma_y$
3. La **structure** : la corrélation entre les deux zones, par la covariance $\sigma_{xy}$

***

Comment la **SSIM** est-elle calculée, étape par étape ?
::
1. Une petite fenêtre (souvent 11×11) glisse sur les deux images
2. Dans chaque fenêtre, on calcule moyennes, variances et covariance
3. On obtient une SSIM locale
4. On fait la moyenne de toutes les fenêtres

***

Quelle est la **formule de la SSIM**, et à quoi servent $C_1$ et $C_2$ ?
::
$$SSIM(x, y) = \frac{(2\mu_x\mu_y + C_1)(2\sigma_{xy} + C_2)}{(\mu_x^2 + \mu_y^2 + C_1)(\sigma_x^2 + \sigma_y^2 + C_2)}$$

- Premier facteur : luminance
- Second facteur : contraste et structure
- $C_1$ et $C_2$ : petites constantes qui évitent une division par presque 0 dans les zones uniformes

***

Pourquoi la SSIM **pénalise-t-elle le flou** mieux que la MSE ?
::
Le flou lisse les détails : la variance locale baisse, donc le contraste et la structure se dégradent, et la SSIM chute.

Pour la MSE, une zone floue reste proche de la bonne valeur **en moyenne** : l'erreur paraît faible.

***

Quelle est la limite de la **SSIM** seule, et comment la compenser ?
::
Elle est peu sensible à un léger décalage uniforme de luminosité ou de couleur.

On la combine souvent avec une perte pixel à pixel :

$$L = \alpha\,(1 - SSIM) + (1 - \alpha)\,MAE$$
