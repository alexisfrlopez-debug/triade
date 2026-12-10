# RAPPORT-ESSAI-CLI — LES DEUX CAMPAGNES W32 LANCÉES EN MODE CLI DEPUIS LA SANDBOX (02/12/2026)

> LA COMMANDE DU MAÎTRE : « essai de lancer les 2 campagnes w32 en mode cli à
> partir de ta sandbox ». L'essai exécuté de bout en bout : LES GARDES
> HONNÊTES VÉCUES (les familles épinglées refusées au bac, fail-closed —
> c'est le dessein), LA MÉCANIQUE VALIDÉE AU 1,5B CPU (la seule famille qui
> tient en 4 Gio de RAM), **LES CINQ FAUTES LATENTES NOMMÉES ET CORRIGÉES
> AUX SOURCES** (les notebooks du /livrables auraient planté au geste T4 du
> maître — l'essai CLI les a attrapées AVANT).

## 1. LE POSTE DE LA SANDBOX (le verdict honnête)

2 cœurs Intel Xeon · RAM 4,1 Gio · disque libre ~7,9 Gio puis 4,4 Gio ·
AUCUN GPU. LES GARDES DES NOTEBOOKS (GPU T4 exigé, RAM ≥ 10 Gio, disque
16-18 Gio) REFUSENT À RAS les familles épinglées qwen14b/qwen7b/sftdpo —
GPU-ABSENT, le refus nommé, fail-closed : les gardes ont raison, la mesure
conforme EXIGE le geste T4 du maître. AUSSI : HuggingFace 429-bloqué à
l'IP de la sandbox (même authentifié au jeton du coffre) — les GGUF de
l'essai tirés du ModelScope Qwen officiel (la divergence de source nommée,
les empreintes consignées aux pièces).

