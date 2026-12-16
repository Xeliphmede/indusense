---
tags: [hyperparamètres, méthodes]
---
# Les méthodes

- **Grid search** ::: Teste toutes les combinaisons d'une grille de valeurs.
- **Random search** ::: Tire des combinaisons au hasard, avec un budget fixé à l'avance.
- **Optimisation bayésienne** ::: Modélise le score et son incertitude partout (processus gaussien) pour choisir le prochain essai.
- **TPE** ::: Propose des réglages qui ressemblent aux bons essais passés et pas aux autres.
- **Pruning** ::: Interrompt un essai dont le score intermédiaire est mauvais par rapport aux autres.
- **Successive halving** ::: Un tournoi : beaucoup de configurations à petit budget, on garde les meilleures et on augmente leur budget.
- **Hyperband** ::: Lance plusieurs successive halving en parallèle, du plus agressif au plus prudent.
- **Population Based Training** ::: Pendant l'entraînement, les moins bons modèles copient les meilleurs puis perturbent leurs réglages.
- **Algorithme évolutionnaire** ::: Garde les meilleures configurations, les croise et les fait muter à chaque génération.
- Quel est le défaut majeur de la **grid search** ? :: L'explosion combinatoire : 4 réglages × 5 valeurs = 625 essais, à multiplier par le nombre de plis.
- Pourquoi **60 essais** suffisent-ils souvent en random search ? :: Ils donnent environ 95 % de chances de tomber dans le top 5 % de l'espace.
- Quel est le risque du **pruning** ? :: Couper un « démarreur lent » qui aurait fini premier.

***

Pourquoi la **random search** bat-elle souvent la grille à budget égal ?
::
Seuls quelques réglages comptent vraiment, et chaque essai teste une **nouvelle valeur** de chacun.

16 essais : 16 valeurs différentes, contre 4 avec une grille 4 × 4.

***

Quelle différence entre **pruning** et **early stopping** ?
::
- **Pruning** : arrête un *essai* sans avenir, par comparaison aux autres essais
- **Early stopping** : arrête l'entraînement d'un *modèle* quand sa validation ne progresse plus
