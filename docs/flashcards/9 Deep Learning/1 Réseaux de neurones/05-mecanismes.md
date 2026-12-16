---
tags: [deep-learning, fonctionnement]
---
# Mécanismes internes d'un réseau

- À quoi sert **ReLU** dans les couches cachées ? :: À ajouter de la non-linéarité à faible coût. Son gradient vaut 1 pour les valeurs positives, ce qui limite le vanishing gradient.
- Qu'est-ce qu'un neurone **ReLU mort** ? :: Un neurone dont l'entrée est toujours négative : il sort 0, son gradient est nul et il n'apprend plus. *Leaky ReLU* l'évite.
- Pourquoi la **sigmoïde** gêne-t-elle l'apprentissage dans les couches cachées ? :: Sa pente vaut au plus 0,25 et tend vers 0 aux extrêmes : multipliés couche après couche, les gradients s'annulent.
- À quoi sert le **biais** d'un neurone ? :: À décaler le seuil d'activation : le neurone peut répondre même si toutes ses entrées valent 0.

***

Comment la **rétropropagation** calcule-t-elle le gradient d'un poids ?
::
Par la **dérivation en chaîne** : elle multiplie les effets successifs, de la sortie vers le poids.

Pour un neurone $z = wx + b$, $a = f(z)$ et un coût $L$ :

$$\frac{\partial L}{\partial w} = \frac{\partial L}{\partial a} \times \frac{\partial a}{\partial z} \times x$$

Les résultats d'une couche sont réutilisés pour la précédente : un seul passage retour suffit.

***

Comment **softmax** transforme-t-elle des scores en probabilités ?
::
$$p_k = \frac{e^{z_k}}{\sum_j e^{z_j}}$$

1. L'exponentielle rend tous les scores positifs et accentue les écarts
2. La division par la somme les ramène à un total de 1

***

Que mesure l'**entropie croisée**, et comment ?
::
L'écart entre les probabilités prédites et la vraie classe : $L = -\ln(p_{\text{vraie classe}})$

- Vraie classe prédite à 0,9 → $L \approx 0{,}11$
- Vraie classe prédite à 0,1 → $L \approx 2{,}30$

***

Comment la **batch normalization** fonctionne-t-elle ?
::
1. Elle calcule la moyenne et la variance du **lot**
2. Elle normalise : $\hat{z} = \dfrac{z - \mu}{\sqrt{\sigma^2 + \varepsilon}}$
3. Elle réajuste avec deux paramètres **appris** : $\gamma \hat{z} + \beta$

À l'inférence, elle utilise des moyennes mobiles calculées pendant l'entraînement, pas celles du lot.

***

Comment le **dropout** fonctionne-t-il à l'entraînement et à l'inférence ?
::
- **Entraînement** : chaque neurone est mis à 0 avec une probabilité $p$, et les autres sont divisés par $1 - p$ pour garder la même moyenne
- **Inférence** : aucun neurone n'est coupé, rien à corriger
