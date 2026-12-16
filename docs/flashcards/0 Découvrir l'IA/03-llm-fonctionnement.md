---
tags: [ia, llm, fonctionnement]
---
# Comment fonctionne un LLM

- À quoi sert la **température** d'un LLM ? :: À régler le hasard du choix des tokens : basse, les plus probables dominent ; haute, les réponses sont plus variées.
- Comment un **LLM** est-il pré-entraîné ? :: Sur d'énormes volumes de texte, il apprend à prédire le token suivant : le texte fournit lui-même la réponse.
- À quoi sert l'**attention multi-têtes** ? :: À calculer plusieurs attentions en parallèle, chacune pouvant capter un type de relation différent entre les tokens.

***

Comment le mécanisme d'**attention** calcule-t-il son résultat ?
::
Chaque token produit trois vecteurs : **requête** (Q, ce qu'il cherche), **clé** (K, ce qu'il offre) et **valeur** (V, son contenu).

1. Comparer Q à toutes les clés K (produit scalaire)
2. Convertir ces scores en poids par softmax
3. Faire la moyenne pondérée des valeurs V

$$\text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

***

Comment un système **RAG** répond-il à une question ?
::
1. **Avant** : découper les documents et stocker l'embedding de chaque extrait
2. Convertir la question en embedding
3. **Retrouver** les extraits les plus proches
4. Les ajouter au prompt
5. Le LLM **répond** à partir de ces extraits
