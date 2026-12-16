---
tags: [deep-learning, cnn, fonctionnement]
---
# Calculs et fonctionnement interne

- À quoi sert la convolution, plutôt qu'une couche `Dense`, sur une **image** ? :: À détecter un motif où qu'il soit, avec les mêmes poids partout : beaucoup moins de paramètres.
- À quoi sert le **padding** ? :: À ajouter des pixels au bord de l'image, pour ne pas perdre les bords ni réduire la taille de sortie (`padding="same"`).
- À quoi sert le **stride** ? :: À fixer le déplacement du filtre à chaque étape : un pas de 2 divise la hauteur et la largeur par deux.
- Qu'est-ce que le **champ réceptif** d'un neurone de CNN ? :: La zone de l'image d'origine qui influence sa valeur. Il grandit avec la profondeur, d'où des motifs plus complexes.
- À quoi sert **`GlobalAveragePooling2D`** ? :: À résumer chaque feature map par sa moyenne : un vecteur court, avec moins de paramètres ensuite qu'un `Flatten`.

***

Quelle est la **taille de sortie** d'une convolution ?
::
$$\left\lfloor \frac{n + 2p - k}{s} \right\rfloor + 1$$

$n$ : taille d'entrée, $k$ : filtre, $p$ : padding, $s$ : pas

Exemple : $n = 28$, $k = 3$, $p = 0$, $s = 1$ → **26**

***

Combien de **paramètres** dans une `Conv2D` de 32 filtres 3×3 sur une image RVB ?
::
$(k \times k \times \text{canaux d'entrée} + 1) \times \text{filtres}$

$(3 \times 3 \times 3 + 1) \times 32 = \mathbf{896}$

Le +1 est le biais. Ce nombre ne dépend pas de la taille de l'image.

***

Calculer une étape de **convolution** : zone `[[1, 2], [3, 4]]`, filtre `[[1, 0], [0, −1]]`.
::
On multiplie case par case, puis on additionne :

$1 \times 1 + 2 \times 0 + 3 \times 0 + 4 \times (-1) = \mathbf{-3}$

(Un biais et une activation s'appliquent ensuite.)

***

Que donne un **max pooling** 2×2 sur la zone `[[1, 5], [3, 2]]`, et à quoi sert-il ?
::
**5**, la plus grande valeur.

Il garde la réponse la plus forte du filtre, réduit la taille et rend le réseau moins sensible à un petit déplacement. Il n'a aucun paramètre à apprendre.
