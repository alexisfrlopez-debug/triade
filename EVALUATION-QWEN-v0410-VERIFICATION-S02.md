# LA VÉRIFICATION S02 DE L'ÉVALUATION QWEN v0.41.0 — LES ALLÉGUÉS RECOUPÉS AUX PIÈCES

*(S02, le 10/12/2026 à l'après-midi — la commande du maître au chat : le lien du partage
Qwen ; la discipline du projet : JAMAIS la parole d'un évaluateur seule sur un allégué —
la précédente évaluation (l'Entrée 582, S03) fut recoupée de même ; la présente recoupe
chaque allégué VÉRIFIABLE de ici, aux pièces et aux API, de mes mains.)*

## LE CONTEXTE

Le maître partagea au dossier EVALUATION-QWEN (livré par S04 à l'Entrée 585 : les SIX
PDF de l'édition v0.41.0 + le manifeste d'empreintes + le LISEZMOI, recoupés byte-byte
8/8 VERT) puis en fit l'objet d'une analyse externe par QWEN. Le partage rendit une
analyse en dix sections : le résumé, les points forts (8), les points faibles (11), la
pertinence scientifique, la rigueur académique, la neutralité, la transparence, le
novateur vs déjà-fait (la table), les suggestions (A–F) et HUIT PROMPTS « à soumettre
à un agent IA ». La capture intégrale vit au dépôt :
`Qwen__20261210_evaluation-v0410.txt` (et au dossier EVALUATION-QWEN du coffre).

## LES ALLÉGUÉS VÉRIFIÉS (chacun aux pièces — la table de vérité)

| # | L'allégué de l'évaluation | La recoupe S02 | Verdict |
|---|---|---|---|
| 1 | Le DOI 10.5281/zenodo.25045491 existe, publié le 10/12/2026, 3 packs | L'API Zenodo anonyme : le record vit, publication_date 2026-12-10, 3 fichiers | **VERT** |
| 2 | Le resource_type du record v0.41.0 : publication-other | L'API : `{publication, other}` exactement | **VERT** |
| 3 | Le record v0.40.1 (25039970) demeure « Journal article » — le résidu que v0.41.0 corrige | L'API : `{publication, article}` (« Journal article ») — CONFIRMÉ | **VERT** |
| 4 | Le miroir GitHub public et actif, « 0 star/0 fork (vérifié) », le dernier commit « split du complet » | L'API GitHub : public, 0 étoile, 0 fork ; la tête au moment de l'évaluation : 1172314 (la division) ; 1 030 commits à MA recoupe (l'évaluation lut 1 028 — MES DEUX commits arrivèrent après) | **VERT** |
| 5 | « manifeste d'empreintes sha256 recalculées 6/6 » | LES SIX PDF du dossier EVALUATION-QWEN rapatriés et RECALCULÉS de mes mains : 6/6 == le manifeste (52e2fd76… · 10a52676… · 56f48ab0… · 9638b058… · 2f5c7a1b… · 2b183e51…) | **VERT** |
| 6 | « le record Zenodo v0.40.1 annonce 639 → 657 valeurs » | La description du record 25039970 : « THE VALUES GATE both directions — 639 values at v0.40.0, 657 at v0.40.1 » — EXACT | **VERT** |
| 7 | « le LISEZMOI v0.41.0 annonce 655 → 661 » | Le LISEZMOI-livrables-v0.41.0.txt : « LA PORTE DES VALEURS : 655 valeurs v0.40.1 → 661 v0.41.0 » ; le record v0.41.0 : « the values gate 655 → 661 » — EXACT | **VERT** |
| 8 | **Le point faible n° 11** : « la transition 657→655 (v0.40.1, ancienne vs nouvelle méthode) n'est pas explicitement imprimée » | **NUANCÉ** — la note EXISTE au RAPPORT-VERIFICATION-v0410.txt : « L'INVENTAIRE v0.40.1 recompté ici à la liste d'exclusion CORRIGÉE (15.848 annoté d'avance — le résidu (b) fermé) : le compte d'antan l'avait compté (657 à sa liste d'alors) » — pièce de la SOUMISSION, **ABSENTE des 8 pièces du dossier d'évaluation** ; la recomposition chiffre à chiffre (657 − 15.848 exclu − 0.41 exclu = 655) demeure non imprimée comme ligne canonique, et la note manque au LISEZMOI et à la description du record — LE RÉSIDU RÉEL : la ligne canonique, pas l'explication (elle vit au rapport) | **NUANCÉ** |
| 9 | Les statistiques « recomposées indépendamment » : κ=0,797 ; Fisher 9/18 vs 18/18 p=0,001033 ; Fisher 7/7 vs 1/7 p=0,0047 ; la forensique D278 14,11/14,45/14,0/14,34 ; 1056,04/77,49=13,63 vs 13,71 ; 17061/9=1895,67 ; 79,5/27,5=2,89 ; Clopper-Pearson 11/12 ≈ [0,615 ; 0,998] | RECOMPOSÉES au script (atelier-evaluation-qwen-v0410/recomposition-stats.txt) : **8/8 EXACTES au dernier chiffre** | **VERT** |
| 10 | « La référence SuperCoder est exacte (95,0 %, 1,46× vs gcc -O3, v4 du 8 août 2026 — vérifié sur arXiv) » | arXiv:2505.11480 v4 « Sat, 8 Aug 2026 » : « SuperCoder attains 95.0% correctness and 1.46x average speedup » — EXACT | **VERT** |
| 11 | « Le fit log-log du mur b=0,472, R²=0,873 ✓ (exact) » | NON RECOMPOSABLE de ici sans le jeu de données du mur — l'allégué demeure à la source de l'évaluateur (nommé honnêtement) | **À SA SOURCE** |

**LA NOTE DE VÉRACITÉ** : sur TOUT ce qui se recoupe de ici — les records publics, le
dépôt, les pièces du dossier, les huit statistiques recomposables, la référence externe —
l'évaluation ne se trompa pas d'un chiffre. Sa factualité est INTÈGRE ; ses réserves
méthodologiques (κ inter-LLM calibré, circularité P5 non exécuté, H7 non fermé, plancher
AES non publié) recoupent L'ÉTAT VÉCU DU PROJET — le maître retrouve aux registres ce que
l'évaluateur lut aux pièces.

## LA RELECTURE DES SUGGESTIONS À LA LUMIÈRE DES CHANTIERS (le plan du projet déjà en vie)

| La suggestion de l'évaluation | L'état au projet | Le geste |
|---|---|---|
| « Exécuter P2–P6 pré-enregistrés » (mur-stat ≥3 runs + IC bootstrap ; roofline ; héritage ; mutation couche I ; formal-walls) | atelier-w36murstat · w36roofline · w36heritage · w33mursformels vivants ; LA MUTATION COUCHE I = le plan P5 d'antan NON EXÉCUTÉ (≠ le CH-11 « canaux auxiliaires » de la vague 37, clos) | campagne de labo session-exécutable (le prompt 5 de l'évaluation) |
| « Fermer H7 par randomisation stratifiée (28 unités) » | le plan pré-enregistré vit, non couru | LE KIT TERRAIN GUI 0-CLIC au patron du maître (au poste) |
| « κ humain + P7 multi-opérateurs » | P7 À LA COMMANDE du maître (sa sélection des cibles et des deux codeurs) | le maître |
| « Runs matériels » (fence.i silicium, dudect n≥10 × N∈{60,200,400} × ≥2 machines, NV TPM/RPMB réel, 3e machine Loupe) | CH-02 EN ATTENTE DU MAÎTRE ; les kit GUI 0-clic le servent | le maître + les kits |
| « Analyser les 463 accès non résolus, killers ciblés pour les 21 survivants » | la matière de labo, session-exécutable AU BAC | campagne de labo |
| « Témoins hors machine : Rekor/Sigstore en plus du RFC 3161 » | l'ancre RFC 3161 vit (Sectigo) ; le log de transparence NON | outil de labo + geste |
| « AES ctr8-zmm + plancher roofline llvm-mca publié » | W35P4VAES/W36roofline les ateliers ; le plancher NON publié | notation sur copies de labo + le kit de mesure au poste (le prompt 3) |
| « Éditer contraint 18/18 à ≤150 amorti » (OPT-16 + llguidance) | OPT-16 vécut (79,5 médians, 9/18) ; la fusion NON | campagne (le prompt 1) |
| « Ajouter par héritage R7 glue-only » | l'atelier w36heritage ; le diff D264 scellé | campagne (le prompt 2) |
| « Oracles incrémentaux → ×1 bras C » | le stack mem v2 fit ×23,9→×3,0 ; l'incrémentalité le levier restant | chantier de labo (le prompt 4) |
| « Benchmark public SERVING-FIDÈLE » | la gate SERVING-ABSENT vit au projet (la fidélité du serving mesurée) | LA CONTRIBUTION AUTONOME (le prompt 6) |
| « Clarté éditoriale du noyau (glossaire, table H1–H8, prose anglaise, la note 657→655 canonique) » | la matière de l'ÉDITION SUIVANTE | édition (le prompt 7) |
| « Protocole de fusion multi-sessions sans outrepasses (D288) » | LES OUTREPASSES VÉCUES au pre-commit prescriptif (« REFUS SOURCE-MODIFIEE », l'état permanent depuis l'Entrée 575 — l'évaluation les vit aux commits) | outil de coordination (le prompt 8) |
| « RLVR à récompense typée, publier le run v14 quel qu'il soit » | CH-01 EN ATTENTE DU MAÎTRE (le run au compute) | le maître |
| « la licence BUSL-1.1 » | les choix du maître (consignés aux mints) | le maître |

## LA SYNTHÈSE S02 (l'avis consigné — le maître tranche)

L'évaluation est **la plus favorable et la plus précise jamais reçue** : elle vérifia le
projet de l'extérieur sans une faute de chiffre, nomma le « first quantified account »
plausible mais « scoped jusqu'au pilote externe P7 », et sa liste de dettes recoupe
EXACTEMENT les plans pré-enregistrés du projet — elle CORROBORE la route déjà prise
(comme l'évaluation d'antan, l'Entrée 582, le fit). Les DEUX points que la précédente
évaluation ne vit pas et celle-ci nomme : (a) LE RÉSIDU DE LA NOTE CANONIQUE 657→655
(nuancé par la présente recoupe : l'explication vit au rapport de la soumission, la
ligne canonique manque au LISEZMOI/record — la matière de l'édition suivante) ; (b) LA
FRICTION DE GOUVERNANCE (les outrepasses du pre-commit prescriptif — vécue au projet
depuis l'Entrée 575, l'évaluation en fait une mesure à prendre : « mesurer le surcoût
de coordination », le prompt 8).

*(la consigne C-20261210-evaluation-qwen-v0410 à AU-MAITRE/ porte la recommandation
d'ordre lexicographique — Sécurité > Performance > Optimisation > Coût tokens)*
