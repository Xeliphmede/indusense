---
tags: [sprint-1, séries-temporelles]
---
# Séries temporelles

- **Feature engineering** ::: Créer des variables utiles au modèle à partir des données brutes.
- **Lag** ::: La valeur d'une variable à un instant passé, par exemple les ventes de la veille.
- **Rolling window** (fenêtre glissante) ::: Une fenêtre de taille fixe qui avance avec le temps, sur laquelle on calcule une statistique.
- Donner un exemple de **feature glissante**. :: La moyenne des ventes des 7 jours précédents.
- Pourquoi éviter un **`train_test_split`** aléatoire sur une série temporelle ? :: Des instants futurs se retrouvent dans l'entraînement : le score est trop optimiste.
- Que fait **`TimeSeriesSplit`** ? :: Une validation croisée où l'on entraîne toujours sur le passé et valide sur le futur.
- **Horizon** de prédiction ::: La durée dans le futur sur laquelle porte la prédiction, par exemple les 7 prochains jours.
- À quoi sert la **zone tampon** entre train et test ? :: À éviter que la fenêtre cible des dernières lignes du train déborde sur la période de test.

***

Une mesure est agrégée sur l'intervalle `[t, t + 1 h[`. À partir de **quand** peut-elle servir à prédire ?
::
À partir de `t + 1 h`, quand l'intervalle est terminé.

La fenêtre de la **cible** doit donc commencer à `t + 1 h` ou après. Sinon, on « prédit » un événement déjà passé.

***

Comment **tester** que des features ne contiennent pas de fuite temporelle ?
::
Les recalculer sur des données **coupées à une date** : les features des lignes antérieures ne doivent pas changer.
