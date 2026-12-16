---
tags: [sprint-1, séries-temporelles]
---
# Séries temporelles

- **Feature engineering** ::: Créer des variables utiles au modèle à partir des données brutes.
- **Lag** ::: La valeur d'une variable à un instant passé, par exemple la température d'il y a 1 h.
- **Rolling window** (fenêtre glissante) ::: Une statistique calculée sur une période passée qui avance avec le temps.
- Donner un exemple de **feature glissante** pour une machine. :: La moyenne de température des 6 dernières heures.
- Pourquoi un **`train_test_split`** aléatoire échoue-t-il sur une série temporelle ? :: Des instants futurs se retrouvent dans l'entraînement : le score est trop beau.
- Que fait **`TimeSeriesSplit`** ? :: Une validation croisée où l'on entraîne toujours sur le passé et valide sur le futur.
- **Horizon** de prédiction ::: La durée dans le futur sur laquelle porte la prédiction, par exemple les 24 prochaines heures.
- À quoi sert la **zone tampon** entre train et test ? :: À éviter que la fenêtre cible des dernières lignes du train déborde sur la période de test.

***

Une mesure horaire couvre `[t, t + 1 h[`. Pourquoi la **cible** InduSense commence-t-elle après `t + 1 h` ?
::
La mesure n'est connue qu'à `t + 1 h`. Un incident pendant cette heure a **déjà eu lieu** : le prédire serait une fuite.

***

Comment **tester** qu'un Gold ne contient pas de fuite temporelle ?
::
Recalculer le Gold sur des données **coupées à une date** : aucune ligne antérieure ne doit changer.
