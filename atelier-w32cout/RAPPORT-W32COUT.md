# RAPPORT-W32COUT — la clôture de la campagne cout W32 (le prompt D, la vague 32)

Le 04/12/2026 — la lecture au bac des trois pièces closes au /test du coffre,
l'étape de vérification du plan § 2.5 CONSOLIDÉE par script (`cloture_w32cout.py`,
zéro valeur tapée), le verdict TEL QUEL. La pièce de la clôture :
`atelier-w32cout/confrontation-w32cout.json`.

## 1. Les trois runs du maître (le geste T4, la VIVANTE T7 du /livrables)

UNE FAMILLE PAR RUN, la grille OPT-16 étendue (la graine 20261117, l'ordre
jamais re-tiré), la jambe f du correctif v3 (PLAN-W32AMORTI-V3), le gate aux
trois sondes VIVANT partout (le schéma conforme · le cache persistant — les
témoins 177 · 189, la sonde préfixe 177 · P lu 181, l'écart publié).

| | qwen14b (run principal) | qwen7b (le second serving de l'étape de vérification) | sftdpo (la famille fine-tunée) |
|---|---|---|---|
| la pièce au /test | 8 252 o · sha256 `63c67d55…` · rendue 19:40:34Z (03/12) | 8 580 o · sha256 `fda8c5d1…` · rendue 19:59:15Z | 8 649 o · sha256 `4fb2a740…` · rendue 20:28:18Z |
| le modèle épinglé | bartowski Qwen2.5-Coder-14B Q4_K_M | bartowski Qwen2.5-Coder-7B Q4_K_M | bartowski Qwen2.5-Coder-7B Q6_K + l'adapter LORA `adapter-rlvr-v2-lora.gguf` (sha256 `659a673e…`, le `--lora` seul) |
| le bord | T4 (14,6 Gio) | T4 (14,6 Gio) | T4 (14,6 Gio) |
| l'horloge | 1 680 s du premier appel au dernier (19:12:08Z → 19:40:08Z — vingt-huit minutes d'un trait) | 783 s aux loupes (19:45:55Z → 19:58:58Z — treize minutes) | 1 033 s aux loupes (20:10:54Z → 20:28:07Z — dix-sept minutes) |
| le journal | 21 lignes (3 sondes + 18 loupes), 7 287 o, continu | 23 lignes (3 sondes + 20 appels), 7 918 o, continu | 23 lignes, 7 906 o, continu |
| reprises | 1 (aucune coupure vécue) | 1 (aucune coupure vécue) | 1 (aucune coupure vécue) |

Les trois zips RECOPÉS byte-byte au bac : les empreintes conformes aux
consignes des Entrées 511/512, l'extraction du coffre IDENTIQUE aux pièces de
l'atelier (`pieces-qwen14b-t7/` · `pieces-qwen7b-t7/` · `pieces-sftdpo-t7/`).

## 2. Le verdict par famille (le compte v3, les trois lignes JAMAIS une seule)

| | qwen14b | qwen7b | sftdpo |
|---|---|---|---|
| la faisabilité | **18/18** | **17/18** | **17/18** |
| **l'amorti NOMINAL (la cible ≤ 150)** | **101,7** | **121,6** | **121,3** |
| l'amorti REFACTURÉ (la lecture d'antan) | 272,6 · IC95 [270,1 ; 275,4] | 323,9 · IC95 [266,2 ; 459,5] | 323,6 · IC95 [265,9 ; 459,2] |
| l'amorti EFFECTIF (cached déduits) | 91,6 · IC95 [88,9 ; 94,4] | 103,6 · IC95 [85,1 ; 145,1] | 103,3 · IC95 [84,7 ; 144,8] |
| le préfixe P (amorti UNE fois) | 181 | 181 | 181 |
| la marginale médiane | 90,0 | 86,0 | 86,0 |
| la completion médiane | 47,0 | 42,5 | 42,5 |
| le cached_total (% du prompt) | 3 259 (80,4 %) | 3 745 (80,6 %) | 3 745 (80,6 %) |
| les repairs locaux | 0 | 0 | 0 |
| **LE VERDICT** | **TENUE** | **TENUE** | **TENUE** |

## 3. L'étape de vérification du prompt D (consolidée sur pièces, zéro valeur tapée)

1. **LE REJEU AU SECOND SERVING EST LE RUN qwen7b** — la cellule 1 de la
   VIVANTE T7 le désigne : « qwen7b (le second serving de l'étape de
   vérification) ». La stabilité des verdicts à ± 1 tâche se lit sur pièces :
   18/18 au principal contre 17/18 au second serving — **une seule bascule,
   loupe-02-lire** (SCHÉMA-VIOLÉ au tour 3 aux deux familles 7B, le 14b la
   rendant verte) ; Δ = 1 ≤ 1 : **STABILITÉ TENUE**. La famille sftdpo porte
   le même profil que le second serving (17/18, la même loupe non-verte —
   zéro bascule entre les deux 7B).
