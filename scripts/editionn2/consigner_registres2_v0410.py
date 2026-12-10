#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""la suite de consigner_registres_v0410.py — les gestes restants (§ 2/§ 4
du registre, la fiche CH-03, CHANTIERS-EN-COURS, REPRISE_PROJET, la
synthèse) ; chaque remplacement EST ANCRÉ."""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
FAITS = []


def remplace(nom_fichier, ancien, nouveau, nom):
    p = R / nom_fichier
    t = p.read_text(encoding="utf-8")
    if ancien not in t:
        raise SystemExit(f"[registres-2] ANCRE INTROUVABLE ({nom}) — {nom_fichier}")
    if t.count(ancien) != 1:
        raise SystemExit(f"[registres-2] ANCRE NON UNIQUE ({nom}) — {nom_fichier}")
    p.write_text(t.replace(ancien, nouveau), encoding="utf-8")
    FAITS.append(f"{nom_fichier} : {nom}")


# ---------------------------------------------------------------------------
# 4 (suite). LE REGISTRE-GROS-FICHIERS — § 2 le /livrables (bloc entier)
# ---------------------------------------------------------------------------
BLOC_ANTAN = """### Le /livrables (les kits et pièces au maître)

| fichier | taille | modifié (UTC) | note |
| --- | --- | --- | --- |
| TRIADE_presentation_v0401.zip | 3 148 114 o | 2026-12-10 | le pack de présentation v0.40.1 inté au D[OI 10.5281/zenodo.25039970] |
| Protocole_TRIADE_v0.15.21_Specification.pdf | 1 006 467 o | 2026-12-10 | la spécification v0.15.21 (pièce de l'édition corrective) |
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.20.pdf | 845 816 o | 2026-12-10 | le Livre du Coffre CF1-CF3 v1.20 (la référence portée à v0.15.21) |
| TRIADE_manuscrit_v0.33.0.pdf | 297 160 o | 2026-11-26 | l'édition v0.33.0 au format pièce |
| TRIADE_manuscrit_noyau_v0.40.1.pdf | 236 089 o | 2026-12-10 | le manuscrit noyau v0.40.1 (le corps INCHANGÉ — l'épreuve mot à mot) |
| TRIADE_annexes_v0.40.1.pdf | 177 634 o | 2026-12-10 | les annexes v0.40.1 (les six résidus corrigés) |
| TRIADE_preuves_et_calculs_v0.40.1.pdf | 145 191 o | 2026-12-10 | les preuves et calculs v0.40.1 (l'écart intégral depuis v0.40.0) |
| TRIADE_kit_geste1_machine_0clic_v100.zip | 210 011 o | 2026-12-06 | LE KIT DU GESTE MACHINE 0 CLIC (l'Entrée 552) : GESTE1-0CLIC.exe + le moteur autonome — les dix paires puis la composition, la chaîne se bâtit seule |
| TRIADE_kit_replication_v1.0.1.zip | 483 883 o | 2026-12-04 | le kit de réplication v1.0.1 (la version corrigée du v1.0.0) |
| TRIADE_kit_replication_N2.zip | 466 651 o | 2026-12-05 | le kit du réplicateur N=2 [195 entrées] |
| TRIADE_train_v1.1.0.zip | 343 598 o | 2026-12-01 | le pack d'entraînement v1.1.0 |
| TRIADE_kit_developpement_v1.4.1.zip | 270 042 o | 2026-12-03 | le kit développeur v1.4.1 |
| *(sous le seuil mais pièces de l'édition v0.40.1 : la soumission 415 293 o · le LISEZMOI 4 356 o · le RAPPORT-VERIFICATION 14 128 o · l'empreinte 897 o ; les v0.40.0 supersédés au lot livrables_supersedes_20261210)* | | | |"""

BLOC_NEUF = """### Le /livrables (les kits et pièces au maître)

| fichier | taille | modifié (UTC) | note |
| --- | --- | --- | --- |
| TRIADE_presentation_v0410.zip | 2 387 781 o | 2026-12-10 | le pack de présentation v0.41.0 (L'ÉDITION N=2) [minté au DOI 10.5281/zenodo.25045491] |
| Protocole_TRIADE_v0.15.22_Specification.pdf | 1 007 613 o | 2026-12-10 | la spécification v0.15.22 (l'annexe B étendue à D288 — l'édition N=2) |
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf | 843 038 o | 2026-12-10 | le Livre du Coffre CF1-CF3 v1.21 (la référence portée à v0.15.22) |
| TRIADE_manuscrit_noyau_v0.41.0.pdf | 236 252 o | 2026-12-10 | le manuscrit noyau v0.41.0 (le corps INCHANGÉ de la v0.40.1 — l'épreuve mot à mot) |
| TRIADE_annexes_v0.41.0.pdf | 180 331 o | 2026-12-10 | les annexes v0.41.0 (l'entrée changelog N=2 append-only) |
| TRIADE_preuves_et_calculs_v0.41.0.pdf | 161 645 o | 2026-12-10 | les preuves et calculs v0.41.0 (l'écart N=2 depuis v0.40.1) |
| TRIADE_manuscrit_v0.33.0.pdf | 297 160 o | 2026-11-26 | l'édition v0.33.0 au format pièce |
| TRIADE_kit_geste1_machine_0clic_v100.zip | 210 011 o | 2026-12-06 | LE KIT DU GESTE MACHINE 0 CLIC (l'Entrée 552) : GESTE1-0CLIC.exe + le moteur autonome — les dix paires puis la composition, la chaîne se bâtit seule |
| TRIADE_kit_replication_v1.0.1.zip | 483 883 o | 2026-12-04 | le kit de réplication v1.0.1 (la version corrigée du v1.0.0) |
| TRIADE_kit_replication_N2.zip | 466 651 o | 2026-12-05 | le kit du réplicateur N=2 [195 entrées] |
| TRIADE_train_v1.1.0.zip | 343 598 o | 2026-12-01 | le pack d'entraînement v1.1.0 |
| TRIADE_kit_developpement_v1.4.1.zip | 270 042 o | 2026-12-03 | le kit développeur v1.4.1 |
| *(sous le seuil mais pièces de l'édition v0.41.0 : la soumission 419 887 o · le LISEZMOI 5 744 o · le RAPPORT-VERIFICATION 17 588 o · l'empreinte 901 o ; les v0.40.1 supersédés au lot livrables_supersedes_20261210b)* | | | |"""

remplace("REGISTRE-GROS-FICHIERS.md", BLOC_ANTAN, BLOC_NEUF,
         "le registre § 2 (le /livrables au bloc — l'édition N=2 en tête, la v0.40.1 au lot)")

remplace("REGISTRE-GROS-FICHIERS.md",
         "## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 10/12/2026 : LE MINTING v0.40.1 VÉCU par S03 à la commande du maître « occupe toi du minting » ; le registre consigné de DEPOTS.jsonl demeure la source)",
         "## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 10/12/2026 à l'après-midi : L'ÉDITION N=2 v0.41.0 MINTÉE par S03 à la commande du maître « go édition suivante CH-03 » ; le registre consigné de DEPOTS.jsonl demeure la source)",
         "le registre § 4 (l'en-tête du minting N=2)")

# ---------------------------------------------------------------------------
# 5. LA FICHE CH-03 — le statut + la ligne du journal
# ---------------------------------------------------------------------------
remplace("CHANTIERS/CH-03.md",
         "- **Statut** : EN COURS S03 — LE MINTING DE LA v0.40.1 VÉCU à sa commande (le 10/12) ; l'évaluation externe reçue et traitée (l'Entrée 582) ; le reste : l'édition N=2 — À LA COMMANDE DU MAÎTRE",
         "- **Statut** : EN COURS S03 — L'ÉDITION N=2 v0.41.0 VÉCUE à sa commande « go édition suivante CH-03 » (le 10/12, l'Entrée 583 : la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet ; LE DOI 10.5281/zenodo.25045491) ; LA CLÔTURE AU MAÎTRE (la réplication humaine externe à ses kits — P7 les cibles et les codeurs)",
         "la fiche CH-03 (le statut)")

remplace("CHANTIERS/CH-03.md",
         "## LE JOURNAL DU CHANTIER (append-only — une ligne par battement)",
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
# 6. CHANTIERS-EN-COURS — la ligne + le paragraphe CH-03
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
# 8. LA SYNTHÈSE — l'en-tête, le présent, la condensée 583
# ---------------------------------------------------------------------------
remplace("WORKLOG-SYNTHESE.md",
         "## OÙ EN EST LE PROJET (l'Entrée 582, le 10/12/2026 à la mi-journée)",
         "## OÙ EN EST LE PROJET (l'Entrée 583, le 10/12/2026 à l'après-midi)",
         "la synthèse (l'en-tête du présent)")

remplace("WORKLOG-SYNTHESE.md",
         "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE À SA COMMANDE** (le 10/12 : LE DOI 10.5281/zenodo.25039970, le concept édition à sa dernière publiée v0.40.1 ; le set au /livrables par le relais résumable, le set v0.40.0 supersédé au lot du jour) puis **L'ÉVALUATION EXTERNE DE LA v0.40.1 REÇUE AU LIEN** (l'Entrée 582 : les allégués vérifiés aux pièces — D278 la trace de l'erratum documenté [la correction D281 vit aux deux éditions, l'append-only ne réécrit jamais] ; LA PORTE DES VALEURS les deux résidus nommés [la note de passage des comptes 538↔639 absente du rapport publié ; le refus VALEUR-FABRIQUÉE non implémenté au code — 15.848 le compte de lignes du worklog compté non authentifié (17/18 imprimé) contre le VERT inconditionnel : un compte de lignes, jamais une valeur mesurée] ; l'avis aux six tâches consigné à AU-MAITRE). LA VAGUE 37 À P7 : P1–P6 TOUS CLOS (P6 CH-12 CLOS S04 à l'Entrée 581 — la conformance générative livrée et vérifiée), P7 LE PILOTE EXTERNE AU MAÎTRE. P4 (CH-10) EN COURS S02 [le kit v101 au /livrables — le v100 mort au lancement au poste du maître, la cure v101 livrée, le repli .bat valable]. AU MAÎTRE : l'édition suivante (N=2 et le κ — et à son avis les deux résidus de porte + le resource_type honnête, la fiche CH-03), P7, CH-01 (le geste unique puis LANCER LE v14), CH-02 (les gestes matériels), CH-06 (le bundle git), la mesure P5 (≥ 2 machines), le verdict de terrain CH-10 — les dix consignes à AU-MAITRE/ en attente.",
         "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE** (le 10/12 au matin) puis **L'ÉVALUATION EXTERNE REÇUE ET VÉRIFIÉE AUX PIÈCES** (l'Entrée 582 : D278 la trace de l'erratum documenté ; la porte des valeurs les deux résidus nommés) puis **L'ÉDITION N=2 v0.41.0 MINTÉE À LA COMMANDE « go édition suivante CH-03 »** (l'Entrée 583 : LE DOI 10.5281/zenodo.25045491 — la déclaration N=2 et le κ aux registres publiés [Gemini 4 Hydrogen, κ = +0,7971 à n = 52, la règle pré-enregistrée REMPLIE, D189 REMPLIE] ; les deux résidus de porte CORRIGÉS [la note de passage des comptes imprimée ; le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux contrôles négatifs] ; le resource_type honnête PUBLICATION-OTHER aux deux portes ; la spécification v0.15.22 [l'annexe B à D288] et le Livre v1.21 ; la matière des travaux depuis au complet [le système multi-sessions, CH-12 P6, les kits exe GUI] ; les portes vertes [la génération V1..V7 + L1..L43 ; 44/44 mutations ; la porte des valeurs 655→661 zéro perdue zéro fabriquée] ; le set au /livrables 12/12 md5 VERT, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b). LA VAGUE 37 À P7 : P1–P6 TOUS CLOS, P7 LE PILOTE EXTERNE AU MAÎTRE. P4 (CH-10) EN COURS S02 [le kit v101 au /livrables attend son double-clic]. AU MAÎTRE : la réplication humaine externe (P7 — les cibles et les deux codeurs), la clôture CH-03, CH-01 (le geste unique puis LANCER LE v14), CH-02 (les gestes matériels), CH-06 (le bundle git), la mesure P5 (≥ 2 machines), le verdict de terrain CH-10 — les onze consignes à AU-MAITRE/ en attente.",
         "la synthèse (le présent)")

remplace("WORKLOG-SYNTHESE.md",
         "- **Entrée 582** — 10/12/2026 à la mi-journée, S03 au lien du maître",
         "- **Entrée 583** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE [le brouillon 25045491 né du record v0.40.1, LE DOI RÉSERVÉ 10.5281/zenodo.25045491, les trois packs (complet 117 934 241 o — 4 977 entrées, la clôture héritée 233/233), PUBLISH 202, la vérification anonyme 200 (resource_type other, licence busl-1.1)] — la proposition de l'évaluation exécutée : la déclaration N=2 et le κ aux registres publiés ; les deux résidus de porte corrigés (la note de passage des comptes imprimée ; le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux contrôles négatifs) ; le resource_type honnête publication-other ; la spécification v0.15.22 (l'annexe B à D288) et le Livre v1.21 ; la matière des travaux depuis au complet (le système multi-sessions, CH-12 P6, les kits exe GUI) ; les portes vertes (44/44 mutations ; la porte des valeurs 655→661) ; le set au /livrables (12/12 md5 VERT — le complet 117,9 Mo par la voie résumable), le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; les outils upload_relais.py + move_relais.py nés au bac (la leçon Drive : addParents/removeParents aux PARAMÈTRES DE REQUÊTE) ; l'écart nommé : l'atelier campagne-poste-v100 ne vécut jamais à un complet — au maître.\n- **Entrée 582** — 10/12/2026 à la mi-journée, S03 au lien du maître",
         "la synthèse (la condensée 583)")

print("[registres-2] les gestes vécus :")
for f in FAITS:
    print("  -", f)
