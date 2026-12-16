---
tags: [glossaire, sprint-4, llm]
---
# IA générative et LLM

- **Prompt** ::: La consigne donnée à un LLM.
- **Ingénierie de prompt** ::: Rédiger et améliorer les consignes pour obtenir des réponses fiables d'un LLM.
- **Zero-shot** ::: Demander une tâche à un LLM sans lui donner d'exemple.
- **Few-shot** ::: Donner quelques exemples dans la consigne pour montrer la réponse attendue.
- **Chain-of-thought** ::: Demander au LLM de raisonner étape par étape.
- **RAG** ::: Fournir au LLM des extraits de documents retrouvés par recherche, pour qu'il réponde à partir de sources.
- **Hallucination** ::: Une réponse fausse ou inventée d'un LLM, formulée avec assurance.
- **Fenêtre de contexte** ::: La quantité maximale de tokens qu'un LLM peut prendre en compte à la fois.
- **Affinage** (*fine-tuning*) ::: Réentraîner légèrement un modèle pré-entraîné pour l'adapter à une tâche ou à un domaine.
- **Transformer** ::: L'architecture de réseau fondée sur l'attention, à la base des LLM.
- **Agent IA** ::: Un système où un LLM enchaîne des actions et utilise des outils pour atteindre un objectif.

***

Quelle différence entre **BERT** et **GPT** ?
::
- **BERT** (encodeur) : *comprendre* un texte, par exemple le classer
- **GPT** (décodeur) : *générer* du texte, token après token

***

**RAG** ou **fine-tuning** pour répondre à partir de documents internes qui changent souvent ?
::
**RAG** : il suffit de mettre à jour les documents, sans réentraîner le modèle.
