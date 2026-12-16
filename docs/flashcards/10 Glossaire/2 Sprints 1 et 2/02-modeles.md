---
tags: [glossaire, modèles]
---
# Modèles et évaluation

- **Modèle de référence** (*baseline*) ::: Un modèle simple qui fixe le score à battre.
- **Généralisation** ::: La capacité d'un modèle à rester bon sur des données jamais vues.
- **Régularisation** ::: Contraindre un modèle (pénalité, dropout…) pour limiter le surapprentissage.
- **Erreur de biais** (modèle) ::: L'erreur systématique d'un modèle dont les hypothèses sont trop simples pour suivre la tendance.
- **Erreur de variance** (modèle) ::: L'erreur due à un modèle trop sensible à l'échantillon d'entraînement : avec d'autres données, il prédirait autre chose.
- **Validation croisée** ::: Évaluer un modèle sur plusieurs découpages des données, puis faire la moyenne des scores.
- **Matrice de confusion** ::: Le tableau qui croise les classes réelles et les classes prédites.
- **Courbe ROC** ::: La courbe du taux de vrais positifs en fonction du taux de faux positifs, pour tous les seuils.
- **Seuil de décision** ::: Le score à partir duquel une prédiction est classée positive.
- **Prévalence** ::: La part de positifs dans les données.
- **Calibration** ::: L'accord entre la probabilité annoncée et la fréquence réelle de l'événement.
- **Explicabilité** ::: La capacité à dire pourquoi un modèle produit une prédiction.
- **Détection d'anomalies** ::: Repérer les observations qui s'écartent du comportement normal.
- **MLOps** ::: Appliquer les pratiques DevOps au machine learning : versionner, automatiser, déployer, surveiller.
- **Registre de modèles** ::: Le catalogue des versions d'un modèle, avec leur origine et leur usage (en service, candidate…).
- **Empreinte carbone** (IA) ::: Les émissions de gaz à effet de serre liées à l'entraînement et à l'usage d'un modèle.
- **Graine aléatoire** (*seed*) ::: Le nombre qui fixe le hasard, pour obtenir le même résultat à chaque exécution.
