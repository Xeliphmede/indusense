---
tags: [glossaire, deep-learning, vision]
---
# Deep learning et vision

- **Poids** (réseau de neurones) ::: Les valeurs que le réseau ajuste pendant l'entraînement.
- **Fonction d'activation** ::: La fonction non linéaire appliquée à la sortie d'un neurone.
- **ReLU** ::: La fonction d'activation qui remplace les valeurs négatives par 0 et garde les autres.
- **Softmax** ::: La fonction qui transforme des scores en probabilités dont la somme vaut 1, une par classe.
- **Batch** (lot) ::: Le groupe d'exemples traités avant une mise à jour des poids.
- **Gradient** ::: La pente de la fonction de coût : il indique dans quel sens modifier un poids.
- **Espace latent** ::: La représentation compressée des données, au milieu d'un auto-encodeur.
- **Checkpoint** ::: Une sauvegarde du modèle pendant l'entraînement.
- **Courbe de loss** ::: L'évolution de l'erreur au fil des époques, en entraînement et en validation.
- **Données hors distribution** ::: Des données très différentes de celles de l'entraînement, sur lesquelles le modèle est peu fiable.
- **Attaque adversariale** ::: Une petite modification volontaire de l'entrée, presque invisible, qui trompe le modèle.
- **Human in the loop** ::: Garder un humain qui vérifie ou valide les décisions du modèle.

***

Sur des courbes de loss, comment reconnaître le **surapprentissage** ?
::
La loss d'**entraînement** continue de baisser, mais celle de **validation** remonte.
