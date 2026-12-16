---
tags: [livraison, contrat, api]
---
# Le contrat d'entrée / sortie

- Qu'est-ce qu'un **contrat I/O** ? :: La description précise de ce que le modèle accepte (champs, types, bornes) et de ce qu'il renvoie.
- À quoi sert un **contrat I/O** ? :: À découpler le modèle de ceux qui l'appellent : on peut remplacer le modèle sans modifier les autres programmes.
- Pourquoi renvoyer la **version du modèle** dans chaque réponse ? :: Pour savoir, des mois plus tard, quel modèle a pris cette décision.
- Pourquoi renvoyer le **seuil** avec le score ? :: Un score de 0,40 peut être une alerte ou non : sans le seuil, la décision ne se comprend pas.
- Que faire si la **version demandée** du modèle n'est pas celle en service ? :: Refuser, en indiquant la version attendue, et ne jamais répondre avec un autre modèle sans le dire.

***

Que doit contenir la **réponse** d'un modèle de classification servi par une API ?
::
```json
{
  "score": 0.74,
  "threshold": 0.31,
  "decision": "a_contacter",
  "zone": "risque_eleve",
  "model_version": "resiliation@1.2"
}
```

***

Une **feature obligatoire manque** dans la requête. Que répondre, et que ne surtout pas faire ?
::
Une **erreur structurée**, par exemple en HTTP 422 :
```json
{"error": {"code": "MISSING_FEATURE", "field": "age"}}
```

Ne pas remplacer par 0 en silence : le modèle donnerait un score plausible mais **faux**.

***

Une valeur est **hors plage** (âge = 250). Quelles sont les deux options ?
::
- La **rejeter** avec une erreur claire : c'est sans doute une faute de saisie
- La **ramener à la borne** (*clipping*) : si le dépassement est faible et réaliste

Le choix est une **règle écrite** dans le contrat, pas une décision cachée dans le code.

***

Comment **Pydantic** fait-il respecter un contrat d'entrée ?
::
```python
class Features(BaseModel):
    model_config = ConfigDict(extra="forbid")
    anciennete_mois: int = Field(ge=0, le=600)
```
- Type et bornes vérifiés à la création de l'objet
- `forbid` refuse les champs inconnus
- Une entrée invalide lève une `ValidationError`, **avant** la prédiction
