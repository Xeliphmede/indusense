---
tags: [ia, llm]
---
# Les LLM

- Que veut dire **LLM** ? :: *Large Language Model*, ou grand modèle de langage. ^hmv5w6kgv
- Que prédit un **LLM** pour générer du texte ? :: Le prochain **token** : il calcule une probabilité pour chaque token de son vocabulaire, puis en choisit un. ^qzehh24p3
- **Token** ::: L'unité de texte que traite un LLM : un mot, un morceau de mot, un caractère ou un signe de ponctuation. ^f6cqhcs7g
- **Embedding** ::: Un vecteur de nombres qui représente un token ou un texte : des sens proches donnent des vecteurs proches. ^dggif3468
- À quoi sert le mécanisme d'**attention** ? :: À calculer la représentation de chaque token en pondérant les autres tokens du contexte selon leur pertinence. ^c3w2eiz3j

***

Quelles sont les grandes étapes du fonctionnement d'un **LLM** ?
::
1. **Tokenisation** : découper le texte en tokens
2. **Embeddings** : convertir chaque token en vecteur, avec sa position
3. **Couches Transformer** : relier les tokens par l'attention, puis transformer chaque vecteur
4. **Prédiction** : donner une probabilité à chaque token possible
^jhnfmvch9
