---
tags: [algorithmes, renforcement]
---
# Q-learning

- **Q-learning** ::: Un agent apprend la valeur Q de chaque couple (état, action), c'est-à-dire la récompense cumulée attendue, et choisit l'action de plus forte valeur. ^ghkq5x2zs
- Quelle différence entre **exploration** et **exploitation** ? :: Explorer : essayer une action au hasard. Exploiter : choisir la meilleure action connue. ^zidxyadri
- Que règle **γ** (gamma) dans le Q-learning ? :: Le poids des récompenses futures, entre 0 et 1 : proche de 0, l'agent vise le court terme ; proche de 1, le long terme. ^ixp8n3gdi
- Par quoi remplacer la table Q quand il y a **trop d'états** ? :: Par un réseau de neurones qui estime les valeurs Q : c'est le *Deep Q-Network* (DQN). ^nyy27unew
