---
tags: [hyperparamètres, méthodes]
---
# Les méthodes

- **Grid search** ::: Teste toutes les combinaisons d'une grille de valeurs. ^xncub74fs
- **Random search** ::: Tire des combinaisons au hasard dans des intervalles choisis, avec un nombre d'essais fixé à l'avance. ^zvnbr2hjh
- **Optimisation bayésienne** ::: Construit un modèle probabiliste du score (souvent un processus gaussien) à partir des essais passés, pour choisir l'essai suivant. ^pmwp2r4mm
- **TPE** ::: *Tree-structured Parzen Estimator* : modélise séparément les bons et les mauvais essais, puis propose des réglages probables chez les bons et rares chez les mauvais. ^prk5g3edt
- **Pruning** ::: Interrompt un essai dont le score intermédiaire est mauvais par rapport aux autres. ^t3tuzjtbq
- **Successive halving** ::: Un tournoi : beaucoup de configurations à petit budget, on garde les meilleures et on augmente leur budget. ^aiwdd4mzh
- **Hyperband** ::: Lance plusieurs successive halving, avec des compromis différents entre le nombre de configurations et leur budget de départ. ^qw83d7r3t
- **Population Based Training** ::: Entraîne plusieurs modèles en parallèle : les moins bons copient les poids et réglages des meilleurs, puis modifient ces réglages. ^ekvxvxrtk
- **Algorithme évolutionnaire** ::: Garde les meilleures configurations, les croise et les fait muter à chaque génération. ^u9db7ty9i
- Quel est le défaut majeur de la **grid search** ? :: L'explosion combinatoire : 4 réglages × 5 valeurs = 625 essais, à multiplier par le nombre de plis. ^p3hhmvras
- Pourquoi **60 essais** suffisent-ils souvent en random search ? :: Ils donnent environ 95 % de chances de tester au moins une configuration parmi les 5 % meilleures ($1 - 0{,}95^{60}$). ^u4pyrx5j9
- Quel est le risque du **pruning** ? :: Couper un « démarreur lent » qui aurait fini premier. ^w7m8vs83p

***

Pourquoi la **random search** bat-elle souvent la grille à budget égal ?
::
Souvent, seuls quelques réglages comptent vraiment, et chaque essai teste une **nouvelle valeur** de chacun.

16 essais : 16 valeurs différentes par réglage, contre 4 avec une grille 4 × 4.
^iyqiakrqr

***

Quelle différence entre **pruning** et **early stopping** ?
::
- **Pruning** : arrête un *essai* sans avenir, par comparaison aux autres essais
- **Early stopping** : arrête l'entraînement d'un *modèle* quand sa validation ne progresse plus
^mm88xvtgw
