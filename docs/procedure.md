# Procédure de traitement des données

La démarche suivie sur InduSense, généralisable à tout projet qui prépare des données pour un modèle. Chaque étape a
un but, une action et un **contrôle** : une étape n'est terminée que lorsque son contrôle passe.

```
cadrage -> profilage -> contrat -> bronze -> silver -> gold -> examen -> modèle
```

## 0. Cadrer avant de toucher aux données

- **Écrire l'objectif en une phrase mesurable.** Exemple : prédire une panne 6 à 24 h à l'avance, avec au plus une
  alerte par machine et par semaine.
- **Définir la cible et la faire valider par le métier.** C'est la décision la plus structurante : « incident
  déclaré » ou « maintenance corrective » ne donnent pas le même modèle.
- **Fixer l'unité de prédiction** : ici, une machine × une heure.
- **Consigner chaque décision dans un ADR** ([`adr/`](adr/)) : contexte, décision, conséquences.

**Contrôle** : la cible et l'unité de prédiction sont écrites et validées.

## 1. Profiler les sources

- Produire la **carte d'identité** de chaque fichier : taille, encodage, séparateurs, types inférés, NULL, minimum
  et maximum, valeurs distinctes (`uv run indusense <fichier>`).
- Repérer les pièges dès maintenant : fuseau horaire absent, date et heure séparées, données personnelles, doublons,
  valeurs sentinelles.

**Contrôle** : chaque colonne a un type, une signification et une unité connus.

## 2. Écrire le contrat

- **Un contrat déclaratif par table** (JSON validé par un JSON Schema) : source, encodage, colonnes, types visés,
  unités, `nullable`, clé naturelle, données personnelles ([`bronze.md`](bronze.md)).
- **Valider le contrat contre les fichiers réels** avant toute lecture : colonnes présentes, types compatibles, clés
  déclarées.

**Contrôle** : `uv run indusense bronze validate` ne signale aucun problème.

## 3. Bronze : stocker tel quel

- **Ne rien transformer** : la valeur d'origine, en texte ; un vide reste un vide.
- **Tracer chaque ligne** : batch, fichier, numéro de ligne, empreinte.
- **Protéger les données personnelles dès l'entrée** (pseudonymisation salée), jamais plus tard.
- **Tout ou rien** : une exécution est une transaction ; au moindre échec, rien n'est gardé.

**Contrôle** : lignes chargées = lignes du fichier, et le registre des batches est à jour.

## 4. Silver : rendre la donnée fiable

1. **Typer sans perte** : refuser toute conversion qui tronque ou arrondit. Un horodatage sans fuseau est étiqueté
   UTC, jamais converti.
2. **Dédoublonner selon une règle écrite** : par clé naturelle, puis par clé de doublon (un même fait déclaré deux
   fois). Garder la ligne la plus complète, ne jamais fusionner, consigner chaque ligne écartée.
3. **Prouver la fidélité** : relire ce qui a été stocké et le comparer à la source ; une seule différence annule
   l'écriture.
4. **Observer sans corriger** : distributions, valeurs aberrantes, valeurs collées aux bornes. On constate ici, on
   décide plus tard.

**Contrôle** : chaque ligne source est en silver ou dans le registre des doublons, et chaque valeur restitue la
source ([`silver.md`](silver.md)).

## 5. Gold : préparer l'apprentissage

Dans cet ordre ([`gold.md`](gold.md)) :

1. **Les cibles**, avec leur fenêtre explicite (`]t, t + h]`), NULL quand la fenêtre n'est pas observée.
2. **Le découpage chronologique**, avant tout ajustement : mêmes dates pour toutes les entités, une zone tampon de
   la taille de la plus longue fenêtre cible avant chaque coupure, jamais de tirage aléatoire.
3. **Les ajustements sur le train seul** (scaler, bornes des valeurs aberrantes), appliqués tels quels au reste et
   consignés en base.
4. **Les variables calculées sur le seul passé** (instant <= t), NULL quand l'historique ne couvre pas la fenêtre.
5. **Le signalement des valeurs aberrantes**, plutôt que leur correction.
6. **Le retrait des redondances** (corrélation > 0,9 sur le train).

**Contrôle** : le test anti-fuite passe. Le gold, recalculé sur des données coupées à une date, ne change pour
aucune ligne antérieure. Le test a lui-même été validé en y introduisant volontairement une fuite.

## 6. Examiner avant de modéliser

- **Regarder le gold** : distribution des classes par partie, valeurs NULL et leurs origines, corrélations, pouvoir
  séparateur de chaque variable (`gold.ipynb`).
- **Se méfier des variables trop belles** : annoncent-elles l'événement, ou le constatent-elles ?
- **Sélectionner les variables sur train et validation seulement**, avec `TimeSeriesSplit` et une métrique adaptée
  aux classes rares (PR-AUC) ([`feature_selection.md`](feature_selection.md)).
- **Ne regarder le test qu'une seule fois**, à la fin.

**Contrôle** : la liste des variables est justifiée par le score de validation, pas par une intuition.

## Principes transverses

| Principe | Concrètement |
| --- | --- |
| Traçabilité | Chaque ligne remonte à sa source : `_batch_id`, `_bronze_id`, `_silver_id` |
| Rien ne se perd en silence | Doublons consignés, erreurs loguées, exécution annulée au moindre écart |
| NULL plutôt que 0 | Une valeur inconnue n'est jamais inventée |
| Pas de fuite | Le futur n'entre ni dans les variables, ni dans les ajustements |
| Reproductible | Schéma géré par migrations, couches rejouables depuis le bronze, rapports datés |
| Vérifié | Tests à chaque couche, recalculs indépendants (SQL, pandas) |
| Documenté | Une doc concise par couche, un ADR par décision, notebooks versionnés avec leurs sorties |
| Versionné | Une branche par incrément, commits conventionnels, merge `--no-ff` |

## Liste de contrôle

1. La cible est-elle définie et validée par le métier ?
2. Chaque ligne remonte-t-elle à sa source ?
3. Le silver restitue-t-il exactement la source ?
4. Le découpage est-il temporel, avec une zone tampon ?
5. Tout ce qui est ajusté l'est-il sur le train seul ?
6. Le test anti-fuite passe-t-il ?
7. Chaque décision est-elle écrite (ADR, doc) ?

Sur InduSense, tous les points sont tenus sauf le premier : la définition de la cible (incidents déclarés) reste à
acter dans l'[ADR-001](adr/001-definition-arret-machine.md).
