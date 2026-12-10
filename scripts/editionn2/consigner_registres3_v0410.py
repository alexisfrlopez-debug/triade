#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA CURE DE L'ÉCRITURE au § 2 du REGISTRE-GROS-FICHIERS — LA LEÇON
NOMMÉE : la couche d'affichage du bac AVALE « [ » suivi d'une lettre (le
« [minté au DOI » affiché « inté au DOI ») — les ancres dactylographiées
depuis l'affichage sont FAUSSES aux octets ; la présente opère par
PRÉFIXES DE LIGNE (l'ancre sûre : le nom du fichier en tête de ligne),
jamais par le texte affiché. Les autres gestes restants (§ 4, la fiche
CH-03, CHANTIERS, REPRISE, la synthèse) suivent — chacun ANCRÉ."""
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[2]
FAITS = []
ÉCHECS = []


def remplace(nom_fichier, ancien, nouveau, nom):
    p = R / nom_fichier
    t = p.read_text(encoding="utf-8")
    if ancien not in t or t.count(ancien) != 1:
        ÉCHECS.append(f"{nom_fichier} : {nom} — ANCRE INTROUVABLE/NON UNIQUE")
        return False
    p.write_text(t.replace(ancien, nouveau), encoding="utf-8")
    FAITS.append(f"{nom_fichier} : {nom}")
    return True


# ---------------------------------------------------------------------------
# (§ 2) LE /livrables — la chirurgie par préfixes de ligne (les octets sûrs)
# ---------------------------------------------------------------------------
p = R / "REGISTRE-GROS-FICHIERS.md"
t = p.read_text(encoding="utf-8")
start = t.find("### Le /livrables")
end = t.find("### Le miroir TRIADE-sauvegarde-git/")
assert start > 0 and end > start, "[registres-3] la section introuvable"
bloc = t[start:end]

LIGNES_NOUVELLES = {
    # préfixe de ligne (octets sûrs) -> ligne neuve intégrale
    "| TRIADE_presentation_v0401.zip":
        "| TRIADE_presentation_v0410.zip | 2 387 781 o | 2026-12-10 | le pack de présentation v0.41.0 "
        "(L'ÉDITION N=2) [minté au DOI 10.5281/zenodo.25045491] |",
    "| Protocole_TRIADE_v0.15.21_Specification.pdf":
        "| Protocole_TRIADE_v0.15.22_Specification.pdf | 1 007 613 o | 2026-12-10 | la spécification "
        "v0.15.22 (l'annexe B étendue à D288 — l'édition N=2) |",
    "| Livre_du_Coffre_TRIADE_CF1-CF3_v1.20.pdf":
        "| Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf | 843 038 o | 2026-12-10 | le Livre du Coffre "
        "CF1-CF3 v1.21 (la référence portée à v0.15.22) |",
    "| TRIADE_manuscrit_noyau_v0.40.1.pdf":
        "| TRIADE_manuscrit_noyau_v0.41.0.pdf | 236 252 o | 2026-12-10 | le manuscrit noyau v0.41.0 "
        "(le corps INCHANGÉ de la v0.40.1 — l'épreuve mot à mot) |",
    "| TRIADE_annexes_v0.40.1.pdf":
        "| TRIADE_annexes_v0.41.0.pdf | 180 331 o | 2026-12-10 | les annexes v0.41.0 (l'entrée "
        "changelog N=2 append-only) |",
    "| TRIADE_preuves_et_calculs_v0.40.1.pdf":
        "| TRIADE_preuves_et_calculs_v0.41.0.pdf | 161 645 o | 2026-12-10 | les preuves et calculs "
        "v0.41.0 (l'écart N=2 depuis v0.40.1) |",
}
lignes = bloc.split("\n")
compte = 0
for i, ligne in enumerate(lignes):
    for prefixe, neuve in LIGNES_NOUVELLES.items():
        if ligne.startswith(prefixe):
            lignes[i] = neuve
            compte += 1
            break
    if ligne.startswith("| *(sous le seuil"):
        # la note du seuil : les pièces de l'édition courante au v0.41.0 + le lot b
        lignes[i] = ("| *(sous le seuil mais pièces de l'édition v0.41.0 : la soumission 419 887 o · "
                     "le LISEZMOI 5 744 o · le RAPPORT-VERIFICATION 17 588 o · l'empreinte 901 o ; "
                     "les v0.40.1 supersédés au lot livrables_supersedes_20261210b)* | | | |")
        compte += 1
assert compte == 7, f"[registres-3] {compte}/7 lignes touchées — vérifie les préfixes"
t = t[:start] + "\n".join(lignes) + t[end:]
p.write_text(t, encoding="utf-8")
FAITS.append("REGISTRE-GROS-FICHIERS.md : le § 2 (le /livrables — 7 lignes par préfixes, la couche d'affichage contournée)")

# ---------------------------------------------------------------------------
# (§ 4) l'en-tête du minting N=2
# ---------------------------------------------------------------------------
m = re.search(r"^## 4\. ZENODO — LES DÉPÔTS PUBLIÉS.*$", t, re.M)
if m:
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"^## 4\. ZENODO — LES DÉPÔTS PUBLIÉS.*$",
               "## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 10/12/2026 à l'après-midi : L'ÉDITION N=2 "
               "v0.41.0 MINTÉE par S03 à la commande du maître « go édition suivante CH-03 » ; "
               "le registre consigné de DEPOTS.jsonl demeure la source)",
               t, count=1, flags=re.M)
    p.write_text(t, encoding="utf-8")
    FAITS.append("REGISTRE-GROS-FICHIERS.md : le § 4 (l'en-tête au minting N=2)")
else:
    ÉCHECS.append("REGISTRE-GROS-FICHIERS.md : § 4 introuvable")

# ---------------------------------------------------------------------------
# (5) LA FICHE CH-03 — le statut + la ligne du journal (par préfixes)
# ---------------------------------------------------------------------------
p = R / "CHANTIERS" / "CH-03.md"
t = p.read_text(encoding="utf-8")
m = re.search(r"^- \*\*Statut\*\* : .*$", t, re.M)
if m:
    t = re.sub(r"^- \*\*Statut\*\* : .*$",
               "- **Statut** : EN COURS S03 — L'ÉDITION N=2 v0.41.0 VÉCUE à sa commande "
               "« go édition suivante CH-03 » (le 10/12, l'Entrée 583 : la déclaration et le κ aux "
               "registres, les deux résidus de porte corrigés, le resource_type honnête, la matière "
               "des travaux au complet ; LE DOI 10.5281/zenodo.25045491) ; LA CLÔTURE AU MAÎTRE "
               "(la réplication humaine externe à ses kits — P7 les cibles et les codeurs)",
               t, count=1, flags=re.M)
    p.write_text(t, encoding="utf-8")
    FAITS.append("CHANTIERS/CH-03.md : le statut (l'édition N=2 vécue)")
else:
    ÉCHECS.append("CHANTIERS/CH-03.md : le statut introuvable")

LIGNE_583 = """- **[583, 10/12/2026, S03]** L'ÉDITION N=2 v0.41.0 VÉCUE à la commande du maître « go édition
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
  cibles et les deux codeurs, les kits à son geste) — la clôture à sa commande.

"""
anc = "## LE JOURNAL DU CHANTIER (append-only — une ligne par battement)"
if anc in t:
    p.write_text(t.replace(anc, anc + "\n" + LIGNE_583.rstrip("\n") + "\n", 1), encoding="utf-8")
    FAITS.append("CHANTIERS/CH-03.md : la ligne du journal [583]")
else:
    ÉCHECS.append("CHANTIERS/CH-03.md : l'en-tête du journal introuvable")

# ---------------------------------------------------------------------------
# (6) CHANTIERS-EN-COURS — la ligne + le paragraphe CH-03 (par préfixes)
# ---------------------------------------------------------------------------
p = R / "CHANTIERS-EN-COURS.md"
t = p.read_text(encoding="utf-8")
t2 = re.sub(r"^\| CH-03 \|.*$",
            "| CH-03 | LE MINTING + LA DÉCLARATION N=2 | EN COURS S03 (L'ÉDITION N=2 v0.41.0 VÉCUE "
            "à la commande « go édition suivante CH-03 » — le DOI 10.5281/zenodo.25045491, PUBLISH 202, "
            "la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type "
            "honnête, la matière des travaux au complet) | LA RÉPLICATION HUMAINE EXTERNE au maître "
            "(P7 — les cibles et les deux codeurs ; les kits à son geste) ; la clôture à sa commande |",
            t, count=1, flags=re.M)
if t2 != t:
    p.write_text(t2, encoding="utf-8")
    FAITS.append("CHANTIERS-EN-COURS.md : la ligne CH-03")
else:
    ÉCHECS.append("CHANTIERS-EN-COURS.md : la ligne CH-03 introuvable")
t = t2
t2 = re.sub(r"^- \*\*CH-03\*\* : .*$",
            "- **CH-03** : L'ÉDITION N=2 v0.41.0 VÉCUE à la commande du maître « go édition suivante "
            "CH-03 » (le DOI 10.5281/zenodo.25045491 — la déclaration et le κ aux registres, les deux "
            "résidus de porte corrigés [note de passage ; refus implémenté + 15.848 annoté], le "
            "resource_type honnête publication-other, la spécification v0.15.22 + le Livre v1.21, la "
            "matière des travaux depuis au complet, le set au /livrables 12/12, le set v0.40.1 "
            "supersédé au lot livrables_supersedes_20261210b ; l'Entrée 583). RESTE : la réplication "
            "humaine externe AU MAÎTRE (P7 — les cibles et les deux codeurs indépendants ; les kits "
            "à son geste) — la clôture à sa commande.",
            t, count=1, flags=re.M)
if t2 != t:
    p.write_text(t2, encoding="utf-8")
    FAITS.append("CHANTIERS-EN-COURS.md : le paragraphe CH-03")
else:
    ÉCHECS.append("CHANTIERS-EN-COURS.md : le paragraphe CH-03 introuvable")

# ---------------------------------------------------------------------------
# (7) REPRISE_PROJET — le bloc d'état 583 en tête
# ---------------------------------------------------------------------------
ETAT = ("*L'ÉTAT PRÉSENT AU 10/12/2026 À L'APRÈS-MIDI (L'Entrée 583 — la session S03 à la commande "
        "du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE — la proposition de "
        "l'évaluation externe exécutée [LA DÉCLARATION N=2 ET LE κ AUX REGISTRES : Gemini 4 Hydrogen, "
        "κ = +0,7971 à n = 52, la règle pré-enregistrée κ ≥ 0,61 REMPLIE, D189 REMPLIE, Landis-Koch "
        "« substantiel » ; LES DEUX RÉSIDUS DE LA PORTE CORRIGÉS : la note de passage des comptes "
        "538↔639 imprimée, le refus VALEUR-FABRIQUÉE IMPLÉMENTÉ + 15.848 annoté + les deux contrôles "
        "négatifs ; LE RESOURCE_TYPE HONNÊTE publication-other aux deux portes ; la spécification "
        "v0.15.22 + le Livre v1.21] ; LE DOI 10.5281/zenodo.25045491 [PUBLISH 202, la vérification "
        "anonyme 200, doi.org résolu], les trois packs au depot-zenodo-v0410 [complet 117,9 Mo, "
        "4 977 entrées, la clôture héritée 233/233], le set au /livrables [12/12 md5 VERT], le set "
        "v0.40.1 supersédé au lot du jour ; la matière des travaux depuis portée au complet [le "
        "système multi-sessions, CH-12 P6, les kits exe GUI]) : **LA SUITE AU MAÎTRE** : la "
        "réplication humaine externe (P7 — la sélection des cibles et des deux codeurs indépendants ; "
        "les kits à son geste) ; la clôture de CH-03 à sa commande ; le verdict de terrain CH-10 [le "
        "kit v101 au /livrables attend son double-clic] ; les autres portes — CH-01 [le geste unique "
        "puis LANCER LE v14] · CH-02 [le RV64 fence.i au silicium] · CH-06 [le bundle git au relais "
        "complet] · la mesure P5 [≥ 2 machines — le runbook] · le run RL v14 au compute [le verdict "
        "TEL QUE L'ARRÊTERA LA MESURE] ; les onze consignes à AU-MAITRE/ en attente de son geste.*\n\n")
p = R / "REPRISE_PROJET.md"
t = p.read_text(encoding="utf-8")
p.write_text(ETAT + t, encoding="utf-8")
FAITS.append("REPRISE_PROJET.md : le bloc d'état 583 en tête")

# ---------------------------------------------------------------------------
# (8) LA SYNTHÈSE — l'en-tête + le présent + la condensée 583
# ---------------------------------------------------------------------------
p = R / "WORKLOG-SYNTHESE.md"
t = p.read_text(encoding="utf-8")
t2 = re.sub(r"^## OÙ EN EST LE PROJET \(.*$",
            "## OÙ EN EST LE PROJET (l'Entrée 583, le 10/12/2026 à l'après-midi)",
            t, count=1, flags=re.M)
if t2 != t:
    FAITS.append("WORKLOG-SYNTHESE.md : l'en-tête du présent")
p.write_text(t2, encoding="utf-8")
t = t2

t2 = re.sub(r"^L'ère multi-sessions vit ses gestes.*$",
            "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE** "
            "(le 10/12 au matin) puis **L'ÉVALUATION EXTERNE REÇUE ET VÉRIFIÉE AUX PIÈCES** (l'Entrée "
            "582 : D278 la trace de l'erratum documenté ; la porte des valeurs les deux résidus "
            "nommés) puis **L'ÉDITION N=2 v0.41.0 MINTÉE À LA COMMANDE « go édition suivante CH-03 »** "
            "(l'Entrée 583 : LE DOI 10.5281/zenodo.25045491 — la déclaration N=2 et le κ aux registres "
            "publiés [Gemini 4 Hydrogen, κ = +0,7971 à n = 52, la règle pré-enregistrée REMPLIE, D189 "
            "REMPLIE] ; les deux résidus de porte CORRIGÉS [la note de passage des comptes imprimée ; "
            "le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux contrôles négatifs] ; le "
            "resource_type honnête PUBLICATION-OTHER aux deux portes ; la spécification v0.15.22 "
            "[l'annexe B à D288] et le Livre v1.21 ; la matière des travaux depuis au complet [le "
            "système multi-sessions, CH-12 P6, les kits exe GUI] ; les portes vertes [la génération "
            "V1..V7 + L1..L43 ; 44/44 mutations ; la porte des valeurs 655→661 zéro perdue zéro "
            "fabriquée] ; le set au /livrables 12/12 md5 VERT, le set v0.40.1 supersédé au lot "
            "livrables_supersedes_20261210b). LA VAGUE 37 À P7 : P1–P6 TOUS CLOS, P7 LE PILOTE "
            "EXTERNE AU MAÎTRE. P4 (CH-10) EN COURS S02 [le kit v101 au /livrables attend son "
            "double-clic]. AU MAÎTRE : la réplication humaine externe (P7 — les cibles et les deux "
            "codeurs), la clôture CH-03, CH-01 (le geste unique puis LANCER LE v14), CH-02 (les "
            "gestes matériels), CH-06 (le bundle git), la mesure P5 (≥ 2 machines), le verdict de "
            "terrain CH-10 — les onze consignes à AU-MAITRE/ en attente.",
            t, count=1, flags=re.M)
if t2 != t:
    FAITS.append("WORKLOG-SYNTHESE.md : le présent (l'édition N=2 mintée)")
p.write_text(t2, encoding="utf-8")
t = t2

CONDENSÉE_583 = ("- **Entrée 583** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go "
                 "édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE [le brouillon 25045491 né "
                 "du record v0.40.1, LE DOI RÉSERVÉ 10.5281/zenodo.25045491, les trois packs "
                 "(complet 117 934 241 o — 4 977 entrées, la clôture héritée 233/233), PUBLISH 202, "
                 "la vérification anonyme 200 (resource_type other, licence busl-1.1)] — la "
                 "proposition de l'évaluation exécutée : la déclaration N=2 et le κ aux registres "
                 "publiés ; les deux résidus de porte corrigés (la note de passage des comptes "
                 "imprimée ; le refus VALEUR-FABRIQUÉE implémenté + 15.848 annoté + les deux "
                 "contrôles négatifs) ; le resource_type honnête publication-other ; la "
                 "spécification v0.15.22 (l'annexe B à D288) et le Livre v1.21 ; la matière des "
                 "travaux depuis au complet (le système multi-sessions, CH-12 P6, les kits exe "
                 "GUI) ; les portes vertes (44/44 mutations ; la porte des valeurs 655→661) ; le "
                 "set au /livrables (12/12 md5 VERT — le complet 117,9 Mo par la voie résumable), "
                 "le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; les outils "
                 "upload_relais.py + move_relais.py nés au bac (la leçon Drive : "
                 "addParents/removeParents aux PARAMÈTRES DE REQUÊTE) ; l'écart nommé : l'atelier "
                 "campagne-poste-v100 ne vécut jamais à un complet — au maître.")
m = re.search(r"^- \*\*Entrée 582\*\* .*$", t, re.M)
if m:
    lignes = t.split("\n")
    for i, l in enumerate(lignes):
        if l.startswith("- **Entrée 582**"):
            lignes.insert(i, CONDENSÉE_583)
            break
    p.write_text("\n".join(lignes), encoding="utf-8")
    FAITS.append("WORKLOG-SYNTHESE.md : la condensée 583 en tête de l'index")
else:
    ÉCHECS.append("WORKLOG-SYNTHESE.md : la ligne 582 introuvable pour l'insertion")

print("[registres-3] les gestes vécus :")
for f in FAITS:
    print("  -", f)
if ÉCHECS:
    print("[registres-3] LES ÉCHECS :")
    for e in ÉCHECS:
        print("  -", e)
    raise SystemExit(2)
