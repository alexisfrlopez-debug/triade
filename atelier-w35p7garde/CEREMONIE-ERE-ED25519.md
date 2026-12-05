LA CÉRÉMONIE D'ÈRE ED25519 — LE KIT DU MAÎTRE (le prompt 7, tâche 2)
====================================================================
LA DETTE NOMMÉE (elle vit, jamais habillée) : la liste blanche prescriptive
SOURCES-PRESCRIPTIVES.txt est aujourd'hui tenue par le MODE NON-RÉGRESSION
(l'empreinte consignée à SOURCES-PRESCRIPTIVES.etat.json — toute modification
refuse, LISTE-NON-SIGNEE). La cérémonie d'ère la remplace par une propriété
CRYPTOGRAPHIQUE : la signature Ed25519 d'une clé TENUE HORS LIGNE par le
maître. Le geste est AU MAÎTRE — ce document est le kit exact pour la vivre.

POURQUOI : la modification de la liste est aujourd'hui « un geste de commit
visible, non une propriété cryptographique » (l'évaluation vague 34). Signée,
toute liste modifiée sans la clé est refusée nommément par la garde
(scripts/vague35/garde_release.py, la classe LISTE-NON-SIGNEE).

LA CLÉ D'ÈRE — LES RÈGLES (GRAVÉES)
  1. La clé privée NAÎT et VIT sur la machine du maître, HORS LIGNE. Elle ne
     transite JAMAIS par le bac, le dépôt Git, le coffre Drive ni Zenodo.
  2. Seuls DEUX fichiers quittent la machine du maître :
       SOURCES-PRESCRIPTIVES.sig      (la signature de la liste courante)
       SOURCES-PRESCRIPTIVES.pub.pem  (la clé publique d'ère)
  3. La cérémonie se vit en un geste daté, consigné au journal append-only
     (une entrée D2xx au registre des décisions — la date, l'empreinte de la
     clé publique, l'empreinte de la liste signée).
  4. Toute mise à jour future de la liste exige la clé : le maître signe la
     nouvelle liste HORS LIGNE, le commit porte liste + signature ensemble.

LE GESTE EXACT (sur la machine du maître, openssl 3.x) —
  # 1. la clé d'ère (UNE FOIS — la garder hors ligne, sauvegarde papier autorisée)
  openssl genpkey -algorithm ed25519 -out triade-cle-ere-ed25519.pem
  openssl pkey -in triade-cle-ere-ed25519.pem -pubout -out SOURCES-PRESCRIPTIVES.pub.pem

  # 2. la signature de la liste courante (AU geste, puis à chaque mise à jour)
  openssl pkeyutl -sign -in SOURCES-PRESCRIPTIVES.txt \
      -inkey triade-cle-ere-ed25519.pem -rawin -out SOURCES-PRESCRIPTIVES.sig

  # 3. la vérification (CE QUE LA GARDE EXÉCUTERA au dépôt — l'épreuve avant le don)
  openssl pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt \
      -sigfile SOURCES-PRESCRIPTIVES.sig -pubin \
      -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin
      # attendu : « Signature Verified Successfully »

  # 4. le dépôt : committer ENSEMBLE la liste, la signature et la clé publique
  #    (jamais la clé privée) — puis la garde bascule du mode non-régression à
  #    la signature vivante (SOURCES-PRESCRIPTIVES.etat.json devient inutile,
  #    il peut être retiré au même commit).

LA PREUVE QUE LA VOIE EST MÉCANISÉE (vécue au labo par la présente session,
clé de LABORATOIRE jetable, jamais la clé d'ère — l'épreuve ad hoc) :
  voir epreuve-adhoc-ed25519.txt — la signature vérifiée VERT à la commande
  exacte de la garde, la liste mutée REFUSÉE, la signature mutée REFUSÉE.
  Le jour de la cérémonie, seul le changement de clé reste : le mécanisme est
  déjà vert.

APRÈS LA CÉRÉMONIE : la garde (garde_release.py) détecte SOURCES-PRESCRIPTIVES.sig
au dépôt et passe AUTOMATIQUEMENT en mode signature : toute liste modifiée sans
signature valide refuse la release (LISTE-NON-SIGNEE), en plus de
SOURCE-NON-PRESCRIPTIVE. Le mode non-régression et sa dette disparaissent.
