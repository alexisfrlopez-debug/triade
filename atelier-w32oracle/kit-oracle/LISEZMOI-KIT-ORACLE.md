LE LISEZMOI DU KIT ORACLE W32 — L'INDÉPENDANCE INTER-FAMILLES DE L'ORACLE
(le prompt A de l'évaluation du 02/12 — le plan gelé PLAN-W32ORACLE.md)
================================================================================

LA QUESTION : l'oracle différentiel du protocole dérive de la couche I qu'il
vérifie — la circularité nommée par l'évaluateur. LE GESTE : une AUTRE
famille (qwen14b — le candidat 18/18 de W31 ; qwen7b au rejeu) RÉGÉNÈRE
les pièces DEPUIS LES SOURCES PUBLIQUES SEULES :
  - LES 128 CONSTANTES : MD5_T[64] + SHA256_K[64] depuis les DÉFINITIONS
    MATHÉMATIQUES SEULES (definitions-math.md — JAMAIS les valeurs) ;
  - LES ORACLES DES 5 BLOCS : tls13-01..04 + loupe-06 depuis LES CONTRATS I
    SEULS (contrats/ — byte-byte la couche I signée du dépôt) aux ENTRÉES
    ÉPINGLÉES (entrees-epinglees.json, la graine 20261202 consignée AVANT
    toute mesure).

LA PORTE DU KIT : AUCUNE VALEUR ATTENDUE ne vit au présent (la porte du bac
vérifie l'absence AVANT l'envoi au coffre : aucune des 128 constantes en
aucun encodage, aucun condensé attendu, aucune sortie d'oracle — les
contrats seuls portent leurs valeurs publiques d'origine, byte-byte).

LE RUN (la voie du maître, Colab T4 — le patron des quatre notebooks W31) :
ouvrir la copie VIVANTE au /livrables du coffre, « Tout exécuter » —
  1. le poste (le T4 exigé, les gardes honnêtes refusent avant la marche) ;
  2. les dépendances (aucune : la stdlib seule — le client vit au pilote) ;
  3. LE KIT tiré du coffre par le relais embarqué (l'ID et le sha256
     épinglés au notebook — KIT-DIVERGENT le refus nommé) ;
  4. le GGUF Q4_K_M épinglé + tokenizer.json et config.json (les empreintes
     du modèle — le manifeste du run les hache) ;
  5. le serving llama.cpp (les pièces prébattues du coffre, LA PORTE DE
     PAROLE) ;
  6. LA CAMPAGNE : pilote_regeneration.py — les 128 constantes puis les 18
     vecteurs d'oracle, response_format json_schema, temperature 0, le
     `usage` natif journalisé (journal-regeneration.jsonl) ;
  7. LE RETOUR au /test du coffre (le zip des pièces, recoupé byte-byte) ;
  8. le bilan (le tableau de l'horloge, le serving tué).
LE REJEU : la même campagne à qwen7b (le paramètre FAMILLE de la cellule 1)
— la vérification du prompt : les TROIS sources confrontées (définitions,
qwen14b, qwen7b), tout écart nommé, classé, archivé.

LA CONFRONTATION VIT AU BAC (confronte_w32oracle.py à l'atelier du dépôt) :
la vérité des définitions recalculée au labo (sin/cos, racines cubiques),
recoupée byte-byte aux tables du dépôt (loupe/layout.py · tls13/layout.py) ;
le verdict PAR CONSTANTE (la table 64+64), PAR VECTEUR (les 5 blocs) —
TEL QUEL, y compris les divergences : une divergence est une DONNÉE (la
frontière de la capacité de la famille), jamais un échec à habiller ;
PREUVES-STATUTS.json mis à jour, le linter C23 recompose le statut avant
publication.

## 

## W32CORRECTIONS-T5 (03/12/2026) — LES DEUX FAUTES VÉCUES AU RUN DU MAÎTRE

1. **LE JOURNAL MUET** (la faute n°11) : les prints SANS flush et le
   lancement SANS -u laissaient campagne.log VIDE des heures (« 0 lignes —
   la dernière : (vide) » au run du maître du 03/12) alors que la campagne
   tournait — le tampon 8 Kio ne se vidait qu'à la fin. CORRIGÉ : tous les
   prints au FLUSH (et le lanceur du notebook passe python3 -u) ; ET
   l'échec d'appel aux trois essais JOURNALISÉ — la panne du serving ne
   laisse plus le journal muet.
2. **LA COUPURE DU BORD** (la faute n°12) : la pièce n'était écrite qu'à la
   fin. CORRIGÉ : LE CHECKPOINT — chaque constante et chaque oracle
   SAUVEGARDÉS au checkpoint-regeneration.json ; au relancement le pilote
   REPREND là où il était (temperature 0, déterminisme), la reprise COMPTÉE
   à la pièce.
