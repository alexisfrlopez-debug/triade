#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA CONSIGNATION DES REGISTRES DE L'ÉDITION N=2 v0.41.0 (l'Entrée 583 —
la commande du maître « go édition suivante CH-03 ») : le worklog, le
tableau, l'OU-TROUVER, le REGISTRE-GROS-FICHIERS, la fiche CH-03,
CHANTIERS-EN-COURS, REPRISE_PROJET, la synthèse — la consigne AU-MAITRE
née à part. Chaque remplacement EST ANCRÉ (REFUS si l'ancre manque)."""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
FAITS = []


def remplace(nom_fichier, ancien, nouveau, nom):
    p = R / nom_fichier
    t = p.read_text(encoding="utf-8")
    if ancien not in t:
        raise SystemExit(f"[registres] ANCRE INTROUVABLE ({nom}) — {nom_fichier}")
    if t.count(ancien) != 1:
        raise SystemExit(f"[registres] ANCRE NON UNIQUE ({nom}) — {nom_fichier}")
    p.write_text(t.replace(ancien, nouveau), encoding="utf-8")
    FAITS.append(f"{nom_fichier} : {nom}")


# ---------------------------------------------------------------------------
# 1. LE WORKLOG — L'ENTRÉE 583 (append-only, à la fin du fichier)
# ---------------------------------------------------------------------------
ENTRÉE_583 = """
## Entrée 583 (10/12/2026 à l'après-midi, la suite de la 582 — la session S03 à la commande du maître « go édition suivante CH-03 ») — **L'ÉDITION N=2 v0.41.0 MINTÉE — LA DÉCLARATION ET LE κ AUX REGISTRES, LES DEUX RÉSIDUS DE PORTE CORRIGÉS, LE RESOURCE_TYPE HONNÊTE, LA MATIÈRE DES TRAVAUX DEPUIS PORTÉE AU COMPLET** : LA MATIÈRE [la proposition de l'évaluation (l'Entrée 582) exécutée : (1) LA DÉCLARATION N=2 ET LE κ AUX REGISTRES — le réplicateur Gemini 4 Hydrogen (famille AUTRE que GLM, éligible N=2 au plan pré-enregistré) : κ = +0,7971 à n = 52 (po = 0,846 · pe = 0,242 — 44 accords · 8 désaccords), LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, l'acceptation D189 REMPLIE (Landis-Koch « substantiel »), LE PARCOURS ENTIÉ TENU [l'oracle 6 156 cas verts · LA CALIBRATION AVANT CODAGE (7 accords · 3 désaccords aux trois zones pré-cartographiées) · M1' 8/8 notations VERT · M2' build VERT (536 verrous, conformité 161/161)] ; le premier réplicateur GLM (κ = +0,3144 à n = 35) L'HISTOIRE DATÉE ; la déclaration vivait au registre des preuves depuis le geste du maître du 06/12 (l'Entrée 549), la présente édition la porte aux REGISTRES PUBLIÉS ; (2) LE RÉSIDU (a) DE LA PORTE FERMÉ — LA NOTE DE PASSAGE DES COMPTES IMPRIMÉE au rapport de contrôle (le rapport v0.39.0/v0.40.0 publia « v0.39.0 : 507 · v0.40.0 : 538 » à la MÉTHODE D'ANTAN [les comptes dérivés comptaient comme valeurs], le rapport v0.40.1 recompta le corpus v0.40.0 à 639 à la MÉTHODE NEUVE [métadonnées dérivées exclues d'avance, séparateur unifié] — la divergence EXPLIQUÉE, le lecteur externe peut comparer ; l'inventaire v0.40.1 RECOMPTÉ ici à 655 : la présente porte EXCLUT d'avance « 15.848 » — le compte d'antan (657) l'avait compté, la faute même nommée par l'évaluation) ; (3) LE RÉSIDU (b) DE LA PORTE FERMÉ — LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ au __main__ de la porte des valeurs v0410 (toute valeur nouvelle non authentifiée → REFUS nommé, exit 2 — le VERT inconditionnel d'antan ne repasse plus la porte), « 15.848 » ANNOTÉ à la liste d'exclusion (un compte de lignes, JAMAIS une valeur mesurée), LES DEUX CONTRÔLES NÉGATIFS PROUVANT le refus (une valeur fabriquée injectée à la lecture de laboratoire → REFUSÉE ; l'annotation ôtée → REFUSÉE) ; (4) LE RESOURCE_TYPE HONNÊTE posé aux DEUX PORTES : PUBLICATION-OTHER (le type de la participation v1.4.0, DOI 10.5281/zenodo.24871564) — le patron d'antan reconduisait publication-article sans revue ; la licence BUSL-1.1 et la langue demeurent les choix du maître, consignés] ; LA CHAÎNE DE PIÈCES [le NOYAU v0.41.0 au corps INCHANGÉ (L'ÉPREUVE MOT À MOT tenue — les écarts v0.40.1 → v0.41.0 tous couverts par les paires de remplacement nommées ; les métadonnées dérivées au jour de la génération : plage D1–D288, Entrées 305–582, worklog 15 921 lignes, décisions 5 313 lignes, le statut de dépôt honnête — la dernière MINTÉE v0.40.1 au DOI 25039970, la présente mintée à la commande du maître par la voie API) ; les ANNEXES v0.41.0 (l'entrée changelog N=2 append-only : la déclaration et le κ, les deux résidus, le resource_type, les travaux depuis, la spécification et le Livre avancés) ; LA SPÉCIFICATION AVANCÉE à v0.15.22 (L'ANNEXE B ÉTENDUE À D288 — les décisions D284–D288 de la reprise multi-sessions portées au tableau décisionnel : la vague 37 débusquage et la classe C43, le noyau transférable P1, la table corrigée, la taxonomie générative P2, l'adjudication temps constant P5 ; la section de version v0.15.22) ; LE LIVRE DU COFFRE AVANCÉ à v1.21 (la référence de spécification portée à v0.15.22 — aucune règle touchée, aucune cérémonie changée) ; les PREUVES v0.41.0 (l'écart N=2 en six points + le socle demeuré reconduit + les RAPPORTS P6 [CH-12], le PROTOCOLE des sessions, la CURE terrain v101 LUS VERBATIM) ; la PRÉSENTATION v0410 (l'édition N=2 en six slides)] ; LES PORTES [LA GÉNÉRATION V1..V7 + L1..L43 ZÉRO ROUGE (V6 l'ancre v0.41.0 recoupée) ; LES MUTATIONS 42/42 (les 35 d'antan + les 4 de la vague 36 + les 3 de la vague 37, aux chaînes v0.41.0 — la C39 mutée à la présentation : la phrase « 79,5 tokens natifs médians » de la porte coupait à la frontière de page aux preuves, la mutation re-ancrée à la présentation saine) + LES DEUX de la porte des valeurs = 44/44 ; LA PORTE DES VALEURS 655 → 661 — ZÉRO PERDUE, ZÉRO FABRIQUÉE (6 nouvelles TOUTES AUTHENTIFIÉES : po 0,846 · pe 0,242 de PREUVES-STATUTS.json replication_kappa relu intégral ; les coupures de rendu 10,0 [« 10,000 » coupé] · 6.00 [la sortie file de l'exe au rapport terrain v101] · l'oracle 6 156 au séparateur de milliers)] ; L'ÉPREUVE DES SECTIONS [la v0.15.22 insérée décale : §1.28 la v0.15.22, §1.29 la v0.15.21, §1.30 la v0.15.20 — la liste d'exclusion tenue à jour] ; LE MINTING PAR LA VOIE API [le brouillon 25045491 né du record v0.40.1, LE DOI RÉSERVÉ 10.5281/zenodo.25045491 (la réserve pids/doi — le DOI naît du geste, jamais inventé avant), la ligne DEPOTS.jsonl portée en tête, LES TROIS PACKS assemblés et posés (soumission 419 887 o [5 entrées] · présentation 2 387 781 o [9 entrées] · complet 117 934 241 o — 4 977 ENTRÉES UNIQUES [3 977 servies de l'arbre courant, 715 reprises du v0.40.1, 285 ajouts de l'écart], LA CLÔTURE HÉRITÉE 233/233, L'ÉCART RECOUPÉ : les pièces de la matière toutes vivantes au complet ; MANIFESTE-PACKS-v0.41.0.json aux empreintes), les métadonnées aux DEUX PORTES (person_or_org gagnante ; licence busl-1.1 ; PUBLICATION-OTHER aux deux — la relecture anonyme confirme : resource_type {publication, other}), LE RECOUP 3/3 VERT, PUBLISH 202, LA VÉRIFICATION ANONYME 200 (version v0.41.0 · 3 fichiers md5 3/3 · resource_type other · licence busl-1.1), DOI.ORG RÉSOLU 200 — le concept édition à sa dernière publiée v0.41.0] ; L'ANCRE RFC 3161 re-posée sur les pièces finales (Sectigo — freetsa injoignable au geste [HTTP 500, deux tentatives], l'écart nommé au reçu, la vérification hors ligne openssl OK ; le témoin posé APRÈS la génération finale des pièces — la leçon : l'ancre vit sur les pièces FINALES)] ; LE SET v0.41.0 AU /livrables PAR LE JETON RELAIS RÉSUMABLE (12/12 md5 VERT — le complet 117,9 Mo par la voie résumable à quinze morceaux ; L'OUTIL upload_relais.py né au bac) ; LE SET v0.40.1 SUPERSÉDÉ au lot livrables_supersedes_20261210b (les 12 pièces déplacées — L'OUTIL move_relais.py né au bac : LA LEÇON NOMMÉE — les addParents/removeParents de l'API Drive sont des PARAMÈTRES DE REQUÊTE, jamais le corps JSON : le premier essai au corps retourna 200 SANS effet, reprisé aux paramètres il vécut) ; LA MATIÈRE DES TRAVAUX DEPUIS PORTÉE AU COMPLET [le SYSTÈME MULTI-SESSIONS (PROTOCOLE-SESSIONS-Z.md, TABLEAU-DE-BORD.md, CHANTIERS/, CONSIGNES/, SESSIONS/, l'instruction de démarrage — les Entrées 575–582) ; CH-12 P6 LA CONFORMANCE GÉNÉRATIVE (atelier-w37p6conformance) ; LES KITS EXE GUI (atelier-tests-windows-0clic-v100, atelier-terrainp4-0clic-v100/v101)] ; LES REGISTRES [la ligne DEPOTS.jsonl v0.41.0 en tête (24 lignes), l'OU-TROUVER à l'entrée v0.41.0, LE REGISTRE-GROS-FICHIERS PORTÉ (§ 1 le complet v0.41.0 ; § 2 le /livrables ; § 4 le record), la consigne C-20261210-minting-v0410 à AU-MAITRE/] ; L'ÉCART NOMMÉ AU MAÎTRE [l'atelier campagne-poste-v100 ne vécut JAMAIS à un complet — né à l'ère v0.38.0 (l'Entrée 533), absent des depots v0.38.0 → v0.41.0 — à sa commande (le présent écart ne le porte pas : la matière de l'écart N=2 est fixée, l'histoire s'ajoute à sa décision)] ; LA GARDE SECRETS À LA MAIN : 0 détection.
"""
worklog = (R / "worklog.md").read_text(encoding="utf-8")
(R / "worklog.md").write_text(worklog.rstrip("\n") + "\n" + ENTRÉE_583.lstrip("\n"), encoding="utf-8")
FAITS.append("worklog.md : l'Entrée 583 appendée")

# ---------------------------------------------------------------------------
# 2. LE TABLEAU DE BORD — la ligne S03, l'allocation, le pointage
# ---------------------------------------------------------------------------
remplace("TABLEAU-DE-BORD.md",
         "| 10/12/2026 10:16 Paris | OUVERTE — CH-03 (le minting v0.40.1 vécu ; l'évaluation externe de la v0.40.1 reçue au lien traitée — les allégués vérifiés aux pièces, les deux résidus de porte nommés, l'avis consigné à AU-MAITRE) |",
         "| 10/12/2026 11:45 Paris | OUVERTE — CH-03 (L'ÉDITION N=2 v0.41.0 MINTÉE à la commande « go édition suivante CH-03 » : la déclaration et le κ aux registres, les deux résidus de porte corrigés [note de passage ; refus VALEUR-FABRIQUÉE implémenté, 15.848 annoté], le resource_type honnête [publication-other], la spécification v0.15.22 + le Livre v1.21, la matière des travaux depuis au complet ; LE DOI 10.5281/zenodo.25045491, PUBLISH 202, la vérification anonyme 200 ; le set au /livrables 12/12 md5 VERT, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; l'Entrée 583) |",
         "la ligne S03 (le battement de l'édition N=2)")

remplace("TABLEAU-DE-BORD.md",
         "- **Dernière Entrée consignée : 582** (l'évaluation externe de la v0.40.1 reçue au lien du maître — les allégués vérifiés aux pièces, les deux résidus de porte nommés, l'avis à AU-MAITRE — S03),",
         "- **Dernière Entrée consignée : 583** (L'ÉDITION N=2 v0.41.0 MINTÉE à la commande du maître « go édition suivante CH-03 » — la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête — S03),\n- (la 582 : l'évaluation externe de la v0.40.1 reçue au lien du maître — les allégués vérifiés aux pièces, les deux résidus de porte nommés, l'avis à AU-MAITRE — S03),",
         "l'allocation (la 583 en tête)")

remplace("TABLEAU-DE-BORD.md",
         "| AU-MAITRE/ | 10 | C-20261210-evaluation-v0401 (S03 : l'évaluation externe de la v0.40.1 — les allégués vérifiés, l'avis aux six tâches, la proposition à sa commande) |",
         "| AU-MAITRE/ | 11 | C-20261210-minting-v0410 (S03 : L'ÉDITION N=2 v0.41.0 MINTÉE — le DOI 10.5281/zenodo.25045491, la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet) |",
         "le pointage AU-MAITRE (11)")

# ---------------------------------------------------------------------------
# 3. L'OU-TROUVER — l'entrée v0.41.0 en tête
# ---------------------------------------------------------------------------
OU = """*Mise à jour : 10/12/2026 à l'après-midi (Entrée 583 — L'ÉDITION N=2 v0.41.0 MINTÉE à la commande du maître « go édition suivante CH-03 » : LA DÉCLARATION N=2 ET LE κ AUX REGISTRES, les deux résidus de la porte des valeurs corrigés [la note de passage des comptes imprimée ; le refus VALEUR-FABRIQUÉE implémenté, 15.848 annoté], le resource_type honnête [publication-other], la spécification v0.15.22 + le Livre v1.21, la matière des travaux depuis au complet ; LE DOI réservé au geste même)*

- **L'ÉDITION v0.41.0 (L'ÉDITION N=2)** — le DOI 10.5281/zenodo.25045491 [le concept 10.5281/zenodo.24367343 — la dernière publiée au concept ; LE DOI RÉSERVÉ AU GESTE (POST draft/pids/doi — jamais inventé avant : la règle), PUBLISH 202, LA VÉRIFICATION ANONYME 200 (md5 3/3, resource_type other, licence busl-1.1), doi.org résolu] : LES SIX PIÈCES au pack-v410/ [le manuscrit v0.41.0 en deux fichiers — le noyau au corps INCHANGÉ de la v0.40.1 (l'épreuve mot à mot) + les annexes à l'entrée changelog N=2 ; LA SPÉCIFICATION v0.15.22 (l'annexe B étendue à D288) ; LE LIVRE v1.21 (la référence portée) ; les preuves et la présentation v0.41.0] ; LES TROIS PACKS au depot-zenodo-v0410/ [soumission 419 887 o · présentation 2 387 781 o · complet 117 934 241 o — 4 977 entrées, MANIFESTE-PACKS-v0.41.0.json aux empreintes ; LA CLÔTURE HÉRITÉE 233/233 ; LA MATIÈRE DES TRAVAUX DEPUIS au complet : le système multi-sessions (PROTOCOLE-SESSIONS-Z · TABLEAU-DE-BORD · CHANTIERS · CONSIGNES · SESSIONS · l'instruction de démarrage) + CH-12 P6 (atelier-w37p6conformance) + les kits exe GUI (tests-windows 0-clic v100 · terrain P4 v100/v101)] ; LE SET v0.41.0 AU /livrables PAR LE JETON RELAIS RÉSUMABLE (12/12 md5 VERT ; le set v0.40.1 SUPERSÉDÉ au lot livrables_supersedes_20261210b) ; le LISEZMOI-livrables-v0.41.0.txt au patron.

"""
out = (R / "OU-TROUVER-LES-LIVRABLES.md").read_text(encoding="utf-8")
(R / "OU-TROUVER-LES-LIVRABLES.md").write_text(OU + out, encoding="utf-8")
FAITS.append("OU-TROUVER-LES-LIVRABLES.md : l'entrée v0.41.0 en tête")

# ---------------------------------------------------------------------------
# 4. LE REGISTRE-GROS-FICHIERS — § 1, § 2, § 4
# ---------------------------------------------------------------------------
remplace("REGISTRE-GROS-FICHIERS.md",
         "| TRIADE_complet_v0.40.1.zip | 103 797 090 o (~99 Mo) | /livrables | 2026-12-10 | L'ÉDITION COURANTE — la corrective v0.40.1 [identique au dépôt depot-zenodo-v0401/ ; mintée au DOI 10.5281/zenodo.25039970 ; le set v0.40.0 supersédé au lot livrables_supersedes_20261210] |",
         "| TRIADE_complet_v0.41.0.zip | 117 934 241 o (~113 Mo) | /livrables | 2026-12-10 | L'ÉDITION COURANTE — l'édition N=2 v0.41.0 [identique au dépôt depot-zenodo-v0410/ ; mintée au DOI 10.5281/zenodo.25045491 ; le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; 4 977 entrées] |\n| TRIADE_complet_v0.40.1.zip | 103 797 090 o (~99 Mo) | livrables_supersedes_20261210b | 2026-12-10 | la corrective v0.40.1 — l'histoire supersédée [mintée au DOI 10.5281/zenodo.25039970 ; le set v0.40.0 au lot livrables_supersedes_20261210] |",
         "le registre § 1 (le complet v0.41.0 en tête, la v0.40.1 au lot)")

remplace("REGISTRE-GROS-FICHIERS.md",
         "| TRIADE_presentation_v0401.zip | 3 148 114 o | 2026-12-10 | le pack de présentation v0.40.1 inté au DOI 10.5281/zenodo.25039970] |",
         "| TRIADE_presentation_v0410.zip | 2 387 781 o | 2026-12-10 | le pack de présentation v0.41.0 (l'édition N=2) au /livrables [mintée au DOI 10.5281/zenodo.25045491] |\n| TRIADE_presentation_v0401.zip | 3 148 114 o | 2026-12-10 | le pack de présentation v0.40.1 — l'histoire supersédée au lot livrables_supersedes_20261210b [mintée au DOI 10.5281/zenodo.25039970] |",
         "le registre § 2 (le /livrables)")

remplace("REGISTRE-GROS-FICHIERS.md",
         "## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 10/12/2026 : LE MINTING v0.40.1 VÉCU par S03 à la commande du maître « occupe toi du minting » ; le registre consigné de DEPOTS.jsonl demeure la source)",
         "## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 10/12/2026 à l'après-midi : L'ÉDITION N=2 v0.41.0 MINTÉE par S03 à la commande du maître « go édition suivante CH-03 » ; le registre consigné de DEPOTS.jsonl demeure la source)",
         "le registre § 4 (l'en-tête du minting N=2)")

# ---------------------------------------------------------------------------
# 5. LA FICHE CH-03 — l'état présent + la ligne du journal
# ---------------------------------------------------------------------------
remplace("CHANTIERS/CH-03.md",
         "- **Statut** : EN COURS S03 — LE MINTING DE LA v0.40.1 VÉCU à sa commande (le 10/12) ; l'évaluation externe reçue et traitée (l'Entrée 582) ; le reste : l'édition N=2 — À LA COMMANDE DU MAÎTRE",
         "- **Statut** : EN COURS S03 — L'ÉDITION N=2 v0.41.0 VÉCUE à sa commande « go édition suivante CH-03 » (le 10/12, l'Entrée 583 : la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet ; LE DOI 10.5281/zenodo.25045491) ; LA CLÔTURE AU MAÎTRE (la réplication humaine externe à ses kits — P7 les cibles et les codeurs)",
         "la fiche CH-03 (le statut)")

remplace("CHANTIERS/CH-03.md",
         """## LE JOURNAL DU CHANTIER (append-only — une ligne par battement)""",
         """## LE JOURNAL DU CHANTIER (append-only — une ligne par battement)

- **[583, 10/12/2026, S03]** L'ÉDITION N=2 v0.41.0 VÉCUE à la commande du maître « go édition
  suivante CH-03 » — la proposition de l'évaluation (l'Entrée 582) exécutée : LA DÉCLARATION N=2 ET
  LE κ AUX REGISTRES (Gemini 4 Hydrogen, κ = +0,7971 à n = 52, po/pe, la règle pré-enregistrée
  REMPLIE, D189 REMPLIE, Landis-Koch « substantiel ») ; LES DEUX RÉSIDUS DE LA PORTE CORRIGÉS
  (la note de passage des comptes 538↔639 imprimée au rapport ; le refus VALEUR-FABRIQUÉE
  IMPLÉMENTÉ + 15.848 annoté + les deux contrôles négatifs prouvant le refus) ; LE RESOURCE_TYPE
  HONNÊTE (publication-other, le type de la participation) ; la spécification AVANCÉE à v0.15.22
  (l'annexe B à D288) et le Livre à v1.21 ; LA MATIÈRE DES TRAVAUX DEPUIS au complet (le système
  multi-sessions, CH-12 P6, les kits exe GUI) ; LE MINTING PAR LA VOIE API : le brouillon 25045491
  né du record v0.40.1, LE DOI RÉSERVÉ 10.5281/zenodo.25045491, les trois packs (complet 117 934 241
  o — 4 977 entrées), LE RECOUP 3/3 VERT, PUBLISH 202, LA VÉRIFICATION ANONYME 200, doi.org résolu ;
  le set au /livrables (12/12 md5 VERT), le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ;
  la ligne DEPOTS.jsonl ; l'Entrée 583. RESTE : la réplication humaine externe AU MAÎTRE (P7 les
  cibles et les deux codeurs, les kits à son geste) — la clôture à sa commande.""",
         "la fiche CH-03 (la ligne du journal [583])")

# ---------------------------------------------------------------------------
# 6. CHANTIERS-EN-COURS — la ligne CH-03
# ---------------------------------------------------------------------------
remplace("CHANTIERS-EN-COURS.md",
         "| CH-03 | LE MINTING v0.40.1 + DÉCLARATION N=2 | EN COURS S03 (le minting v0.40.1 VÉCU — PUBLISH 202, le DOI 10.5281/zenodo.25039970 ; l'évaluation externe reçue et traitée à la 582 — les deux résidus de porte nommés) | l'édition N=2 portant LA DÉCLARATION ET LE κ (+ à son avis les deux résidus de porte et le resource_type honnête) (MAÎTRE → session) |",
         "| CH-03 | LE MINTING + LA DÉCLARATION N=2 | EN COURS S03 (L'ÉDITION N=2 v0.41.0 VÉCUE à la commande « go édition suivante CH-03 » — le DOI 10.5281/zenodo.25045491, PUBLISH 202, la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet) | LA RÉPLICATION HUMAINE EXTERNE au maître (P7 — les cibles et les deux codeurs ; les kits à son geste) ; la clôture à sa commande |",
         "CHANTIERS-EN-COURS (la ligne CH-03)")

remplace("CHANTIERS-EN-COURS.md",
         "- **CH-03** : le minting v0.40.1 VÉCU (le DOI 10.5281/zenodo.25039970, les trois packs au depot-zenodo-v0401/, le set au /livrables, le set v0.40.0 supersédé au lot du jour) ; RESTE l'édition N=2 portant LA DÉCLARATION N=2 ET LE κ — À LA COMMANDE DU MAÎTRE. L'évaluation externe du 10/12 (l'Entrée 582) y ajoute À SON AVIS : les deux résidus de la porte des valeurs + le resource_type honnête (la consigne C-20261210-evaluation-v0401 à AU-MAITRE/).",
         "- **CH-03** : L'ÉDITION N=2 v0.41.0 VÉCUE à la commande du maître « go édition suivante CH-03 » (le DOI 10.5281/zenodo.25045491 — la déclaration et le κ aux registres, les deux résidus de porte corrigés [note de passage ; refus implémenté + 15.848 annoté], le resource_type honnête publication-other, la spécification v0.15.22 + le Livre v1.21, la matière des travaux depuis au complet, le set au /livrables 12/12, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; l'Entrée 583). RESTE : la réplication humaine externe AU MAÎTRE (P7 — les cibles et les deux codeurs indépendants ; les kits à son geste) — la clôture à sa commande.",
         "CHANTIERS-EN-COURS (le paragraphe CH-03)")

# ---------------------------------------------------------------------------
# 7. REPRISE_PROJET — le bloc d'état 583 en tête
# ---------------------------------------------------------------------------
ETAT = """*L'ÉTAT PRÉSENT AU 10/12/2026 À L'APRÈS-MIDI (L'Entrée 583 — la session S03 à la commande du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE — la proposition de l'évaluation externe exécutée [LA DÉCLARATION N=2 ET LE κ AUX REGISTRES : Gemini 4 Hydrogen, κ = +0,7971 à n = 52, la règle pré-enregistrée κ ≥ 0,61 REMPLIE, D189 REMPLIE, Landis-Koch « substantiel » ; LES DEUX RÉSIDUS DE LA PORTE CORRIGÉS : la note de passage des comptes 538↔639 imprimée, le refus VALEUR-FABRIQUÉE IMPLÉMENTÉ + 15.848 annoté + les deux contrôles négatifs ; LE RESOURCE_TYPE HONNÊTE publication-other aux deux portes ; la spécification v0.15.22 + le Livre v1.21] ; LE DOI 10.5281/zenodo.25045491 [PUBLISH 202, la vérification anonyme 200, doi.org résolu], les trois packs au depot-zenodo-v0410 [complet 117,9 Mo, 4 977 entrées, la clôture héritée 233/233], le set au /livrables [12/12 md5 VERT], le set v0.40.1 supersédé au lot du jour ; la matière des travaux depuis portée au complet [le système multi-sessions, CH-12 P6, les kits exe GUI]) : **LA SUITE AU MAÎTRE** : la réplication humaine externe (P7 — la sélection des cibles et des deux codeurs indépendants ; les kits à son geste) ; la clôture de CH-03 à sa commande ; le verdict de terrain CH-10 [le kit v101 au /livrables attend son double-clic] ; les autres portes — CH-01 [le geste unique puis LANCER LE v14] · CH-02 [le RV64 fence.i au silicium] · CH-06 [le bundle git au relais complet] · la mesure P5 [≥ 2 machines — le runbook] · le run RL v14 au compute [le verdict TEL QUE L'ARRÊTERA LA MESURE] ; les onze consignes à AU-MAITRE/ en attente de son geste.*

"""
rep = (R / "REPRISE_PROJET.md").read_text(encoding="utf-8")
(R / "REPRISE_PROJET.md").write_text(ETAT + rep, encoding="utf-8")
FAITS.append("REPRISE_PROJET.md : le bloc d'état 583 en tête")

# ---------------------------------------------------------------------------
# 8. LA SYNTHÈSE — la condensée 583 + l'en-tête du présent
# ---------------------------------------------------------------------------
remplace("WORKLOG-SYNTHESE.md",
         "## OÙ EN EST LE PROJET (l'Entrée 582, le 10/12/2026 à la mi-journée)",
         "## OÙ EN EST LE PROJET (l'Entrée 583, le 10/12/2026 à l'après-midi)",
         "la synthèse (l'en-tête du présent)")

remplace("WORKLOG-SYNTHESE.md",
         "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE À SA COMMANDE** (le 10/12 : LE DOI 10.5281/zenodo.25039970, le concept édition à sa dernière publiée v0.40.1 ; le set au /livrables par le relais résumable, le set v0.40.0 supersédé au lot du jour) puis **L'ÉVALUATION EXTERNE DE LA v0.40.1 REÇUE AU LIEN** (l'Entrée 582 : les allégués vérifiés aux pièces — D278 la trace de l'erratum documenté [la correction D281 vit aux deux éditions, l'append-only ne réécrit jamais] ; LA PORTE DES VALEURS les deux résidus nommés [la note de passage des comptes 538↔639 absente du rapport publié ; le refus VALEUR-FABRIQUÉE non implémenté au code — 15.848 le compte de lignes du worklog compté non authentifié (17/18 imprimé) contre le VERT inconditionnel : un compte de lignes, jamais une valeur mesurée] ; l'avis aux six tâches consigné à AU-MAITRE). LA VAGUE 37 À P7 : P1–P6 TOUS CLOS (P6 CH-12 CLOS S04 à l'Entrée 581 — la conformance générative livrée et vérifiée), P7 LE PILOTE EXTERNE AU MAÎTRE. P4 (CH-10) EN COURS S02 [le kit v101 au /livrables — le v100 mort au lancement au poste du maître, la cure v101 livrée, le repli .bat valable]. AU MAÎTRE : l'édition suivante (N=2 et le κ — et à son avis les deux résidus de porte + le resource_type honnête, la fiche CH-03), P7, CH-01 (le geste unique puis LANCER LE v14), CH-02 (les gestes matériels), CH-06 (le bundle git), la mesure P5 (≥ 2 machines), le verdict de terrain CH-10 — les dix consignes à AU-MAITRE/ en attente.",
         "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE** (le 10/12 au matin) puis **L'ÉVALUATION EXTERNE REÇE ET VÉRIFIÉE AUX PIÈCES** (l'Entrée 582 : D278 la trace de l'erratum documenté ; la porte des valeurs les deux résidus nommés [la note de passage des comptes ; le refus VALEUR-FABRIQUÉE non implémenté]) puis **L'ÉDITION N=2 v0.41.0 MINTÉE À LA COMMANDE « go édition suivante CH-03 »** (l'Entrée 583 : LE DOI 10.5281/zenodo.25045491 — la déclaration N=2 et le κ aux registres publiés [Gemini 4 Hydrogen, κ = +0,7971 à n = 52, la règle pré-enregistrée REMPLIE, D189 REMPLIE] ; les deux résidus de porte CORRIGÉS [la note de passage des comptes imprimée ; le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux contrôles négatifs prouvant le refus] ; le resource_type honnête PUBLICATION-OTHER aux deux portes ; la spécification v0.15.22 [l'annexe B à D288] et le Livre v1.21 ; la matière des travaux depuis au complet [le système multi-sessions, CH-12 P6, les kits exe GUI] ; les portes vertes [la génération V1..V7 + L1..L43 ; 44/44 mutations ; la porte des valeurs 655→661 zéro perdue zéro fabriquée] ; le set au /livrables 12/12 md5 VERT, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b). LA VAGUE 37 À P7 : P1–P6 TOUS CLOS, P7 LE PILOTE EXTERNE AU MAÎTRE. P4 (CH-10) EN COURS S02 [le kit v101 au /livrables attend son double-clic]. AU MAÎTRE : la réplication humaine externe (P7 — les cibles et les deux codeurs), la clôture CH-03, CH-01 (le geste unique puis LANCER LE v14), CH-02 (les gestes matériels), CH-06 (le bundle git), la mesure P5 (≥ 2 machines), le verdict de terrain CH-10 — les onze consignes à AU-MAITRE/ en attente.",
         "la synthèse (le présent)")

remplace("WORKLOG-SYNTHESE.md",
         "- **Entrée 582** — 10/12/2026 à la mi-journée, S03 au lien du maître",
         "- **Entrée 583** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE [le brouillon 25045491 né du record v0.40.1, LE DOI RÉSERVÉ 10.5281/zenodo.25045491, les trois packs (complet 117 934 241 o — 4 977 entrées, la clôture héritée 233/233), PUBLISH 202, la vérification anonyme 200 (resource_type other, licence busl-1.1)] — la proposition de l'évaluation exécutée : la déclaration N=2 et le κ aux registres publiés ; les deux résidus de porte corrigés (la note de passage des comptes imprimée ; le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux contrôles négatifs) ; le resource_type honnête publication-other ; la spécification v0.15.22 (l'annexe B à D288) et le Livre v1.21 ; la matière des travaux depuis au complet (le système multi-sessions, CH-12 P6, les kits exe GUI) ; les portes vertes (44/44 mutations ; la porte des valeurs 655→661) ; le set au /livrables (12/12 md5 VERT — le complet 117,9 Mo par la voie résumable), le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; les outils upload_relais.py + move_relais.py nés au bac (la leçon Drive : addParents/removeParents aux PARAMÈTRES DE REQUÊTE) ; l'écart nommé : l'atelier campagne-poste-v100 ne vécut jamais à un complet — au maître.\n- **Entrée 582** — 10/12/2026 à la mi-journée, S03 au lien du maître",
         "la synthèse (la condensée 583)")

print("[registres] les gestes vécus :")
for f in FAITS:
    print("  -", f)
