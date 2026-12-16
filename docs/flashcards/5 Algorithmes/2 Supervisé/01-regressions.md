---
tags: [algorithmes, régression]
---
# Régressions linéaire et logistique

- Comment la **régression linéaire** calcule-t-elle une prédiction ? :: Par une somme pondérée des variables, plus une constante : $\hat{y} = w_0 + w_1x_1 + w_2x_2 + \dots$
- Que minimise la **régression linéaire** ? :: L'erreur quadratique moyenne (MSE) : la moyenne des carrés des écarts entre prédiction et réalité.
- La **régression logistique** sert-elle à la régression ? :: Non, à la **classification** : elle estime la probabilité d'une classe, que l'on compare à un seuil.
- À quoi sert la **sigmoïde** dans la régression logistique ? :: À transformer la somme pondérée en une probabilité entre 0 et 1.
- Quelle est la principale limite des régressions **linéaire et logistique** ? :: Relation (ou frontière) **linéaire** par rapport aux variables fournies : il faut créer soi-même les termes non linéaires.
- Que contrôle le paramètre **`C`** de la régression logistique ? :: L'**inverse** de la régularisation : plus C est petit, plus on régularise.
- Que fait la **descente de gradient** ? :: Elle ajuste les paramètres pas à pas, dans le sens **opposé au gradient** de la fonction de coût, pour la faire baisser.
- À quoi sert une régression **polynomiale** ? :: À modéliser des courbes, en ajoutant des termes comme $x^2$ ou $x_1x_2$.
- Formule de la **standardisation** ? :: $x' = \dfrac{x - \mu}{\sigma}$, pour une moyenne de 0 et un écart-type de 1.
- Pourquoi **standardiser** avant une descente de gradient ? :: Avec des échelles très différentes, un même pas est trop grand pour un paramètre et trop petit pour un autre : la convergence est lente.
- Formule de la **sigmoïde** ? :: $\sigma(z) = \dfrac{1}{1 + e^{-z}}$
- Quelle fonction de coût pour la **régression logistique** ? :: La **log loss** (entropie croisée binaire), qui punit fortement les erreurs faites avec une forte confiance.
- Comment une régression logistique gère-t-elle **plusieurs classes** ? :: Par **softmax** (un seul modèle, probabilités de somme 1) ou *one-vs-rest* (un modèle binaire par classe, on garde le score le plus haut).

***

Quelle différence entre **Ridge** (L2) et **Lasso** (L1) ?
::
Les deux ajoutent au coût une pénalité sur la taille des coefficients, pour limiter le surapprentissage.

- **Ridge** pénalise leurs **carrés** : il les réduit tous, sans les annuler
- **Lasso** pénalise leurs **valeurs absolues** : il en met certains à **0**, donc il sélectionne les variables

*Elastic Net* combine les deux.
