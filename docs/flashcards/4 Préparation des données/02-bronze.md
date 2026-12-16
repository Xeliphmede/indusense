---
tags: [données, bronze]
---
# Bronze

- Que fait-on d'une anomalie repérée en **Bronze** ? :: On la **signale**, on ne la corrige pas.
- Pourquoi stocker `"00120"` en **texte** ? :: C'est peut-être un code postal : converti en nombre, il perdrait ses zéros.
- À quoi sert l'empreinte **SHA-256** d'un fichier source ? :: À identifier son contenu exact : on détecte toute modification et on évite de le charger deux fois.
- Que faire si une **colonne attendue** manque dans le fichier ? :: Arrêter le chargement avec une erreur qui nomme la colonne et le fichier, jamais remplir de NULL en silence.

***

Comment rendre un chargement **rejouable sans doublon** ?
::
- Une **contrainte d'unicité** en base, par exemple sur (empreinte du fichier, numéro de ligne)
- Un chargement en **une seule transaction**, annulée en cas d'échec
