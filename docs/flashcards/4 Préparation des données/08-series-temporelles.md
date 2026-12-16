---
tags: [sprint-1, séries-temporelles]
---
# Séries temporelles

- **Feature engineering** ::: Créer des variables utiles au modèle à partir des données brutes. ^b99p8i4zu
- **Lag** ::: La valeur d'une variable à un instant passé, par exemple les ventes de la veille. ^tceivmrfj
- **Rolling window** (fenêtre glissante) ::: Une fenêtre de taille fixe qui avance avec le temps, sur laquelle on calcule une statistique. ^myx3gx2fb
- Donner un exemple de **feature glissante**. :: La moyenne des ventes des 7 jours précédents. ^qxyx7wnq2
- Pourquoi éviter un **`train_test_split`** aléatoire sur une série temporelle ? :: Des instants futurs se retrouvent dans l'entraînement : le score est trop optimiste. ^t2nwaubxi
- Que fait **`TimeSeriesSplit`** ? :: Une validation croisée où l'on entraîne toujours sur le passé et valide sur le futur. ^nj9ghr63t
- **Horizon** de prédiction ::: La durée dans le futur sur laquelle porte la prédiction, par exemple les 7 prochains jours. ^rp9zt422x
- À quoi sert la **zone tampon** entre train et test ? :: À éviter que la fenêtre cible des dernières lignes du train déborde sur la période de test. ^r8p88uujv

***

Une mesure est agrégée sur l'intervalle `[t, t + 1 h[`. À partir de **quand** peut-elle servir à prédire ?
::
À partir de `t + 1 h`, quand l'intervalle est terminé.

La fenêtre de la **cible** doit donc commencer à `t + 1 h` ou après. Sinon, on « prédit » un événement déjà passé.
^x5t3f6zaj

***

Comment **tester** que des features ne contiennent pas de fuite temporelle ?
::
Les recalculer sur des données **coupées à une date** : les features des lignes antérieures ne doivent pas changer.
^cy5cps5r5
