---
tags: [hyperparamètres, fonctionnement]
---
# Comment fonctionnent les méthodes

- À quoi sert une **fonction d'acquisition** ? :: À choisir l'essai suivant en optimisation bayésienne : elle note chaque réglage selon le gain espéré et l'incertitude.
- Comment fonctionne le **`MedianPruner`** d'Optuna ? :: À une étape donnée, il arrête un essai dont le meilleur score est moins bon que la médiane des essais précédents à cette étape.
- Qu'est-ce que le **front de Pareto** ? :: L'ensemble des solutions qu'on ne peut pas améliorer sur un objectif sans en dégrader un autre.
- À quoi sert la **validation croisée imbriquée** ? :: À estimer sans biais la performance d'un modèle réglé : une boucle interne choisit les réglages, une boucle externe évalue.

***

Comment fonctionne l'**optimisation bayésienne** ?
::
1. Lancer quelques essais au hasard
2. Ajuster un **modèle du score** (prédiction + incertitude)
3. Choisir l'essai qui maximise la **fonction d'acquisition**
4. L'entraîner, ajouter son score, recommencer

Elle sert quand chaque essai coûte cher : elle en demande moins.

***

Comment **TPE** choisit-il l'essai suivant ?
::
1. Séparer les essais passés en **bons** et **mauvais**
2. Estimer la densité des réglages dans chaque groupe : $l(x)$ et $g(x)$
3. Proposer le réglage où $\dfrac{l(x)}{g(x)}$ est le plus grand

***

Dérouler un **successive halving** avec 27 configurations et un facteur 3.
::
| Tour | Configurations | Budget chacune |
|---|---|---|
| 1 | 27 | 1 |
| 2 | 9 | 3 |
| 3 | 3 | 9 |
| 4 | 1 | 27 |

À chaque tour, on garde le meilleur tiers et on triple le budget.

***

Comment **NSGA-II** fait-il évoluer ses solutions ?
::
1. Classer les solutions par **fronts** : d'abord celles qu'aucune autre ne domine
2. À égalité, préférer les plus **isolées**, pour garder de la diversité
3. Croiser et muter les meilleures
4. Recommencer à la génération suivante