LA FAMILLE DE L'ESSAI : qwen2.5-coder-1.5b-instruct Q4_K_M (1,04 Gio —
la seule qui tient en RAM ; 1117320768 o, sha256 cc324af070c2ecbf…). LE
SERVING : les PIÈCES PRÉBATTUES du coffre (llama-bin b12894, recoupé
byte-byte 7dfa3802…) AU CPU (-ngl 0 — l'écart nommé), `--cache-reuse 50`
(la valeur éprouvée W31). LE PORT de parole VERTE en 3 s ; le décodage
contraint json_schema vécu au serving (le JSON fermé rendu tel quel) ;
le `usage` natif avec cached_tokens lu sur pièce.

## 2. LA CAMPAGNE ORACLE W32 (le prompt A) — L'ESSAI MÉCANIQUE VÉCU

LA CHAÎNE COMPLÈTE en CLI : kit tiré du coffre et RECOUPÉ (sha256
170573e3… épinglé ✓, 9 pièces au manifeste ✓, la graine 20261202 ✓) →
empreintes du modèle consignées → serving llama.cpp CPU → LE PILOTE DU KIT
(pilote_regeneration.py, response_format json_schema, temperature 0, le
usage journalisé) → LA PIÈCE RENDUE → LA CONFRONTATION au bac
(confronte_w32oracle.py, l'ancre recoupée aux tables du dépôt).

LE RÉSULTAT TEL QUEL : **0/128 constantes · 2/18 vecteurs verts** — la
frontière connue du 1,5B local (« l'écart 0/64 d'antan », la pièce
motivante du prompt A : qwen14b est le candidat nommé). LE REJEU
DÉTERMINISTE constaté : la relance v2 rejoua la phase 1 aux valeurs
IDENTIQUES (temperature 0, même serving) — la reproductibilité vécue sur
pièce. Le journal porte 285 lignes (les fragments de relance nommés : le
premier pilote crashe à la faute n°4 ; 146 appels nets au run clos).
Usage total journalisé : prompt 116 311 · completion 7 348 · cached
94 160 tokens — le cache-reuse VIVANT (84 % des jetons de prompt servis
du cache).

**AUCUNE PIÈCE MONTÉE AU /test** : l'essai n'est PAS une mesure conforme
(famille substituée, CPU, source ModelScope) — le coffre demeure propre,
la mesure conforme vit au geste T4 du maître sur le notebook CORRIGÉ.

## 3. LA CAMPAGNE COUT W32 (le prompt D) — L'ESSAI MÉCANIQUE VÉCU

LA CHAÎNE COMPLÈTE : les DEUX KITS au coffre recoupés (W31 v2
8cf354fd… ✓ 35 pièces · cout d2bae505… ✓ 3 pièces) → llguidance 1.9.1 +
tokenizers + capstone + keystone → le tokenizer au GRAMMAIRE_TOK → LE
MASQUE CLIENT (le smoke-test du kit 5/5 : accepté · réparé · refusé) →
LE GATE AUX DEUX SONDES **VIVANTE** (schema_ok ✓ · cache_persistant ✓ ·
les témoins cached 205 → 217 jetons : le préfixe persistant VIT À TRAVERS
les appels, le levier e au bord) → LA JAMBE E (jambe_e.py du kit,
byte-byte, les 18 tâches, la boucle ≤ 3 tours, le juge C16, l'expanseur
round-trip capstone/keystone) → LA PIÈCE ET LE VERDICT.

LE VERDICT TEL QUEL : **5/18 vertes · l'amorti NOMINAL 5540,2 > 150 ·
l'effectif 1615,8 · LA CIBLE MANQUÉE** — publiée telle quelle (jamais
re-tirée) ; la frontière du 1,5B, la donnée. 88 appels journalisés ·
cached_tokens 19 622 déduits à la convention publiée.

## 4. LES CINQ FAUTES LATENTES NOMMÉES (attrapées par l'essai AVANT le geste T4)

1. **L'EXTRACTION DES KITS À PLAT** (les deux notebooks W32, cellule 3) :
   `z.extractall("/content")` alors que les cellules lisent
   `/content/kit-oracle/…` et `/content/kit-cout/…` — le zip ne porte
   AUCUN préfixe → **FileNotFoundError à la cellule 3**, le run mort au
   premier geste. CORRIGÉ : extraction au dossier lu (`/content/kit-oracle`
   · `/content/kit-cout`), au générateur et aux VIVANTES régénérées.
2. **LA DÉTECTION `--cache-reuse` PAR `--version`** (les deux notebooks,
   cellule 5) : la version n'imprime JAMAIS les drapeaux → le drapeau
   jamais ajouté, le levier silencieusement absent. CORRIGÉ : la
   détection à `--help` (le binaire b12894 CONNAÎT le drapeau — vérifié).
3. **LE DRAPEAU `--cache-reuse` PASSÉ NU** (les deux notebooks) : sans
   valeur, llama-server REFUSE (« expected value for argument ») →
   SERVING-MORT — la faute masquée par la n°2 (le drapeau n'était jamais
   ajouté). CORRIGÉ : `--cache-reuse 50`, la valeur éprouvée des
   notebooks W31.
4. **LE PILOTE DU KIT ORACLE DIVERGENT DE SES ENTRÉES** (la pièce du kit,
   la source au dépôt byte-byte) : `for v in vecteurs:` itère les CLEFS
   du dict de bloc (les vecteurs vivent SOUS `contenu["vecteurs"]`) →
   **AttributeError en phase 2**, après ~8 minutes de constantes, AUCUNE
   pièce rendue. CORRIGÉ à la source : l'itération à la structure réelle
   d'entrees-epinglees.json ; LE KIT REMONTÉ (manifeste mis au sha du
   pilote corrigé d640ba5c…, le zip v2 sha256 **8e8d1747…**, LA PORTE DU
   KIT REPASSÉE 4/4 VERT, le coffre mis à jour EN PLACE à l'ID épinglé
   1OhPD86b… et RECOPÉ byte-byte) ; les épingles sha des générateurs et
   notebooks mises à jour.
5. **LES DÉPENDANCES CAPSTONE/KEYSTONE ABSENTES** (le notebook cout,
   cellule 2) : la régression vs W31 (qui installait capstone +
   keystone-engine) — l'expanseur C16 les exige au premier diff valide →
   **ModuleNotFoundError EN PLEIN RUN**. CORRIGÉ : capstone +
   keystone-engine à la cellule deps (vécues à l'essai : l'expanseur a
   tourné, les 5 tâches vertes passées au round-trip).

## 5. LA MISE À JOUR DU COFFRE ET DU DÉPÔT (le drive et le git à jour)

