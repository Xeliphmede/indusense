---
tags: [glossaire, sprint-4, llm]
---
# IA générative et LLM

- **Prompt** ::: Le texte donné en entrée à un LLM : consigne, contexte, exemples.
- **Ingénierie de prompt** ::: Rédiger et améliorer les consignes pour obtenir des réponses fiables d'un LLM.
- **Zero-shot** ::: Demander une tâche à un LLM sans lui donner d'exemple.
- **Few-shot** ::: Donner quelques exemples dans la consigne pour montrer la réponse attendue.
- **Chain-of-thought** ::: Demander au LLM de raisonner étape par étape.
- **RAG** ::: Fournir au LLM des extraits de documents retrouvés par recherche, pour qu'il réponde à partir de sources.
- **Hallucination** ::: Une réponse fausse ou inventée d'un LLM, formulée avec assurance.
- **Fenêtre de contexte** ::: Le nombre maximal de tokens qu'un LLM peut traiter à la fois, entrée et réponse comprises.
- **Affinage** (*fine-tuning*) ::: Poursuivre l'entraînement d'un modèle pré-entraîné sur des données ciblées, pour l'adapter à une tâche ou à un domaine.
- **Transformer** ::: L'architecture de réseau fondée sur l'attention, à la base des LLM.
- **Agent IA** ::: Un système où un LLM enchaîne des actions et utilise des outils pour atteindre un objectif.

***

Quelle différence entre **BERT** et **GPT** ?
::
- **BERT** (encodeur) : lit le texte dans les deux sens, pour le *comprendre* (classification, recherche)
- **GPT** (décodeur) : lit de gauche à droite, pour *générer* du texte token après token

***

**RAG** ou **fine-tuning** pour répondre à partir de documents internes qui changent souvent ?
::
**RAG** : il suffit de mettre à jour les documents, sans réentraîner le modèle.
