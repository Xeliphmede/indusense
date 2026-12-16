---
tags: [glossaire, deep-learning, vision]
---
# Deep learning et vision

- **Poids** (réseau de neurones) ::: Les coefficients des connexions entre neurones, ajustés pendant l'entraînement. ^fy96vxtey
- **Fonction d'activation** ::: La fonction, en général non linéaire, appliquée à la somme pondérée calculée par un neurone. ^u8k29b36i
- **ReLU** ::: La fonction d'activation $\max(0, x)$ : elle remplace les valeurs négatives par 0 et garde les autres. ^dciq5yf3c
- **Softmax** ::: La fonction qui transforme des scores en probabilités dont la somme vaut 1, une par classe. ^jybhkpic3
- **Batch** (lot) ::: Le groupe d'exemples traités avant une mise à jour des poids. ^yjxrkhcxc
- **Gradient** ::: Le vecteur des dérivées de la fonction de coût par rapport aux paramètres : il pointe vers la plus forte hausse du coût. ^fk2aqz93e
- **Espace latent** ::: L'espace des représentations internes, souvent compressées, qu'un modèle apprend de ses données. ^jftunyqdt
- **Checkpoint** ::: Une sauvegarde du modèle pendant l'entraînement. ^qkb6q4axz
- **Courbe de loss** ::: L'évolution de l'erreur au fil des époques, en entraînement et en validation. ^wbrfse46b
- **Données hors distribution** ::: Des données très différentes de celles de l'entraînement, sur lesquelles le modèle est peu fiable. ^v9pbncxsu
- **Attaque adversariale** ::: Une petite modification volontaire de l'entrée, presque invisible, qui trompe le modèle. ^ksqsa7vm3
- **Human in the loop** ::: Garder un humain qui vérifie ou valide les décisions du modèle. ^p3yfzuvv3

***

Sur des courbes de loss, comment reconnaître le **surapprentissage** ?
::
La loss d'**entraînement** continue de baisser, mais celle de **validation** remonte.
^bam3ac2im
