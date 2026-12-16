---
tags: [algorithmes, supervisé, fonctionnement]
---
# À quoi ils servent, comment ils fonctionnent

- À quoi sert **k** dans k-NN, et que change sa valeur ? :: Il fixe le nombre de voisins consultés. Trop petit : sensible au bruit. Trop grand : les différences locales disparaissent.
- Que contrôle le paramètre **`C`** d'un SVM ? :: Le prix des erreurs : C grand → marge étroite, peu d'erreurs tolérées ; C petit → marge large, plus régularisé.
- À quoi sert l'erreur **out-of-bag** (OOB) d'une random forest ? :: À estimer la performance sans jeu de validation : chaque arbre est testé sur les lignes absentes de son tirage (environ 37 %).
- Comment lire un **coefficient** de régression linéaire ? :: C'est la variation de la prédiction quand la variable augmente de 1, les autres restant fixes.

***

À quoi sert la **régression linéaire**, et comment trouve-t-elle ses coefficients ?
::
Elle prédit une **valeur numérique** et montre l'effet de chaque variable.

Elle cherche les coefficients qui minimisent la somme des carrés des erreurs :

- par calcul direct (**moindres carrés**)
- ou par **descente de gradient** si les données sont très nombreuses

***

Comment la **régression logistique** passe-t-elle des variables à une classe ?
::
1. Somme pondérée : $z = w_0 + w_1x_1 + \dots$
2. Sigmoïde : $p = \dfrac{1}{1 + e^{-z}}$
3. Comparaison de $p$ au seuil

$z$ est le logarithme de la cote : $z = \ln\dfrac{p}{1 - p}$. Augmenter $x_1$ de 1 multiplie la cote par $e^{w_1}$.

***

Comment **k-NN** fait-il une prédiction ?
::
1. Calculer la distance entre le nouveau point et tous les exemples
2. Garder les **k** plus proches
3. Faire voter leurs classes, ou la moyenne de leurs valeurs

***

Comment **Naive Bayes** classe-t-il un e-mail en spam ou non-spam ?
::
1. Partir de la part de spams dans l'historique
2. Multiplier par la probabilité de chaque mot **dans les spams**
3. Faire de même pour les non-spams
4. Garder la classe au produit le plus élevé

Le **lissage de Laplace** évite qu'un mot jamais vu mette tout le produit à 0.

***

Comment un **SVM** trouve-t-il sa frontière ?
::
1. Il cherche l'hyperplan qui laisse la **marge** la plus large entre les classes
2. Il tolère quelques points du mauvais côté, avec une pénalité réglée par `C`
3. Si la frontière doit être courbe, un **noyau** (RBF, polynomial) remplace les produits scalaires

***

Comment un **arbre de décision** se construit-il ?
::
1. À chaque nœud, tester les variables et les seuils possibles
2. Garder la séparation qui réduit le plus l'impureté
3. Recommencer dans chacun des deux sous-ensembles
4. S'arrêter sur un critère (profondeur, taille de feuille…)

C'est un algorithme **glouton** : il choisit la meilleure coupe du moment, sans garantie que l'arbre final soit optimal.

***

Un nœud contient 8 exemples de A et 2 de B. Calculer son **impureté de Gini**.
::
$1 - (0{,}8^2 + 0{,}2^2) = 1 - 0{,}68 = \mathbf{0{,}32}$

Repères pour deux classes : 0 si le nœud est pur, 0,5 à parts égales.

***

Comment une **random forest** est-elle entraînée, puis utilisée ?
::
1. Tirer des lignes **avec remise** pour chaque arbre
2. Construire l'arbre, en limitant chaque nœud à quelques **variables tirées au hasard**
3. Répéter pour des centaines d'arbres
4. Prédire : vote ou moyenne de tous les arbres

***

Comment le **gradient boosting** fonctionne-t-il, étape par étape ?
::
1. Partir d'une prédiction constante (la moyenne, par exemple)
2. Calculer le gradient négatif du coût (les **résidus** en erreur quadratique)
3. Entraîner un petit arbre à les prédire
4. Ajouter sa sortie, multipliée par le `learning_rate`
5. Recommencer

$$F_m(x) = F_{m-1}(x) + \eta\, h_m(x)$$

***

Qu'est-ce qui distingue **XGBoost**, **LightGBM** et **CatBoost** ?
::
- **XGBoost** : coût régularisé et dérivée seconde, pour mieux choisir les coupes
- **LightGBM** : valeurs regroupées en histogrammes et croissance **feuille par feuille**, très rapide sur de gros volumes
- **CatBoost** : encodage intégré des **catégories**, calculé de façon à éviter la fuite de la cible
