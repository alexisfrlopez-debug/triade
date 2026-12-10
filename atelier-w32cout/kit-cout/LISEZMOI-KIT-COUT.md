LE LISEZMOI DU KIT COUT W32 — LA JAMBE e DU COÛT NOMINAL (le prompt D de
l'évaluation du 02/12 — le plan gelé PLAN-W32COUT.md)
================================================================================

LA CIBLE PRÉ-ENREGISTRÉE : l'amorti NOMINAL ≤ 150 tokens par changement
validé ET la faisabilité ≥ 15/18 — la convention cached_tokens PUBLIÉE
(nominal et effectif côte à côte). CIB-EDIT-AMORTI n'est PAS re-tirée (tenue
à l'effectif ≤ 79,4 · manquée au nominal ≥ 452 — les deux lignes demeurent) ;
la présente est la campagne du NOMINAL aux LEVIERS COMBINÉS :

  (1) LE PRÉFIXE PERSISTANT — le message SYSTÈME STABLE aux 18 tâches (le
      cache vit À TRAVERS les tâches, pas seulement aux tours — la
      différence nommée de la jambe c d'antan) ;
  (2) LE MASQUE CLIENT — llguidance 1.9.1 (la voie W29DECCO/W31OPT21
      reconduite) : le matcher compilé valide chaque complétion, la
      réparation LOCALE (HORS-FORMAT) jamais un tour du bord ;
  (3) JSON_SCHEMA AU BORD — response_format à chaque appel, le gate
      schema_ok lu SUR PIÈCE (fail-closed).

LES PIÈCES DU KIT :
  - jambe_e.py — le harnais de la jambe e (la grille OPT-16 étendue importée
    de grille_crossfamille, le juge C16 importé d'antan, le gate aux deux
    sondes, l'IC bootstrap graine 20261201, l'agrégat nominal/effectif, le
    verdict de la cible TEL QUEL — MANQUÉE publiée si non tenue, jamais
    re-tirée) ;
  - grammaire_client.py — la copie kit de la pièce W31OPT21 (LA DIVERGENCE
    NOMMÉE : le tokenizer au chemin du bord via GRAMMAIRE_TOK — le reste
    byte-byte la pièce du dépôt).

LA DÉPENDANCE AU KIT W31 v2 : le présent vit AU-DESSUS du kit
TRIADE_kit_openweights_colab_w31_v2.zip (le notebook le tire D'ABORD — il
porte grille_crossfamille.py, campagne_opt16.py, taches-edition.json et les
18 notations loupe/) ; le tokenizer.json au GRAMMAIRE_TOK (l'empreinte
recoupée au manifeste du run — Qwen2.5-Coder-7B-Instruct, le même vocabulaire
aux familles Qwen).

LE RUN (la voie du maître, Colab T4 — le notebook du /livrables, « Tout
exécuter », UNE FAMILLE PAR RUN : qwen14b · qwen7b · sftdpo) : le gate
d'abord (schema_ok + cache_persistant — la sonde aux deux témoins), la
campagne ~20 minutes par famille, LA PIÈCE au /test (resultats-jambe-e-*
+ journal + gate). L'ÉTAPE DE VÉRIFICATION : le rejeu à graine identique au
second serving (la stabilité des verdicts à ± 1 tâche), l'amorti RECALCULÉ
depuis les journaux bruts PAR SCRIPT au bac (zéro valeur tapée) ; le linter
C30/C32/C33 (n=, ratios, gains) avant publication.

LA FAMILLE sftdpo : la pièce LORA (adapter-rlvr-v2-lora.gguf du repo
HuggingFace PUBLIC aleksickx — l'empreinte ÉPINGLÉE au paramètre du
notebook, le --lora seul, JAMAIS --lora-scaled — la leçon W31).

## 

## W32CORRECTIONS-T5 (03/12/2026) — LES DEUX FAUTES VÉCUES AU RUN DU MAÎTRE

1. **LA GRAMMAIRE INTOLÉRANTE AUX BLANCS** (la faute n°9) : le compilateur
   llguidance NU exigeait les séparateurs canoniques « ", " et ": " — tout
   JSON INDENTÉ (le token « {\n » en premier) ROUGE GRAMMAIRE-REFUSÉ en
   masse (13/18 loupes à l'essai CLI du 02/12 ; 15+ au run du maître du
   03/12). CORRIGÉ : `JsonCompiler(whitespace_flexible=True)` — les blancs
   libres ENTRE les jetons ; le schéma demeure STRICT (const, bornes,
   champs fermés) — les violations réelles RESTENT refusées.
2. **LA COUPURE DU BORD** (la faute n°10) : la pièce n'était écrite qu'à la
   fin — 2 h de run perdues à la déconnexion de l'environnement. CORRIGÉ :
   LE CHECKPOINT — chaque loupe jugée SAUVEGARDÉE au
   checkpoint-jambe-e-<famille>.json ; au relancement la jambe REPREND là
   où elle était (temperature 0, déterminisme), la reprise COMPTÉE à la
   pièce ; ET tous les prints au FLUSH (la campagne ne demeure plus muette).
## 
## W32CORRECTIONS-T6 (03/12/2026) — LES DEUX FAUTES VÉCUES AUX RUNS DU MAÎTRE
DU 02/12 AU SOIR (qwen7b fermé en ~30 s, sftdpo jamais lancée)

1. **LA SONDE FAUSSEMENT ROUGE** (la faute n°14) : le gate du run qwen7b
   livra `CACHE-PERSISTANT-ABSENT` aux témoins `[0, 0]` sur UNE exception
   passagère à la seconde sonde — alors que le témoin UN portait
   `cached 205` au journal : le cache VIVAIT, le gate mentait. CORRIGÉ : la
   paire RETENTIE (3 essais), les VRAIS témoins du dernier essai lisible
   rapportés au gate.
2. **L'APPEL SANS DÉFENSE** (la faute n°15) : une panne HTTP passagère à
   un appel de tâche TUAIT la jambe sans trace. CORRIGÉ : l'appel aux TROIS
   essais au backoff borné, l'échec JOURNALISÉ (une ligne d'erreur au
   journal d'usage, jamais le vide), la loupe ROUGE `APPEL-ÉCHOUÉ` — le run
   CONTINUE.
   (LES FAUTES n°13 « le checkpoint exposé au coffre » et n°16 « la pièce
   étrangère » — la fermeture prématurée des runs qwen7b/sftdpo sur la pièce
   de la famille précédente — vivent au NOTEBOOK : voir RAPPORT-
   CORRECTIONS-T6.md à atelier-w32essai-cli/.)


## W32AMORTI-V3 (03/12/2026) — LE CORRECTIF DE LA CIBLE AMORTI MANQUÉE

la commande du maître « Cible amorti ≤150 MANQUÉE — il faut corriger ce
problème » — le plan gelé PLAN-W32AMORTI-V3.md (à l'atelier) :

1. **L'AMORTISSEMENT RÉALISÉ AU COMPTE (V1)** : le préfixe persistant,
   REFACTURÉ 18 fois par l'agrégat d'antan (3 816 jetons, 42 % du nominal
   501,8 — la faute F3 lue au diagnostic DIAGNOSTIC-AMORTI-T7.json), est
   désormais AMORTI UNE FOIS : amorti NOMINAL = (P + Σ marginales)/vertes ;
   le REFACTURÉ (la lecture d'antan, Σ tokens ÷ vertes — la loi §2.4 du
   PLAN-W32COUT) et l'effectif (cached déduits) publiés CÔTÉ À CÔTÉ ;
2. **LA CHARGE UTILE (V2)** : le message user porte le bloc · N · la classe
   · la paire « ancienne » → « nouvelle » (~43 jetons contre ~240) ;
   l'empreinte 64hex ÉLIMINÉE du bord (57 jetons/tâche jamais rendue par le
   modèle — le contrôle EMPREINTE-DIVERGENTE reconduit côté harnais) ;
3. **LE GABARIT L1 (V3)** : la borne AU gabarit (« offset » :
   <index 0..N-1>) — la voie PLAN-HARNAIS-V2 ;
4. **LES LEVIERS CLOS RECONDUITS (V4)** : whitespace_flexible (la faute n°9),
   json_schema au bord, les checkpoints T6 (la faute n°10), le journal des
   réponses brutes (L4).

LA JAMBE f (jambe_f.py — la pièce du kit) : LA CIBLE INCHANGÉE (l'amorti ≤150
+ la faisabilité ≥ 15/18) — COURSE au lieu d'être manquée, jamais re-tirée ;
les verdicts clos du 03/12 demeurent publiés tels quels, la mesure v3 vit
CÔTÉ À CÔTÉ.
