---
tags: [glossaire, sprint-4, llm]
---
# IA générative et LLM

- **Prompt** ::: Le texte donné en entrée à un LLM : consigne, contexte, exemples. ^g6gk4ixed
- **Ingénierie de prompt** ::: Rédiger et améliorer les consignes pour obtenir des réponses fiables d'un LLM. ^cm9pjaq5h
- **Zero-shot** ::: Demander une tâche à un LLM sans lui donner d'exemple. ^ypkyamufr
- **Few-shot** ::: Donner quelques exemples dans la consigne pour montrer la réponse attendue. ^dbwwvjhta
- **Chain-of-thought** ::: Demander au LLM de raisonner étape par étape. ^ex4m2jyvb
- **RAG** ::: Fournir au LLM des extraits de documents retrouvés par recherche, pour qu'il réponde à partir de sources. ^v5p33mdtu
- **Hallucination** ::: Une réponse fausse ou inventée d'un LLM, formulée avec assurance. ^y9up9kjjd
- **Fenêtre de contexte** ::: Le nombre maximal de tokens qu'un LLM peut traiter à la fois, entrée et réponse comprises. ^pg6new952
- **Affinage** (*fine-tuning*) ::: Poursuivre l'entraînement d'un modèle pré-entraîné sur des données ciblées, pour l'adapter à une tâche ou à un domaine. ^k8n4n7yqd
- **Transformer** ::: L'architecture de réseau fondée sur l'attention, à la base des LLM. ^sstys673k
- **Agent IA** ::: Un système où un LLM enchaîne des actions et utilise des outils pour atteindre un objectif. ^q6hvrib55

***

Quelle différence entre **BERT** et **GPT** ?
::
- **BERT** (encodeur) : lit le texte dans les deux sens, pour le *comprendre* (classification, recherche)
- **GPT** (décodeur) : lit de gauche à droite, pour *générer* du texte token après token
^drarcykiz

***

**RAG** ou **fine-tuning** pour répondre à partir de documents internes qui changent souvent ?
::
**RAG** : il suffit de mettre à jour les documents, sans réentraîner le modèle.
^vvmhmwjwx
