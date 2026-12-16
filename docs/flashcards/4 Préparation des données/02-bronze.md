---
tags: [données, bronze]
---
# Bronze

- Que fait-on d'une anomalie repérée en **Bronze** ? :: On la **signale**, on ne la corrige pas.
- Pourquoi stocker `"00120"` en **texte** ? :: C'est peut-être un code postal : converti en nombre, il perdrait ses zéros.
- À quoi sert l'empreinte **SHA-256** d'un fichier source ? :: À identifier exactement le fichier reçu et à éviter de le charger deux fois.
- Que faire si une **colonne attendue** manque dans le fichier ? :: Lever une erreur bloquante qui nomme la colonne et le fichier, jamais un NULL silencieux.

***

Comment rendre un chargement **rejouable sans doublon** ?
::
- Une clé unique `(_source_hash, _row_number)` imposée par la base
- Un chargement en **une seule transaction**, annulée en cas d'échec
