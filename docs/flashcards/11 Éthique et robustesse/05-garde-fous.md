---
tags: [ethique, garde-fous]
---
# Garde-fous

- Qu'est-ce qu'un **plan de repli** pour un modèle ? :: Ce que l'on fait s'il est indisponible ou peu sûr : règle simple, ancienne version ou traitement manuel.
- À quoi sert d'écrire les **limites d'usage** d'un système ? :: À dire dans quels cas il ne faut pas l'utiliser, avant que quelqu'un ne l'apprenne par une erreur.
- Qu'est-ce que le **biais d'automatisation** ? :: La tendance d'un humain à suivre la machine sans vérifier : un contrôle humain de pure forme n'est pas un garde-fou.
- Pourquoi **tracer** chaque alerte (entrée, score, seuil, version) ? :: Pour pouvoir expliquer la décision plus tard, la contester et repérer les erreurs qui se répètent.
- Quelle question de **responsabilité** trancher avant la mise en service ? :: Qui décide en dernier ressort, et qui répond du système quand il se trompe.

***

Comment organiser le **human in the loop** sans tout faire valider ?
::
Découper le score en trois zones :
- **Clairement normal** → automatique, contrôlé par sondage
- **Zone grise** → un humain tranche
- **Clairement anormal** → alerte, validée par un humain si l'enjeu est élevé

La largeur de la zone grise dépend du temps humain disponible.

***

Quels sont les **quatre garde-fous** à définir avant de déployer un modèle ?
::
1. Des **seuils** calibrés selon le coût des erreurs
2. Un **humain** pour les cas incertains ou critiques
3. Des **limites d'usage** écrites
4. Un **plan de repli**

***

Quelles exigences de l'**AI Act** pour un système à haut risque correspondent à ces garde-fous ?
::
- Gouvernance des **données** (art. 10)
- **Documentation** technique (art. 11) et journaux (art. 12)
- **Transparence** envers le déployeur (art. 13)
- **Contrôle humain** (art. 14)
- Exactitude, **robustesse** et cybersécurité (art. 15)