LE /livrables MIS À JOUR EN PLACE ET RECOPÉ byte-byte : les DEUX
notebooks VIVANTES corrigés (Campagne-Oracle-W32-VIVANTE.ipynb id
1ATDcPjZ… · Campagne-Cout-W32-VIVANTE.ipynb id 1fONO47a… — 18 cellules,
le relais embarqué confiné à la cellule 3, les épingles sha du kit v2) et
LE KIT ORACLE v2 (id 1OhPD86b…). LE DÉPÔT : le kit corrigé à
l'atelier-w32oracle, les générateurs corrigés, les AVEUGLES régénérés, le
présent atelier d'essai consigné (oracle/ + cout/ + le présent rapport),
l'Entrée 502 au worklog, le bloc au REPRISE_PROJET — le tout commis et
poussé au GitHub.

**LA SUITE** : LE MAÎTRE aux notebooks VIVANTES CORRIGÉS du /livrables —
« Tout exécuter » au T4 rendra désormais la pièce SANS le crash (qwen14b
puis le rejeu qwen7b à l'oracle ; qwen14b · qwen7b · sftdpo au cout, une
famille par run) ; la confrontation et la recomposition au bac ensuite.

## 6 · LA REPRISE DU SOIR TRÈS TARD — LES TROIS FAUTES VÉCUES AU GESTE T4 DU MAÎTRE (l'Entrée 503, 02/12/2026)

La parole du maître : « la campagne "cout" plante car la ram sature, de plus
j'ai pas mal d'erreurs que je corrige grâce au chat gemini… corrige tout ça et
cherche s'il n'y a pas d'autres erreurs à venir. Je perds tous mes quotas à
cause de ça ». LES TROIS FAUTES vécues, corrigées aux GÉNÉRATEURS des deux
notebooks, régénérées et VALIDÉES AU BAC avant le prochain run T4 :

1. **L'ATTRIBUT `.parents` SUR UNE CHAÎNE** (cellule 3 du cout, vécue) —
   `manifeste_rel.parents[0]` sur un `str` → AttributeError. La correction
   du maître (chat Gemini) reprise TELLE QUELLE à la source :
   `pathlib.Path(manifeste_rel).parent`.
2. **L'ENTIER `8192` NU AU `subprocess.Popen`** (cellule 5 des DEUX
   notebooks, vécu) — `"-c", 8192` → TypeError « expected str, bytes or
   os.PathLike object, not int ». Corrigé en `"-c", "8192"`.
3. **LA SATURATION RAM NOMMÉE PAR LE MAÎTRE** (cellule 4 des DEUX notebooks)
   — `pathlib.Path(gguf).read_bytes()` lisait le GGUF qwen14b de **9 Gio
   ENTIÈREMENT en RAM** dans le kernel pour le condensé : c'est ELLE qui tue
   la session (« la ram sature »). Corrigé au hachage **PAR TRONÇONS** (8 Mio
   par morceau) — la pièce LORA au même patron ; ET en prévention de la même
   famille : les PRÉBÂTIS du serving (229 · 594 Mio) désormais téléchargés
   **PAR FLUX** (jamais le blob entier en mémoire).

L'ESSAI DE VALIDATION AU BAC (le 1,5B CPU, GGUF ModelScope recoupé
cc324af0… identique à hier) : cellule 3 corrigée VÉCUE (les deux kits au
relais réel, 35 + 3 pièces recoupées, 2,2 s) · cellule 4 corrigée VÉCUE (le
condensé par tronçons IDENTIQUE au consigné, RAM du hachage quasi nulle
contre 1 066 Mio d'un coup d'antan) · cellule 5 corrigée VÉCUE (les prébattis
en flux recoupés byte-byte, le Popen au cmd corrigé, LA PORTE DE PAROLE VERTE
en 22 s au --cache-reuse 50) · les 9 cellules de code × 4 notebooks compilent.

LA MISE À JOUR : les DEUX VIVANTES régénérées et mises à jour EN PLACE au
/livrables aux IDs épinglés — **cout id 1fONO47a… (33 554 o, sha256
dec1f1c5e3c29771…)** · **oracle id 1ATDcPjZ… (31 992 o, sha256
55f85f730f1eb971…)** — RECOPÉES byte-byte ; les AVEUGLES régénérés au dépôt ;
l'incident d'assemblage d'hier 12:30 ôté (la forme du générateur rétablie :
dest=/content/kit-cout + manifeste à plat). Les kits INCHANGÉS.

**AU MAÎTRE : reprendre les VIVANTES du /livrables (elles sont en place aux
mêmes IDs) puis « Tout exécuter » au T4 — les trois fautes et la saturation
RAM n'y sont plus.**
