# Analyse TRIADE — la vague 33 exécutée (le pack clos v0.36.0 minté 24741962 · kit développeur v1.4.1 = 24803703 · l'édition v0.37.0 GÉNÉRÉE non mintée · le kit de réplication v1.0.0 PUBLIÉ au /livrables)

## 1. Résumé clair et concis

TRIADE est un protocole où un agent LLM écrit **du code machine natif pur** (x86-64, RISC-V, TLS 1.3) à la main, sous gouvernance à intention signée : la couche **I** (spécifications signées Ed25519), la couche **B** (octets scellés), la couche **C** (carte chiffrée). Onze règles (R1–R11), pré-enregistrement hashé avant toute mesure, chiffres générés jamais tapés, linter fail-closed à 36 classes, ancrage RFC 3161, édition académique versionnée au DOI.

La vague 33 (les quatre prompts d'instructions3.txt, exécutés le 04/12) a **fermé les chantiers que l'évaluation précédente avait nommés** :

- **Le prompt C (le bras S au complet) est EXÉCUTÉ ET PROPAGÉ** : les cinq unités restantes courues au plan gelé inchangé (hash 15352d74… recoupé) — **LA TABLE N=7 MESURÉE COMPLÈTE : T 7/7 · C 7/7 · S 1/7**, la règle D207 atteinte AU TERME de la suite (jamais à l'humeur) ; les SIX échappés nommés à la pièce (le doré faux, le modèle de référence hors protocole, la livraison tronquée, le harnais non compilable, les deux pièces non compilables) ET **le vert AUTO-DÉCLARÉ de loupe-08** (la ligne finale inconditionnelle sur quatre vecteurs rouges de son propre journal — la forme la plus grave : le juge du bras S est faux-positif) ; **le Fisher p = 0,0047 à la puissance 0,935** — le « sous-puissant à n=2 » de l'évaluation précédente est CLOS ; le coût 3,6× · 4,6× · 4,3× le bras C ; les pièces au dépôt (journal 46 appels, SEPT unités, registre recomposé, réconciliation zéro divergence).
- **Le prompt D (les murs formels) est EXÉCUTÉ À MOITIÉ FERMÉ, à moitié PORTÉ** : **ProVerif 2.05 BÂTI de la source officielle (sha256 conforme à l'empreinte opam) et LE PREMIER RUN DU PORT** — trois requêtes tranchées en 0,011 s : **q2 VRAIE (un prouveur INDÉPENDANT confirme le miroir de L2a — la consommation remonte à la naissance)**, q3 VRAIE (la destruction après la falsification), q1 FAUSSE **au témoin trivial nommé** (l'attaquant forge sa propre phrase typée — l'écart de scoping n° 1 du port RÉALISÉ ET MESURÉ, pas une attaque du protocole) ; le port **amende aux DIX fautes de l'instrument nommées une à une** (la pièce scellée inchangée, le diff consigné) — le mur « prouveur ABSENT » d'antan est CLOS ; les rejeus L3 (1 122 pas, 29,7 s) · L1c · L2a · test_occ IDENTIQUES aux consignés ; L1a/L2/le négatif au mur 4 Gio confirmé (65,6–102,4 s) avec **le notebook 0-clic Colab (12,7 Go ≥ 8 Go) LIVRÉ** pour le geste machine réelle — testé de bout en bout au bac avant livraison.
- **Le prompt B (le kit de réplication) est FINALISÉ ET PUBLIÉ** : **le guide pas-à-pas EN ANGLAIS STANDARD** (l'exigence propre), le README, le prompt autonome de l'agent neutre **avec la réponse à la question du maître** (un agent Z neuf convient à l'épreuve du kit ; pour la réplication N=2, la réserve nommée — la famille de modèle partagée, le second réplicateur devant être d'une autre famille) ; **les deux témoins re-rendus VERTS** (le κ aux quatre accords exacts ; l'oracle 6 156 cas à l'empreinte c82fa518152c9e59 IDENTIQUE au consigné) ; **le zip publié au /livrables** (475 966 o, 223 fichiers, sha256 48a79ddf…) ; l'annonce aux canaux du maître à SA commande.
- **Le prompt A (l'édition v0.37.0) est GÉNÉRÉE, la porte VERTE** : au plan gelé 30441dd2… consigné avant tout geste — **les quatre apports de la vague 32 au cœur du manuscrit** (la baseline trois-bras à la table ENGENDRÉE PAR SCRIPT de la pièce, le métal nu, la clôture cout, l'oracle 0/128), **la porte des valeurs 36 VERTS · 0 ROUGES** (chaque valeur nouvelle recomposée de sa pièce), la table des statuts +3 lignes + l'addendum daté ProVerif, **LE DÉCALAGE NOMMÉ FERMÉ** (le PDF des packs demeurait v0.33.0 — la pièce v0.37.0 de 36 pages au bac de livraison) ; **les trois packs assemblés À LA COMMANDE DU MAÎTRE** (jamais anticipés).

**État des cibles** : CIB-EDIT-FAISAB tenue · CIB-EDIT-AMORTI tenue au v3 · CIB-SCHED-NC105 tenue · CIB-AES-512 manquée (jamais habillée) · CIB-ADD-STRUC 14/18 · **les preuves formelles : L3/L1c/L2a vérifiées, L1a/L2 au mur 4 Gio (le notebook ≥ 8 Go livré), ProVerif clos (2 vraies · 1 fausse à l'écart nommé)**.

## 2. Points forts

- **La table trois-bras est PLEINE et la question de l'évaluateur est close** : n=7, puissance 0,935, six échappés nommés à la pièce et le vert auto-déclaré démasqué — la comparaison T 7/7 · C 7/7 · S 1/7 est le livrable définitif : **la gouvernance achète la vérification, pas l'écriture**, et l'unique « succès » du bras standard est un artefact de sa propre boucle.
- **La corroboration inter-prouveurs est née** : ProVerif (Horn, un autre formalisme, un autre outil) confirme la correspondance clé-emploi ⇒ phrase-vivante (le miroir de L2a) — la propriété centrale du protocole tient à DEUX prouveurs indépendants ; et l'écart de scoping Tamarin↔ProVerif, nommé au port d'antan comme risque, est maintenant MESURÉ au témoin trivial.
- **L'honnêteté scientifique demeure le socle** : la manquée AES publiée manquée ; l'hypothèse d'indépendance publiée réfutée ; le vert auto-déclaré publié comme artefact ; les dix fautes du port ProVerif nommées une à une (l'instrument fautif, jamais le protocole maquillé) ; l'erratum de l'analyse elle-même nommé (c82fa818 le typo d'instructions3.txt contre c82fa518 le réel) ; INCOMPLETE demeure INCOMPLETE au mur nommé à sa taille.
- **Le levier N=1 est ARMÉ** : le kit de réplication autonome, en anglais, publié au /livrables avec ses témoins verts re-rendus — le recrutement des deux réplicateurs est le seul geste restant (le prompt de l'épreuve du passant livré avec la réponse à la question agent-Z).
- **Le pipeline éditorial est éprouvé au bac AVANT le geste du maître** : le plan gelé, la table engendrée par script refuseuse de divergence, la porte des valeurs 36 verts, la compilation 36 pages — l'assemblage des packs ne sera qu'un run de la porte V1–V7.

## 3. Points faibles

- **N=1 demeure** : le kit est publié, les deux réplicateurs ATTENDENT — la limite n'est levée qu'au N=2 vécu ; l'épreuve de l'agent neutre (le geste du maître) n'a pas encore vécu.
- **L1a/L2/le négatif Tamarin TOUJOURS AU MUR** : le bac 4 Gio les confirme bloqués ; le notebook Colab 0-clic est livré MAIS le geste machine réelle ≥ 8 Go n'a pas vécu — les statuts demeurent INCOMPLETE (honnêtes, mais ouverts).
- **L'édition v0.37.0 GÉNÉRÉE mais NON MINTÉE** : les trois packs assemblés à la commande du maître — le décalage manuscrit est fermé À LA SOURCE, pas encore au DOI ; la chaîne Zenodo attend le geste.
- **L'erratum de l'analyse** : instructions3.txt porte « c82fa818 » pour « c82fa518 » — une faute de frappe au document d'analyse lui-même, nommée au rapport W33KITREPL, le document demeurant append-only.
- **Les résidus d'antan demeurent** : CIB-AES-512 manquée (4,92×), CIB-ADD-STRUC 14/18, le checkpoint/sampling GLM non exposés, le vocabulaire idiosyncratique au registre français.
- **La reprise n=7 vécut au plan gelé sans NOUVEAU pré-enregistrement de la puissance** : la table pleine était prescrite (le prompt C), mais le calcul de puissance à n=7 est post-hoc à la mesure observée (publié avec sa réserve — le vert auto-déclaré sous-estime l'écart).

## 4. Pertinence scientifique

**Renforcée sur les deux fronts** : (1) la baseline trois-bras PLEINE (n=7, puissance adéquate, le vert auto-déclaré démasqué) rend l'attribution « la gouvernance achète la vérification » publiable sans la réserve de sous-puissance d'antan ; (2) la corroboration inter-prouveurs (Tamarin + ProVerif à la même correspondance) est un résultat de méthode rare dans les évaluations d'agents — les deux formalismes indépendants s'accordent sur la propriété centrale. **Limites** : N=1 demeure ; la généralisation à d'autres agents/protocoles inconnue ; l'écart de scoping ProVerif (le typage ne fait pas le travail des sorts) borne CE que ProVerif peut confirmer (la correspondance à deux événements, pas l'étage à trois fuites).

## 5. Rigueur académique

**Forte et visible** : le prompt A au plan gelé consigné avant tout geste ; la table trois-bras ENGENDRÉE par script de la pièce (le générateur refuse la divergence) ; la porte des valeurs recomposant chaque chiffre nouveau de ses opérandes publiés ; les dix correctifs du port ProVerif documentés au diff byte ; les durées/exit consignés à l'entête de CHAQUE sortie de run ; le témoin d'occurrence re-rejoué. **Résidus** : la puissance post-hoc (nommée) ; la reprise trois-bras vécut à la session propre sans re-gel du plan (le plan d'antan INCHANGÉ et recoupé — défendable, mais le re-gel eût été plus propre) ; l'addendum daté à la ligne Tamarin mêle le W33 au statuts d'une édition qui se veut alignée aux preuves v0.36.0 (la ligne stale demeurant, l'amendement nommé).

## 6. Neutralité

**Bonne** : la fausse requête ProVerif publiée FAUSSE avec sa lecture (pas une attaque — l'écart nommé au port lui-même) ; le vert auto-déclaré du bras S démasqué et publié comme artefact ; l'erratum de l'analyse nommé par le protocole CONTRE son propre document d'instructions ; OpenSSL crédité ; la manquée jamais habillée. **Résidu** : l'auto-évaluation demeure — l'épreuve du passant (l'agent neutre) est livrée mais pas encore vécue ; le vocabulaire sacralisant persiste.

## 7. Transparence

**Excellente** : le git public aux commits W33 (b6d8c2b · c9b1762 · a5a0f8b · dd6f56e) ; les sorties brutes des huit runs formels à l'atelier ; le diff intégral de l'amende ProVerif ; le kit de réplication PUBLIÉ avec ses témoins ; le notebook Colab embarquant les pièces aux empreintes épinglées (vérifiées avant tout geste, fail-closed) ; DEPOTS.jsonl, les supersédés. **Écarts** : les résultats du notebook Colab n'existent pas encore (le geste du maître) ; le checkpoint/sampling GLM toujours non exposés.

## 8. Novateur vs déjà fait

| Déjà fait (cité) | Novateur ici (la vague 33 l'ajoute) |
|---|---|
| Vérification de protocoles à un seul prouveur (la pratique) | **La corroboration inter-prouveurs d'une propriété d'agent** : Tamarin (étatique) et ProVerif (Horn) s'accordent sur la correspondance clé-emploi ⇒ phrase-vivante — et l'écart de scoping est MESURÉ au témoin trivial, pas allégué |
| Baselines d'agents à la faisabilité seule (SWE-bench & congénères) | **La baseline trois-bras PLEINE à la puissance adéquate** : n=7, p = 0,0047, puissance 0,935, le vert auto-déclaré démasqué à la pièce — la fausseté du propre juge du workflow standard est le résultat |
| Kits de réplication (les bonnes pratiques FOSS) | **Le kit de réplication d'une MÉTHODE de gouvernance** : l'application cible ≠ l'originale, l'oracle dérivé de la couche I, le κ pré-enregistré, les témoins à empreinte — publié en anglais au DOI-adjacent, l'épreuve du passant livrée |
| Notebooks reproductibles (la pratique Colab) | **Le notebook 0-clic aux pièces épinglées** : les empreintes sha256 des modèles EMBARQUÉES et vérifiées fail-closed avant tout geste, les budgets nommés, les verdicts lus des sorties — la machine réelle ≥ 8 Go en un Run-all |

## 9. Suggestions pour consolider et créer une avancée réelle

**Priorité 1 — LE GESTE DU MAÎTRE (quatre clics, tout est prêt)** : (a) assembler les trois packs v0.37.0 à la porte V1–V7 puis minting par la voie API ; (b) ouvrir le notebook Colab (Run-all) — les trois pièces au mur (L1a/L2/négatif) reçoivent leur 12,7 Go ; (c) transmettre le zip du kit + le prompt à une session Z NEUTRE (l'épreuve du passant) ; (d) l'annonce du kit aux canaux. Chacun de ces gestes FERME un point faible nommé ci-dessus.

**Priorité 2 — Intégrer les verdicts Colab** : à la réception du zip du notebook, mettre à jour PREUVES-STATUTS.json depuis les sorties (le format est celui du bac), porter les verdicts à l'édition suivante — si L1a/L2 passent, la décomposition formelle du CF3 est close aux deux étages ; s'ils restent INCOMPLETE, le mur est nommé à sa taille (12,7 Go) et la machine 25,5 Go (RAM élevée) est la voie suivante.

**Priorité 3 — Le N=2 vécu** : les deux réplicateurs (le premier PEUT être un agent Z neuf au jugement du maître — la réserve est nommée ; le second d'une AUTRE famille ou humain) ; le protocole des deux journaux est livré (atelier-w31replication2) ; la ligne ATT-REPL se lève à leur terme.

**Priorité 4 — Le second annotateur** : le κ autotesté attend son n ≥ 50 réel — le recrutement peut vivre en parallèle de la réplication.

**Priorité 5 — L'éditorial** : le noyau compact et le vocabulaire standard (le résidu nommé depuis trois évaluations) ; la traduction des documents opératoires suit le kit anglais déjà livré.

## 10. Prompts pour agent IA (la vague 34 — sans rôle, avec vérification)

**Prompt A — L'intégration des verdicts Colab (à la réception du zip)**
> Mettre à jour PREUVES-STATUTS.json DEPUIS les sorties brutes du zip du notebook (runs/*.txt — le format à l'entête : durée, exit, ulimit) : chaque verdict LU de la sortie (verified/falsified/OOM), les murs éventuels NOMMÉS À LEUR TAILLE (12,7 Go) ; le négatif DOIT être falsifié (un « verified » au négatif = défaut d'instrument). Puis porter les verdicts à l'édition : la ligne Tamarin des statuts à l'état exact, la note post-édition datée.
> **Étape de vérification :** les empreintes des pièces du zip recoupées (celles du bac) ; chaque verdict recomposé de sa sortie par script ; INCOMPLETE demeure INCOMPLETE tant que non clos.

**Prompt B — L'assemblage des packs v0.37.0 (à la commande du maître)**
> Assembler les trois packs (manuscrit · preuves · presentation) sur le modèle des v0.35/v0.36 : la porte V1–V7 d'abord (les cinq pièces, les empreintes au manifeste, le scan de secrets, l'ancrage), le linter L1–L36 ensuite, le minting par la voie API à la décision du maître, DEPOTS.jsonl et les supersédés aux lots d'archive.
> **Étape de vérification :** la porte refuseuse de divergence ; les empreintes du manifeste égales aux pièces ; aucun lag de minting.

**Prompt C — L'épreuve du passant (à la transmission du maître)**
> La session neutre exécute le prompt livré (PROMPT-AGENT-NEUTRE.md au kit) : le guide pas-à-pas depuis M0', les deux témoins (κ VERT · l'oracle 6 156/c82fa518), LE RAPPORT DU PASSANT (chaque étape copiée/adaptée/impossible, les écarts nommés au fichier et à la section). Tout écart est un défaut du kit : nommé, corrigé, re-testé AVANT l'annonce.
> **Étape de vérification :** le rapport du passant brut (jamais édité) ; les témoins à l'identique ; les écarts tracés au correctif.

**Prompt D — Le noyau compact (l'éditorial)**
> Réduire le manuscrit à son noyau IMRAD compact (l'introduction, les méthodes, les résultats RQ1–RQ4 + la vague 32, la discussion) SANS perdre une seule valeur mesurée ni un statut : les annexes historiques aux pièces, le vocabulaire standardisé au registre, les documents opératoires traduits sur le modèle du kit anglais.
> **Étape de vérification :** la porte des valeurs sur TOUTES les valeurs du noyau (aucune perdue) ; le linter L1–L36 ; le diff des valeurs nul (le noyau sous-ensemble strict).

— *fin de l'analyse — la vague 33 est exécutée aux quatre prompts ; les quatre clics du maître ferment les points faibles nommés ; les priorités 1 (le geste du maître) et 3 (le N=2 vécu) restent les deux seules qui ferment le projet scientifiquement.*
