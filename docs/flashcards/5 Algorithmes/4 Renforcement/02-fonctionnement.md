---
tags: [algorithmes, renforcement, fonctionnement]
---
# Fonctionnement du Q-learning

- À quoi sert le **Q-learning** ? :: À apprendre une suite de décisions quand on ne connaît que les récompenses obtenues, comme dans un jeu ou en robotique.
- Comment fonctionne la stratégie **ε-greedy** ? :: Avec une probabilité ε, l'agent tente une action au hasard ; sinon, il choisit la meilleure connue. On réduit souvent ε avec le temps.

***

Comment le **Q-learning** met-il à jour une valeur Q ?
::
$$Q(s,a) \leftarrow Q(s,a) + \alpha\,\left[r + \gamma \max_{a'} Q(s',a') - Q(s,a)\right]$$

- $r$ : récompense reçue
- $\gamma \max Q(s',a')$ : meilleure valeur attendue ensuite
- $\alpha$ : taux d'apprentissage

Le crochet est l'**erreur** entre ce qu'on vient d'observer et ce qu'on croyait.
