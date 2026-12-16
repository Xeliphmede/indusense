---
tags: [algorithmes, supervisé]
---
# k-NN, Naive Bayes, SVM, réseaux

- **k-NN** (k plus proches voisins) ::: Prédit à partir des k exemples les plus proches : leur vote (classification) ou leur moyenne (régression).
- Comment se passe l'**entraînement** de k-NN ? :: Il n'y en a pas : le modèle mémorise les données. C'est la prédiction qui est lente.
- **Naive Bayes** ::: Applique le théorème de Bayes : multiplie la fréquence de chaque classe par la probabilité de chaque variable dans cette classe, et garde la classe la plus probable.
- Pourquoi **Naive Bayes** est-il dit « naïf » ? :: Il suppose les variables indépendantes entre elles **à l'intérieur de chaque classe**, ce qui est rarement vrai.
- Pour quelle tâche **Naive Bayes** est-il particulièrement adapté ? :: La classification de textes, par exemple un filtre anti-spam.
- **SVM** ::: Cherche l'hyperplan qui sépare les classes avec la plus grande marge possible.
- Que sont les **vecteurs de support** d'un SVM ? :: Les points situés sur la marge, dans la marge ou du mauvais côté : eux seuls déterminent la frontière.
- À quoi sert le **noyau** (*kernel*) d'un SVM ? :: À obtenir une frontière non linéaire, en calculant les similarités comme si les données étaient dans un espace de plus grande dimension.

***

Comment un **réseau de neurones** apprend-il ?
::
1. **Propagation avant** : il calcule une prédiction, couche après couche
2. La **fonction de coût** mesure l'erreur
3. La **rétropropagation** calcule le gradient de chaque poids
4. L'**optimiseur** met à jour les poids
5. On recommence, lot après lot, sur plusieurs époques

***

Associer chaque architecture à ses données : **CNN**, **RNN / LSTM**, **Transformer**.
::
- CNN → images
- RNN / LSTM → séquences (texte, séries temporelles)
- Transformer → séquences, surtout le texte (LLM), et aussi les images (ViT)

***

Quand préférer un **réseau de neurones** à un modèle à base d'arbres ?
::
Sur des données **non tabulaires** (images, son, texte) et en **gros volume**.
