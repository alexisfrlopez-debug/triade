# LISEZMOI — L'ATELIER W37P1NOYAU (P1, la vague 37 « Débusquage », le chantier CH-07)

> Né le 09/12/2026 (la session S02) à la commande du prompt P1 pré-enregistré à
> l'Entrée 574 (PLAN-W37DEBUSQUAGE.md, gelé à EMPREINTES-PLANS-VAGUE37.txt) —
> la fondation que P2 et P3 attendent. Le protocole : ../PROTOCOLE-SESSIONS-Z.md ;
> la fiche : ../CHANTIERS/CH-07.md ; la décision : **D285** (docs/DECISIONS.md).

## LES PIÈCES

| Pièce | Rôle |
|---|---|
| `noyau_terrain.py` | **LE MODULE AUTONOME** — la boucle d'evidence (la spécification § 8.4, née D43) découpée : les CINQ éléments normés (journal d'exécution, lecture asymétrique, instrumentation contractualisée, diff chirurgical, archive brute), le CONTRAT D'ENTRÉE MINIMAL (binaire cible, modèle d'environnement aux SEPT éléments, scénario, schéma de témoin), les REFUS NOMMÉS (ARCHIVE-MUTÉE, LECTURE-NON-JOURNAL, EMPREINTE-ASSERTÉE-FAUSSE, CONTRAT-INCOMPLET, JOURNAL-VIDE, SONDE-SANS-FAIT) — stdlib Python seule, aucune dépendance au dépôt |
| `manifeste-noyau.json` | **LE MANIFESTE** — la déclaration du module (les cinq éléments, le contrat du rejeu, CE QUE LE DÉCOUPLAGE PERD, les limites) |
| `rejeu_12_runs.py` | **LE REJEU** — le module appliqué aux DOUZE runs Loupe archivés, en lisant UNIQUEMENT les journaux ; la table historique (`scripts/extraire_donnees_v100.py`, l'édition v0.10.0) lue PAR IMPORT — zéro valeur retapée |
| `rapport-rejeu.txt` + `.json` | **LE RAPPORT DE REJEU** — les verdicts recomposés : les 2 verts (runs 11-12), les 8 rouges localisés à l'intervalle près, les 2 écarts nommés (runs 1-2 : aucun journal possible), L'ÉCART DE TABLE (runs 4 et 7) — l'état du rejeu D285 tel qu'il vécut (la table fautive d'antan), conservé tel quel |
| `verification_correction_d286.py` + `constat-correction-d286.txt` | **LA LOI 4 DE LA CORRECTION D286** — la table corrigée éprouvée par le module : les dix journaux rejoués SANS override, 10/10 sans refus, 10/10 concordants au rejeu d'antan |
| `controles_negatifs.py` + `controles-negatifs.txt` | **LES QUATRE CONTRÔLES NÉGATIFS** (la loi 8 : tout garde neuf falsifié) — CN1 l'octet muté → ARCHIVE-MUTÉE ; CN2 la ligne retirée → l'intervalle SE DÉPLACE, la mortalité ne disparaît pas ; CN3 le diff chirurgical falsifié ; CN4 la lecture asymétrique refuse un diagnostic pour journal |
| `archives/` | **L'ARCHIVE BRUTE DU REJEU** — les 34 pièces rapatriées du coffre (`ARCHIVE/test/archives-preuves/` et la copie au nettoyage-20261208) : les journaux `temoin-loupe.txt`, les captures `temoin-vitrine.txt` et les VERDICT du terrain des runs 3-12 — chaque empreinte au rapport de rejeu |

## LA MÉTHODE (les LOIS COMMUNES tenues)

1. **Zéro valeur retapée** : tout verdict recomposé l'est depuis les octets bruts
   des journaux ; les classes de CAUSE consignées (le diagnostic d'atelier
   d'antan) se lisent de la table historique par import — jamais copiées.
2. **Un run absent est un écart nommé** : les runs 1-2 n'ont AUCUN journal (le
   VRAI chargeur refusa `0xc000007b` avant tout geste — la preuve en est le
   refus consigné aux Entrées 204-205) ; le module les NOMME, il ne reconstruit rien.
3. **La table cède au journal** : la colonne `piece_sha256` de la table porta
   `388d4680` (la pièce dev.7) aux runs 4 et 7 ; les témoins assertent
   `1f2da283` (dev.4) et `13a869a3` (dev.6), recoupés au worklog — le module
   l'a ATTRAPÉE (EMPREINTE-ASSERTÉE-FAUSSE). **La correction fut PRISE par la
   décision D286** (le 09/12/2026, à la commande du maître « ok correction de la
   table ») : la table corrigée, la colonne pièce ANCRÉE au journal au script
   même, le constat 10/10 sans override à `constat-correction-d286.txt`
   (`verification_correction_d286.py`).

## CE QUE LE DÉCOUPLAGE PERD (nommé au manifeste)

- **L'intégrité scellée** : l'empreinte de la pièce est ASSERTÉE au journal par
  le terrain, plus garantie par une chaîne de scellement hors-ligne ;
- **La traçabilité de carte** : les adresses scellées, la génération de carte et
  la lignée signée ne voyagent pas.

Le transférable est **LA BOUCLE, PAS LA GOUVERNANCE** : la confiance en la
pièce elle-même se traite à la gouvernance de celui qui branche le noyau.

## LA LIMITE NOMMÉE (la classe C43 au vocabulaire)

Le module **reproduit une campagne connue** par lecture de journaux archivés :
il ne découvre rien encore ; il ne prouve rien au-delà de ce que les journaux
prouvent. P2 (la taxonomie générative) et P3 (l'entrée arbitraire) attendent ce
socle — le chantier CH-07 demeure OUVERT à la fiche.