2. **L'AMORTI RECALCULÉ DES JOURNAUX BRUTS PAR SCRIPT** — `cloture_w32cout.py`
   reconstitue les sommes par tâche des journaux jsonl (elles sont IDENTIQUES
   aux entrées des pièces, champ par champ), relit P (le cached_tokens médian
   des tours 1 : 181, conforme au publié) et rejoue `agrege()` byte-byte :
   **les agrégats publiés sont CONFORMES aux trois familles, jusqu'aux IC
   bootstrap (la graine 20261201 rejouée à l'identique)**. Aucune valeur
   tapée.
3. **LE LINTER C30/C32/C33** :
   - **C30 N-VALUE** : n = 18 aux trois, verts 18 · 17 · 17, appels 18 · 20 ·
     20, les lignes des journaux 21 · 23 · 23 (3 sondes + les appels) — tout
     recomposé des pièces brutes. **UN ÉCART NOMMÉ : l'ERRATUM de l'Entrée
     512** — la phrase « les 55 loupes vertes sur 54 » se recompose
     **52 loupes vertes sur 54** (18 + 17 + 17) ; l'amendement daté vit à
     l'Entrée 513, l'Entrée 512 demeure telle quelle (append-only) ;
   - **C32 RATIO-RECOMPOSE** : cached/prompt 80,4 % (3 259/4 054) · 80,6 %
     (3 745/4 648 aux deux 7B) ; le refacturé vaut ×2,68 · ×2,66 · ×2,67 le
     nominal v3 — tout ratio recomposé de ses opérandes non arrondis ;
   - **C33 GAIN-RECOMPOSE** : le gain contre le manqué d'antan (l'Entrée 507 :
     501,8 · 496,9 · 491,6) — **400,1 (×4,93) · 375,3 (×4,09) · 370,3
     (×4,05)**, chacun décomposé : la charge utile V2/V3 ôte 229,2 · 173,0 ·
     168,0 (501,8 → 272,6 etc.), l'amortissement au compte V1 ôte 170,9 ·
     202,3 · 202,3 (272,6 → 101,7 etc.) — les sommes recomposent les gains
     exactement.

## 4. La lecture (le verdict TEL QUEL)

1. **LA CIBLE PRÉ-ENREGISTRÉE EST TENUE AUX TROIS FAMILLES** — l'amorti
   NOMINAL 101,7 · 121,6 · 121,3 ≤ 150 ET la faisabilité 18/18 · 17/18 ·
   17/18 ≥ 15 : la dette CIB-EDIT-AMORTI de l'Entrée 507 est ACQUITTÉE au
   compte v3, la cible COURUE jamais re-tirée.
2. **LES VERDICTS CLOS D'ANTAN DEMEURENT PUBLIÉS TELS QUELS** — la campagne
   jambe e du 03/12 au matin (MANQUÉE au nominal 501,8/496,9/491,6) vit
   côte à côte avec la mesure v3 : les deux lectures sont au registre, aucune
   n'efface l'autre (la ligne CIBLES porte les deux).
3. **LA GRAMMAIRE REFUSÉE EST MORTE AU CHAMP** — zéro GRAMMAIRE-REFUSÉ aux
   trois familles (le masque client whitespace_flexible + json_schema au
   bord) ; la seule non-verte, loupe-02-lire, est un SCHÉMA-VIOLÉ au tour 3 —
   un résidu nommé : la loupe « lire » exige des familles 7B ce qu'elles ne
   rendent pas au schéma, jamais maquillé.
4. **L'AMORTISSEMENT PROMIS EST RÉALISÉ AU COMPTE** — le préfixe persistant
   (181 jetons, lu du serving) est payé UNE fois au lieu de 18-20 : la
   moitié du chemin vers la cible vient du compte (V1), l'autre de la charge
   utile (V2/V3) — la décomposition C33 ci-dessus.

## 5. Les pièces

- au /test du coffre : `TRIADE_cout_w32_qwen14b_preuves.zip` (8 252 o, sha256
  `63c67d552fdc82313a46bf99bc8daf02c253b8c27122ab5124d53c91908aaf23`) ·
  `TRIADE_cout_w32_qwen7b_preuves.zip` (8 580 o, sha256
  `fda8c5d1e9b75c6682276bccff4be493d3f7ae828dbddb6b2f89f37db73feb11`) ·
  `TRIADE_cout_w32_sftdpo_preuves.zip` (8 649 o, sha256
  `4fb2a7405e7e9319b5bc47071f876d331b6c1e4f709f95bec6442be4353b796c`) —
  recoupées byte-byte au bac, extraites à l'atelier ;
- la clôture : `atelier-w32cout/confrontation-w32cout.json` (le recoupement,
  les recalculs, la stabilité, le linter, l'erratum) ;
- le script : `atelier-w32cout/cloture_w32cout.py` (agrege/ic_bootstrap
  copiés byte-byte de jambe_f.py, les consignes lues du worklog) ;
- le présent rapport : `atelier-w32cout/RAPPORT-W32COUT.md`.

## 6. Les résidus (lus tels quels, jamais habillés)

- **l'étiquette d'antan au rapport-poste** : le titre des trois pièces dit
  « jambe e » — le contenu est jambe f (l'étiquette du générateur d'antan) ;
- **l'horloge-batterie vide** (0 o) aux trois pièces — la cellule du notebook
  ne l'écrit jamais ;
- **loupe-02-lire non-verte aux deux familles 7B** — la frontière nommée ;
- **l'erratum de l'Entrée 512** — « 55 loupes vertes sur 54 » : recomposé
  52/54, l'amendement daté à l'Entrée 513 ;
- **la campagne trois-bras S (le prompt F) DEMEURE PRÉ-INSCRITE, jamais
  courue** — le kit au dépôt, l'ordre stratifié gelé (graine 20261202), les
  stop rules D207 : elle attend sa session propre au serving GLM vivant. La
  vague 32 ne ferme pas sur elle.

## 7. La suite

Les restes de la vague 32 à la décision du maître : la campagne trois-bras S
à sa session propre ; le minting kit dev v1.4.1 + les recompositions
sftdpo/tierce à la commande ; la participation v1.3.1 à la décision. Les
registres à l'état 513 au coffre et au git.
