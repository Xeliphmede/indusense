---
tags: [algorithmes, supervisé]
---
# k-NN, Naive Bayes, SVM, réseaux

- **k-NN** (k plus proches voisins) ::: Prédit selon le vote ou la moyenne des k exemples les plus proches.
- Comment se passe l'**entraînement** de k-NN ? :: Il n'y en a pas : le modèle mémorise les données. C'est la prédiction qui est lente.
- **Naive Bayes** ::: Multiplie les probabilités de chaque indice, pour chaque classe, et garde la classe la plus probable.
- Pourquoi **Naive Bayes** est-il dit « naïf » ? :: Il suppose les variables indépendantes entre elles, ce qui est souvent faux mais efficace.
- Pour quelle tâche **Naive Bayes** est-il particulièrement adapté ? :: La classification de textes, par exemple un filtre anti-spam.
- **SVM** ::: Trace la frontière qui sépare les classes avec la plus grande marge possible.
- Que sont les **vecteurs de support** d'un SVM ? :: Les points les plus proches de la frontière, les seuls qui comptent pour la placer.
- À quoi sert le **noyau** (*kernel*) d'un SVM ? :: À obtenir une frontière courbe quand une droite ne suffit pas.

***

Comment un **réseau de neurones** apprend-il ?
::
1. Il prédit, couche après couche
2. On mesure l'erreur
3. La **rétropropagation** ajuste les poids
4. On recommence sur de nombreuses époques

***

Associer chaque architecture à ses données : **CNN**, **RNN / LSTM**, **Transformer**.
::
- CNN → images
- RNN / LSTM → séquences
- Transformer → langage (LLM)

***

Quand préférer un **réseau de neurones** à un modèle à base d'arbres ?
::
Sur des données **non tabulaires** (images, son, texte) et en **gros volume**.
