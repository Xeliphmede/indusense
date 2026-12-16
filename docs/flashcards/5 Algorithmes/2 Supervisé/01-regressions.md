---
tags: [algorithmes, régression]
---
# Régressions linéaire et logistique

- Comment la **régression linéaire** calcule-t-elle une prédiction ? :: Par une somme pondérée des variables : $y = w_0 + w_1x_1 + w_2x_2 + \dots$
- Que minimise la **régression linéaire** ? :: L'erreur quadratique : la moyenne des écarts au carré.
- La **régression logistique** fait-elle de la régression ? :: Non, de la **classification**, malgré son nom.
- À quoi sert la **sigmoïde** dans la régression logistique ? :: À transformer la somme pondérée en une probabilité entre 0 et 1.
- Quelle est la principale limite des régressions **linéaire et logistique** ? :: Elles ne captent que des relations ou des frontières **linéaires**.
- Que contrôle le paramètre **`C`** de la régression logistique ? :: L'**inverse** de la régularisation : plus C est petit, plus on régularise.
- Que fait la **descente de gradient** ? :: Elle ajuste les paramètres pas à pas, dans le sens qui fait baisser le coût.
- À quoi sert une régression **polynomiale** ? :: À modéliser des courbes, en ajoutant des termes comme $x^2$ ou $x_1x_2$.
- Formule de la **standardisation** ? :: $x' = \dfrac{x - \mu}{\sigma}$, pour une moyenne de 0 et un écart-type de 1.
- Pourquoi **standardiser** avant une descente de gradient ? :: Avec des échelles différentes, la convergence est très lente.
- Formule de la **sigmoïde** ? :: $\sigma(z) = \dfrac{1}{1 + e^{-z}}$
- Quelle fonction de coût pour la **régression logistique** ? :: La **log loss**, qui punit fortement les erreurs sûres d'elles.
- Comment une régression logistique gère-t-elle **plusieurs classes** ? :: *One-versus-all* : une probabilité par classe, on garde la plus haute.

***

Quelle différence entre **Ridge** (L2) et **Lasso** (L1) ?
::
Les deux pénalisent les grands coefficients pour éviter le surapprentissage.

- **Ridge** les réduit tous
- **Lasso** en met certains à **0** : il sélectionne les variables

*Elastic Net* combine les deux.
