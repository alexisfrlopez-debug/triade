# TERRAIN-EVIDENCE — LE FRAMEWORK TRANSFÉRABLE (v1.0.0-draft)

> Extrait de TRIADE (la vague 35, le prompt 8) : la méthode « preuve de
> terrain + défauts nommés + gardes dérivés », applicable à TOUT code
> d'agent bas niveau (firmware, eBPF, drivers) — indépendante du projet
> d'origine, licence BSL 1.1 + Additional Use Grant recherche (celle du
> dépôt d'origine).

## 1. LE PROBLÈME TRANSFÉRABLE

Un agent écrit du code bas niveau. Le laboratoire le vérifie par émulation
différentielle (« preuve d'oracle »). TERRAIN : le même code exécuté réellement.
L'expérience TRIADE : **une classe de défauts échappe à l'émulation par
construction** — le chargeur, l'ABI, la sémantique OS, les conventions
d'erreurs, les hypothèses du kit. Le framework mesure CET écart au lieu de le
nier : chaque défaut échappé est NOMMÉ à sa naissance, sa classe consignée,
et converti en GARDE PERMANENTE dont le mécanisme naît de sa cause.

## 2. LES TROIS COMPOSANTS

### 2.1 LE JOURNAL DE PREUVES (evidence journal)
Append-only, public, horodaté. Chaque entrée : l'ID, la date, le statut
(vocabulaire fermé : EN ATTENTE / MESURÉ / REFUSÉ / PARTIEL), la pièce (le
fichier + sha256), la décision liée. Aucun statut tapé : TOUT statut dérive
du registre des pièces. Les erreurs ne se corrigent JAMAIS en silence : un
erratum daté vit À CÔTÉ de l'entrée fautive (append-only).

### 2.2 LA GRILLE DE CODAGE F/L
- **F (faille de formalisation)** : le modèle/émulateur ne représentait pas
  la contrainte violée (ex. : l'alignement de pile, la zone rouge SysV, le
  sens d'un code d'erreur).
- **L (faille de légitimité)** : la représentation existait mais la
  vérification l'a contournée (ex. : l'oracle dérivé de la spec fautive, le
  vecteur non exécuté).
Chaque défaut vécu est codé F ou L ; la distribution F/L EST le tableau de
bord de la confiance (TRIADE : 100 % environnementaux aux 11/12 itérations —
la leçon centrale : le rig lui-même et son milieu dominent).

### 2.3 LA RÈGLE « DÉFAUT NOMMÉ → GARDE DÉRIVÉE »
Pour chaque défaut échappé : (1) nommer la classe ; (2) consigner la pièce
brute ; (3) écrire la garde dont le MÉCANISME teste la cause (pas la
symptôme) — ex. TRIADE : l'audit ABI msx64 né au build, la sonde
SERVING-ABSENT, la porte jetons RFC 3161. Une garde n'est jamais « le test
du bug corrigé » : elle est FAIL-CLOSED (l'absence de pièce refuse le
verdict) et son contrôle négatif est éprouvé (la garde mutée doit refuser).

## 3. LE KIT MINIMAL

1. `linter_provenance.py` — le vérificateur de provenance : chaque
   affirmation numérique d'un document doit se dériver d'un registre committé
   (chemin + sha256), classes fail-closed, contrôles négatifs inclus.
2. LA SPÉCIFICATION DU BENCHMARK (§ 5) — la mesure comparative de
   localisation/édition sur binaires scellés.
3. LE PROTOCOLE RL (§ 6) — l'entraînement « stabilité d'écriture machine »
   à récompense typée (le verdict du juge, JAMAIS une similarité).

## 4. L'ÉPISTÉMOLOGIE À DEUX RÉGIMES (le transfert central)

- PREUVE D'ORACLE : émulation différentielle au labo — nécessaire,
  JAMAIS suffisante ; sa circularité est MESURÉE (TRIADE : 0/128 constantes
  régénérées inter-familles — l'oracle dérivé de I ne peut pas attraper une
  erreur de spec).
- PREUVE DE TERRAIN : exécution réelle, chaque défaut nommé, la frontière
  PUBLIÉE COMME RÉSULTAT (le mur n'est pas un échec : c'est la donnée).

## 5. LE BENCHMARK (spécification, pré-enregistrement exigé)

Localisation/édition sur binaires scellés : N blocs scellés (empreintes
publiées), TROIS bras — (a) l'agent à carte signée (la méthode), (b) le
désassemblage naïf + prompt plein, (c) le retrieval hiérarchique. Mesures :
la faisabilité (tâches vertes au juge), le coût tokens (usage natif du log),
la médiane n≥18, la graine consignée, l'ordre jamais re-tiré. TRIADE fournit
le noyau empirique (18 blocs, 3 baselines : naive 300 304 · retrieval 792 ·
fonction 2 074 tokens ; faisabilité 9/18).

## 6. LE PROTOCOLE RL (récompense typée, anti-récitation)

L'environnement : observer un fragment de carte → émettre la notation →
rÉCOMPENSE PAR NIVEAUX (syntaxe → expansion → round-trip → oracle →
mutation). LA RÉCOMPENSE = LE VERDICT DU JUGE, JAMAIS une similarité à une
référence (anti-récitation par construction). Les contrôles
anti-hacking font partie de la récompense (un jeu du juge REFUSÉ).
L'évaluation : la faisabilité ajouter/éditer AVANT/APRÈS sur la grille
gelée (graine 20261117, l'ordre jamais re-tiré), les résultats négatifs
publiés tels quels.

## 7. LA CONFRONTATION À L'ÉTAT DE L'ART 2025-2026 (le related work)

Les oracles exécutables « zero-degree-of-freedom » (Regehr, 2026),
l'incohérence comme mesure sans oracle (2026), et « LLM-proposed scenarios
without letting the LLM be the oracle » (2026) attaquent la CIRCULARITÉ au
niveau SOURCE ; terrain-evidence l'attaque au niveau OCTET/BINAIRE : la
cible de la vérification est le code machine scellé (pas la représentation
intermédiaire), et l'écart émulation/exécution est L'OBJET MESURÉ — chaque
défaut converti en garde permanente. La gouvernance à intention signée
(contrats Ed25519 hors-ligne liés aux plages d'octets) demeure la part
propre à TRIADE ; le framework présent en extrait la part réutilisable.

## 8. CE QUE LE FRAMEWORK N'EST PAS

- Pas une preuve de correction : une COMPTABILITÉ de l'écart.
- Pas un remplacement des preuves formelles : leur complément de terrain
  (TRIADE : Tamarin/ProVerif aux propriétés cryptographiques, la grille F/L
  aux défauts d'exécution).
- Pas une méthode d'évaluation d'agents génériques : le périmètre est LE
  CODE BAS NIVEAU écrit par agent, sous gouvernance vérifiable.
