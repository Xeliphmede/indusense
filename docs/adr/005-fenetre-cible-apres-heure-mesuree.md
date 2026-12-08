# ADR-005 — Fenêtre cible : après l'heure mesurée

- **Statut** : accepté
- **Date** : 2026-12-08

## Contexte

Une ligne de télémétrie `(machine, t)` résume une heure : `voltage_mean_v` et `rotation_mean_rpm` sont des
moyennes, `pieces_produced` un nombre de pièces par heure. La mesure couvre donc `[t, t + 1 h[` et n'est connue
qu'à `t + 1 h`. Le gold de référence publié sur Hugging Face (`dacodemaniak/indusense`) suit la même convention :
il nomme ces bornes `window_start` et `window_end`.

La cible gold valait 1 si un incident survenait dans `]t, t + h]`. Elle **chevauchait l'heure mesurée** :
un incident à `t + 30 min` comptait comme une panne « à prédire », alors que la mesure de cette heure en porte
déjà la trace. `docs/gold.md` signalait ce point comme « à confirmer ».

C'est une fuite : en production, la prédiction de la ligne t est faite à `t + 1 h`, quand la mesure est
disponible. Un incident pendant l'heure mesurée a déjà eu lieu : le repérer relève de la détection, pas de
l'anticipation. Deux constats le chiffrent :

| Constat | Valeur |
| --- | --- |
| Heures avec au moins une valeur aberrante (1 127) dont l'incident tombe dans l'heure mesurée | **17,0 %**, contre 0,6 % pour l'ensemble des heures |
| Heures aberrantes suivies d'un incident (cible à 6 h) | 68,4 % avec `]t, t + 6 h]`, 56,7 % avec `]t + 1 h, t + 7 h]` |
| Gold Hugging Face (`machine-learning.ipynb`) : ROC-AUC sur l'heure même de la panne | **1,0** : `incident_count_1h` contient déjà l'incident compté par le label |
| Gold Hugging Face : PR-AUC de validation, cible à 24 h | 0,586 → 0,553 (régression logistique), 0,608 → 0,582 (XGBoost) une fois la fuite retirée |

La valeur aberrante reste un signal réel (56,7 % contre 4,5 % en moyenne), mais une partie de son pouvoir venait
de pannes déjà en cours.

## Décision

1. **La fenêtre cible commence après l'heure mesurée** : `target_failure_<h>h` vaut 1 si un incident de la
   machine a lieu dans `]t + 1 h, t + 1 h + h]`, 0 sinon. La durée de l'heure mesurée est une constante,
   `MEASURE_SPAN = 1 h` (`src/indusense/gold/labels.py`).
2. **NULL** si `t + 1 h + h` dépasse la fin des données : la fenêtre n'est pas entièrement observée.
3. **La zone tampon passe à 25 h** : `GAP = MEASURE_SPAN + max(HORIZONS)` (`src/indusense/gold/split.py`).
   C'est la fin de la plus longue fenêtre cible.
4. **Les variables ne changent pas** : l'historique des incidents compte les incidents d'instant <= t. Un incident
   dans `]t, t + 1 h]` n'est donc ni une variable ni une cible de la ligne t ; il entre dans les variables de la
   ligne `t + 1 h`.
5. **Le gold Hugging Face ne peut pas être corrigé à la source** : `machine-learning.ipynb` reconstruit sa cible à
   partir de `incident_count_1h` (incident entre la fenêtre suivante et la 24e), dès la préparation des données.
6. **Tests** : `test_incident_during_the_measured_hour_is_not_a_target` (`tests/test_gold.py`) fige la règle ; le
   test anti-fuite attend NULL dès que `t + 1 h + h` dépasse la date de coupure. La migration `0012` met à jour
   les commentaires des colonnes.

## Conséquences

- Les volumes bougent à peine (à 6 h : 6 098 lignes à 1 au lieu de 6 099), mais ce ne sont plus les mêmes
  lignes : une heure dont le seul incident tombait dans l'heure mesurée passe à 0, une heure dont le prochain
  incident tombe entre `t + h` et `t + h + 1 h` passe à 1.
- Les scores des modèles baissent : ils ne voient plus la panne en cours. Ce sont les vrais niveaux de départ.
- L'horizon h se lit désormais « h heures après la mise à disposition de la mesure ».
- Les batches déjà construits gardent l'ancienne cible tant que leur gold n'est pas reconstruit :
  `uv run alembic upgrade head`, puis `uv run indusense gold build`.
- Si le métier indique au contraire que `timestamp` marque la fin de l'heure mesurée (`]t - 1 h, t]`), il suffit
  de passer `MEASURE_SPAN` à 0 : la cible et la zone tampon suivent.
