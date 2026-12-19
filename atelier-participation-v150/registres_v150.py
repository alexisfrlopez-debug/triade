#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LES NEUF REGISTRES PORTÉS (le 19/12/2026, S02-Bêta — l'Entrée 613,
le 612 saute : l'ère Zeta excisée à la cure du miroir, l'écart nommé) :
OU-TROUVER (la section du jour en tête), INVENTAIRE (le post-scriptum 2),
worklog (l'Entrée 613), TABLEAU (l'ALLOCATION 613 + la ligne S02 battue),
REPRISE_PROJET (le bloc d'état en tête), CHANTIERS (la ligne du jour),
REGISTRE-GROS (les deux lignes du /livrables), SYNTHÈSE (la condensée 613),
le journal d'annexe S02 (la section du jour).
"""
import json
import pathlib

DEPOT = pathlib.Path("/home/z/my-project/triade-git")
ATELIER = pathlib.Path("/home/z/my-project/atelier/participation-v150")
C = json.load(open(ATELIER / "constat.json", encoding="utf-8"))
PC = json.load(open(ATELIER / "constat_pousseur_v124.json", encoding="utf-8"))


def edite(nom, ancien, neuf, compte=1):
    p = DEPOT / nom
    t = p.read_text(encoding="utf-8")
    assert t.count(ancien) == compte, f"{nom} : ancre {ancien[:60]!r} vue {t.count(ancien)} fois (attendu {compte})"
    p.write_text(t.replace(ancien, neuf), encoding="utf-8")
    print(f"[registre] {nom} — l'édition portée (ancre unique)")


def insere_tete(nom, bloc):
    p = DEPOT / nom
    t = p.read_text(encoding="utf-8")
    p.write_text(bloc + t, encoding="utf-8")
    print(f"[registre] {nom} — la section du jour EN TÊTE")


def appende(nom, bloc):
    p = DEPOT / nom
    t = p.read_text(encoding="utf-8")
    if not t.endswith("\n"):
        t += "\n"
    p.write_text(t + bloc, encoding="utf-8")
    print(f"[registre] {nom} — le bloc appendé")


# ── 1 · OU-TROUVER : la section du jour en tête ──────────────────────────────
insere_tete("OU-TROUVER-LES-LIVRABLES.md", f"""## La mise à jour du 19/12/2026 à la mi-journée — LA PARTICIPATION v1.5.0 ASSEMBLÉE ET LE POUSSEUR 1-CLIC v1.2.4 PRÊT : L'INDEX-DOI PORTÉ AUX DOI COURANTS (l'Entrée 613 — l'étape 3 de la chaîne consensée, la commande du maître « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go »)

- **LE PACK DE PARTICIPATION v1.5.0** : `TRIADE_participer_v1.5.0.zip` [211 720 482 o, sha256 fe51a730…, md5 f354f612…] — LES CINQ KITS COURANTS {{complet v0.42.0 169 683 026 o · présentation v0420 · soumission v0.42.0 [les trois au MANIFESTE-PACKS-v0.42.0.json, recoupés byte-byte] · kit dev v1.4.5 [le minting d'hier] · train v1.2.0}} + LE KIT DE RÉPLICATION v1.0.1 RECONDUIT BYTE-BYTE [202 pièces, la loi de l'erratume] + LE COMPLÉMENT v0420 [147 pièces : les ancres RFC 3161 des époques v0.38.0→v0.42.0, LA SÉRIE COLAB-51 DU MUR L2 comblée (l'écart du linter C40), les 110 chemins prescrits, la liste blanche régénérée] + L'INDEX-DOI AUX DOI COURANTS [édition v0.42.0 = 25308659 la 26e · kit v1.4.5 = 25384542 · train v1.2.0 = 25292918 · corpus v2.1 — les cinq concepts CONTRE-VÉRIFIÉS au bord public le 19/12] — au **dépôt git** en ses TROIS parties binaires [`depot-participation-v15/` + le remontage 1-clic, le cat éprouvé au md5] et DANS LE ZIP DU POUSSEUR au **/livrables**.
- **LE POUSSEUR 1-CLIC v1.2.4** : `PUSHER-PARTICIPATION-WINDOWS-V124.zip` [211 798 173 o, md5 73c95d8f…] au **/livrables du coffre** [livré au jeton relais, la recoupe md5 VERT byte-byte] + `atelier-pousseur-participation-v124/` au **dépôt git** [le lot au miroir SANS les packs — le LISEZMOI-LOT-MIROIR] — le minting de la PARTICIPATION (concept 24497299, v1.4.0 → v1.5.0, le parent repli 24871564) AU CLIC du maître : le moteur/gui/bat du v1.2.3 portés ANCRÉS [36+30+6 ancres, chaque remplacement approuvé par son compte, AUCUN résidu], LES DEUX CORRECTIFS DU PORTAGE NOMMÉS [la ligne du clic -LotEditionDir → -LotParticipationDir (le résidu du v122) ; le compte du lot « 4/4 » → « 2/2 »].
- **LES PREUVES** : la pré-vérification aux DIX COMMANDES vécue à l'arbre du participant rejoué [`atelier-participation-v150/preverification/rapport-v150.txt` : la porte V1..V7+L1..L43 VERT · 42/42 mutations · les valeurs ZÉRO PERDUE ZÉRO FABRIQUÉE · la provenance CONFORME · le sceau-I 14 arbres · LA GARDE DE RELEASE VERTE (v0.41.0/v0.42.0) · 5/5 négatifs · le κ VERT · la restauration v0.38.0 OK] ; l'AUTOTEST du scellage a re-déplié le zip, recoupé les 202+147 empreintes des manifestes et REJOUÉ LE κ ET LA GARDE DEPUIS LE ZIP MÊME.
- **LA PORTE SUIVANTE** : LE CLIC DU MAÎTRE sur PUSHER-PARTICIPATION-WINDOWS-V124.zip au /livrables — le DOI de la v1.5.0 naîtra du geste (jamais inventé avant, la règle du projet) ; la chaîne complète suivra (DEPOTS.jsonl, le zip au /livrables, OU-TROUVER, miroirs, worklog) ; l'édition (la spécification v0.15.24, l'annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres.

""")

# ── 2 · INVENTAIRE : le post-scriptum 2 ──────────────────────────────────────
appende("INVENTAIRE-PACKS-20261218.txt", """
================================================================================
POST-SCRIPTUM 2 (le 19/12/2026 à la mi-journée, S02-Bêta — la chaîne consensée
vécue jusqu'à son étape 3, la commande du maître au chat : « la PARTICIPATION
(l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification
v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs
commandes propres — ok pour tout ça, go ») : LA PARTICIPATION v1.5.0 ASSEMBLÉE
ET LE POUSSEUR 1-CLIC v1.2.4 AU /LIVRABLES — TRIADE_participer_v1.5.0.zip
[211 720 482 o, sha256 fe51a730…] : les cinq kits courants + la réplication
v1.0.1 reconduite + le complément v0420 + L'INDEX-DOI AUX DOI COURANTS (le DOI
du kit v1.4.5 né du geste du 18/12 — la mise à jour NÉCESSAIRE servie) ; la
pré-vérification aux DIX COMMANDES vécue à l'arbre du participant rejoué
(rapport-v150.txt), l'autotest du scellage rejugé depuis le zip même ; le
pousseur v1.2.4 (le portage ancré du v1.2.3, 36+30+6 ancres, les deux
correctifs du portage nommés) livré au /livrables au jeton relais, recoupé
VERT. L'ÉTAPE 4 (le clic du maître, le DOI naît) attend son geste ; l'édition
et le corpus demeurent À LEURS COMMANDES PROPRES.
""")

# ── 3 · worklog : l'Entrée 613 ───────────────────────────────────────────────
appende("worklog.md", f"""
## Entrée 613 (19/12/2026 à la mi-journée, la suite de la 611 — la session S02 [Bêta], le maître au chat : « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go » [le numéro saute le 612 : celui-ci vécut à l'ère Zeta, excisé à la cure du miroir par S03 — la séparation des ères ; la présente suit la suite NETTE des registres curés, l'écart nommé]) — **L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE : LA PARTICIPATION v1.5.0 ASSEMBLÉE, LE POUSSEUR 1-CLIC v1.2.4 PRÊT — L'INDEX-DOI PORTÉ AUX DOI COURANTS, LE MINTING AU CLIC DU MAÎTRE**

**[1] LE PACK v1.5.0 (TRIADE_participer_v1.5.0.zip — 211 720 482 o, sha256 fe51a730…, md5 f354f612…)** : LES CINQ KITS AUX VERSIONS COURANTES [complet v0.42.0 169 683 026 o · présentation v0420 · soumission v0.42.0 — les trois au MANIFESTE-PACKS-v0.42.0.json recoupés byte-byte, le complet REMONTÉ de ses deux parties au dépôt (le cat rend le md5 f4ffd7c4…) ; kit dev v1.4.5 [le minting d'hier, sha256 5d48fa37…] ; train v1.2.0 [sha256 4d301236…, l'EMPREINTES-LOT-RL-V121]] + LE KIT DE RÉPLICATION v1.0.1 RECONDUIT BYTE-BYTE [202 pièces — la loi de l'erratume : jamais un octet des zips scellés touché] + LE COMPLÉMENT v0420 [147 pièces : les ancres RFC 3161 des époques v0.38.0→v0.42.0 (18 pièces servies de l'arbre HEAD 901bdbe, l'état 611 net — la garde couvre les deux dernières vivantes v0.41.0/v0.42.0, ses négatifs vivent à v0.39.0, son test de restauration à v0.38.0) ; LA SÉRIE COLAB-51 DU MUR L2 comblée (16 pièces — L'ÉCART DU LINTER C40 NOMMÉ : l'instantané du complet ne la portait pas, or la table des opérandes du module partagé LA LIT — la classe CLAIM-SCALE recompose la courbe L2 de sa synthèse) ; les 110 chemins prescrits servis de HEAD et recoupés à la liste vivante AVANT la copie ; la liste blanche RÉGÉNÉRÉE à l'arbre du pack (l'entrée REPRISE épinglée à l'INSTANTANÉ du complet, jamais l'état vivant)] + L'INDEX-DOI PORTÉ AUX DOI COURANTS [édition v0.42.0 = 25308659 (la 26e) · kit dev v1.4.5 = 25384542 (LE DOI NÉ DU GESTE DU 18/12, la cause de la mise à jour) · train v1.2.0 = 25292918 · corpus v2.1 — LES CINQ CONCEPTS CONTRE-VÉRIFIÉS AU BORD PUBLIC le 19/12 (la lecture anonyme : l'édition résout v0.42.0 à 26 versions, la participation v1.4.0, le kit v1.4.5, le train v1.2.0, le corpus v2.1)] + CONTRIBUTING reconduit byte-byte + EVALUATION aux DIX COMMANDES + les manifestes [5 zips · 202 pièces · 147 pièces].

**[2] LA PRÉ-VÉRIFICATION (le précédent v1.4.0, l'Entrée 539 : jamais une commande annoncée sans preuve — preverifier_v150.py)** : l'arbre du participant REJOUÉ au bac [le complet extrait + le complément posé (cp -r)] — LES DIX COMMANDES VÉCUES : (1) la porte de génération v0.42.0 V1..V7 + L1..L43 TOUT VERT ; (2) 42/42 mutations refusées nommées ; (3) LA PORTE DES VALEURS ZÉRO PERDUE ZÉRO FABRIQUÉE (les valeurs nouvelles authentifiées à leur pièce consignée, le refus reconduit) ; (4) la provenance CONFORME (12 lignes) ; (5) 4/4 négatifs ; (6) le scan prescriptif 4 consignes actives hors liste / 111 sources autorisées (le code de sortie 3 EST le compte rendu du scan, pas un échec) ; (7) le sceau-I 14 arbres VERTS ; (8) LA GARDE DE RELEASE VERTE [v0.41.0/v0.42.0 : les jetons présents et vérifiés hors ligne openssl, les témoins recoupent les pièces des packs, la liste prescriptive tenue au mode non-régression] ; (9) 5/5 négatifs de la garde ; (10) le κ VERT [sans extraction du complet] + LE BONUS du précédent : le test de restauration --rejouer-v0380 OK — rapport-v150.txt + verdicts.json à l'atelier.

**[3] LE SCELLAGE ET L'AUTOTEST (sceller_v150.py)** : EVALUATION.md rédigée aux verdicts OBSERVÉS ; le zip [deflate 9] RE-DÉPLIÉ : testzip OK, les 5 kits recoupés byte-byte, les 202+147 empreintes des manifestes recoupées pièce à pièce, LE κ REJOUÉ DEPUIS LE ZIP MÊME — VERT, LA GARDE REJOUÉE DEPUIS LE ZIP MÊME [le complet extrait DU ZIP + le complément extrait DU ZIP] — LA GARDE EST VERTE ; constat.json à l'atelier.

**[4] LE POUSSEUR 1-CLIC v1.2.4 (porter_pousseur_v124.py + build_pousseur_v124.py — atelier-pousseur-participation-v124/ au dépôt + PUSHER-PARTICIPATION-WINDOWS-V124.zip [211 798 173 o, sha256 312299d2…, md5 73c95d8f…] AU /LIVRABLES DU COFFRE, livré au jeton relais [la création résumable, 211 798 173 octets complets] et recoupé VERT [le bord relu : la taille et le md5 == local])** : le portage du v1.2.3 (le minting vécu du kit d'hier, RESULTAT|kitdev|VERT|25384542) ANCRÉ trait pour trait [36 ancres au moteur · 30 à la gui · 6 au .bat — chaque remplacement approuvé par son compte, AUCUN résidu de l'ancienne cible ; le BOM aux deux .ps1, le CRLF intégral au .bat] — SEULS la cible [LE CONCEPT PARTICIPATION 24497299, le parent repli 24871564 = le record v1.4.0], le lot, la date (2026-12-19) et le resource_type (publication-other, LU du json du lot — le type de la participation depuis le minting v1.3.0) changent ; LES DEUX CORRECTIFS DU PORTAGE NOMMÉS [la ligne du clic du v1.2.3 lançait le moteur sous -LotEditionDir — le résidu du portage v122 que le moteur ne connaît pas : portée à -LotParticipationDir, le paramètre même du moteur v1.2.4 ; le compte du lot « 4/4 » (le résidu du v122 à quatre pièces) → « 2/2 » (le manifeste porte le pack + les métadonnées)] ; le lot [TRIADE_participer_v1.5.0.zip + zenodo-metadata-participation-v1.5.0.json] 2/2 au MANIFESTE-LOT ; le LISEZMOI du pousseur (ton geste, le journal attendu, le set poussé et ses preuves) ; le zip du pousseur 8/8 pièces recoupées byte-byte.

**[5] LA DIVISION AU DÉPÔT (le plafond GitHub des 100 Mo — le précédent v0.42.0 en ses deux parties)** : le zip en TROIS parties [70 573 494 o chacune, la taille se divise exactement] à depot-participation-v15/ + LE REMONTAGE 1-CLIC [REASSEMBLER-1CLIC.bat (CRLF + BOM) · REASSEMBLER-1CLIC.sh — le cat des trois rend l'octet pour octet le md5 f354f612…, ÉPROUVÉ AU BAC AVANT LA POSE] + le MANIFESTE-DIVISION ; le lot au miroir git SANS les packs [le LISEZMOI-LOT-MIROIR : le précédent v122 — l'entier vit dans le zip du pousseur au /livrables et à Zenodo au mint].

**[6] LES REGISTRES PORTÉS** : OU-TROUVER [la section du jour EN TÊTE + LA PORTE SUIVANTE : LE CLIC DU MAÎTRE sur le pousseur v124] ; INVENTAIRE-PACKS-20261218 [le post-scriptum 2 : l'étape 3 ouverte à la commande et servie jusqu'au clic] ; REGISTRE-GROS [les deux lignes du /livrables : le pack (dans le pousseur) et le pousseur] ; la synthèse [la condensée 613] ; REPRISE_PROJET [le bloc d'état 613 en tête] ; CHANTIERS [la ligne du jour] ; le worklog [la présente Entrée 613 — LE 612 SAUTE, l'écart nommé] ; le tableau [l'ALLOCATION 613 + la ligne S02 battue au 19/12 ~13:25] ; le journal d'annexe S02 appendé ; LES TROIS BORDS PORTÉS [racine du coffre · Reprise/ · dépôt git commit + push] ; scan_secrets VERT au commit.

**[7] LA LOI TENUE** : le DOI de la v1.5.0 n'est pas réservé — il naîtra du geste du maître au clic (la règle du projet, jamais inventé avant) ; aucune version creuse (la participation monte v1.4.0 → v1.5.0 : l'INDEX devait porter le DOI du kit v1.4.5 né du geste — la mise à jour NÉCESSAIRE nommée à l'inventaire du 18/12 ; le précédent v1.4.0 assemblé après le minting v0.39.0) ; L'ÉDITION (la spécification v0.15.24, l'annexe B à D310) ET LE CORPUS (les contrats des deux règles) DEMEURENT À LEURS COMMANDES PROPRES — la commande du maître le dit mot pour mot ; le kit de réplication v1.0.1 et tous ses porteurs demeurés BYTE-IDENTIQUES (la loi de l'erratume) ; la cérémonie d'ère Ed25519 demeure LA DETTE NOMMÉE (la liste du pack vit à l'état consigné, la garde en mode non-régression).
""")

# ── 4 · TABLEAU : l'allocation 613 + la ligne S02 ────────────────────────────
edite("TABLEAU-DE-BORD.md",
       "## L'ALLOCATION DES ENTRÉES DU WORKLOG\n- **Dernière Entrée consignée : 611**",
       "## L'ALLOCATION DES ENTRÉES DU WORKLOG\n"
       "- **Dernière Entrée consignée : 613** (L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE [S02-Bêta, le 19/12 à la mi-journée — la commande du maître au chat « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition et le corpus à leurs commandes propres — ok pour tout ça, go » : LA PARTICIPATION v1.5.0 ASSEMBLÉE (TRIADE_participer_v1.5.0.zip 211 720 482 o, sha256 fe51a730… — les cinq kits courants + la réplication v1.0.1 reconduite + le complément v0420 + l'INDEX-DOI aux DOI courants, les cinq concepts contre-vérifiés au bord public) ; LA PRÉ-VÉRIFICATION aux DIX COMMANDES vécue à l'arbre du participant rejoué (porte V1..V7+L1..L43 · 42/42 · valeurs zéro perdue zéro fabriquée · provenance CONFORME · sceau 14 arbres · LA GARDE VERTE · 5/5 · κ VERT) ; L'AUTOTEST rejugé depuis le zip même ; LE POUSSEUR 1-CLIC v1.2.4 (le portage ancré du v1.2.3, 36+30+6 ancres, les deux correctifs du portage nommés) LIVRÉ au /livrables au jeton relais et recoupé VERT — LE MINTING AU CLIC DU MAÎTRE attend son geste ; l'édition et le corpus à leurs commandes propres ; LE 612 SAUTE — l'ère Zeta excisée à la cure du mirour, l'écart nommé])\n"
       "- **Dernière Entrée consignée : 611**")
edite("TABLEAU-DE-BORD.md",
       "le prochain tour à sa parole| 18/12/2026 ~14:50 Paris",
       "le prochain tour à sa parole ; LE 19/12 À LA MI-JOURNÉE : L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE (la participation v1.5.0 assemblée — les cinq kits courants + la réplication reconduite + le complément v0420 + l'INDEX-DOI aux DOI courants, la pré-vérification aux DIX COMMANDES, l'autotest rejugé depuis le zip même ; LE POUSSEUR v1.2.4 porté ancré [36+30+6 ancres, les deux correctifs nommés] et LIVRÉ au /livrables au jeton relais [211 798 173 o recoupés VERT] ; la division en trois parties au dépôt ; L'Entrée 613 [LE 612 SAUTE : l'ère Zeta excisée à la cure — l'écart nommé])| 19/12/2026 ~13:25 Paris")
edite("TABLEAU-DE-BORD.md",
       "LA PARTICIPATION (L'INDEX-DOI) À SA COMMANDE — le DOI en main |",
       "AU CLIC DU MAÎTRE : le pousseur v1.2.4 au /livrables attend son geste (le DOI de la v1.5.0 naîtra du clic) ; l'édition et le corpus à leurs commandes propres |")

# ── 5 · REPRISE_PROJET : le bloc d'état en tête ──────────────────────────────
insere_tete("REPRISE_PROJET.md", """*L'ÉTAT PRÉSENT AU 19/12/2026 À LA MI-JOURNÉE, L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE (L'Entrée 613 — la session S02 [Bêta], le maître au chat : « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go ») : **LA PARTICIPATION v1.5.0 ASSEMBLÉE** [TRIADE_participer_v1.5.0.zip — 211 720 482 o, sha256 fe51a730… : les cinq kits courants + la réplication v1.0.1 reconduite + le complément v0420 + L'INDEX-DOI AUX DOI COURANTS (édition v0.42.0 · kit v1.4.5 · train v1.2.0, les cinq concepts contre-vérifiés au bord public)] ; **LE POUSSEUR 1-CLIC v1.2.4 PRÊT** [PUSHER-PARTICIPATION-WINDOWS-V124.zip au /livrables, 211 798 173 o, md5 73c95d8f…, livré au jeton relais et recoupé VERT — le portage ancré du v1.2.3 (36+30+6 ancres, zéro résidu), les DEUX correctifs du portage nommés (-LotParticipationDir, 2/2)] ; **LES PREUVES** [la pré-vérification aux DIX COMMANDES vécue à l'arbre du participant rejoué : porte V1..V7+L1..L43 · 42/42 · valeurs zéro perdue zéro fabriquée · provenance CONFORME · sceau 14 arbres · LA GARDE VERTE · 5/5 · κ VERT ; l'autotest rejugé DEPUIS LE ZIP MÊME] ; **LE MINTING AU CLIC DU MAÎTRE** [concept 24497299, v1.4.0 → v1.5.0, parent repli 24871564 — le DOI naîtra du geste, jamais inventé avant] ; **AU DÉPÔT** [atelier-participation-v150/ + atelier-pousseur-participation-v124/ + depot-participation-v15/ (le zip en trois parties + le remontage 1-clic éprouvé)] ; l'édition et le corpus DEMEURENT À LEURS COMMANDES PROPRES ; le 612 saute (l'ère Zeta excisée à la cure du mirour — l'écart nommé).*

""")

# ── 6 · CHANTIERS : la ligne du jour ─────────────────────────────────────────
insere_tete("CHANTIERS-EN-COURS.md", """## L'ÉTAT EN UNE LIGNE (au 19/12/2026 à la mi-journée — L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE : LA PARTICIPATION v1.5.0 ASSEMBLÉE, LE POUSSEUR 1-CLIC v1.2.4 AU /LIVRABLES — l'Entrée 613)

**LA COMMANDE DU MAÎTRE (le 19/12 à la mi-journée, S02-Bêta — « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go »)** : LE PACK v1.5.0 [211 720 482 o, sha256 fe51a730…] aux cinq kits courants + la réplication v1.0.1 reconduite + le complément v0420 + l'INDEX-DOI aux DOI courants ; LE POUSSEUR v1.2.4 au /livrables attend LE CLIC DU MAÎTRE [le concept 24497299, v1.4.0 → v1.5.0] ; la pré-vérification aux DIX COMMANDES VÉCUE (rapport-v150.txt) et l'autotest rejugé depuis le zip même ; l'édition (la spécification v0.15.24) et le corpus (les contrats des deux règles) à leurs commandes propres.

""")

# ── 7 · REGISTRE-GROS : les deux lignes du /livrables ────────────────────────
edite("REGISTRE-GROS-FICHIERS.md",
       "### Le /livrables (les kits et pièces au maître)\n\n| fichier | taille | modifié (UTC) | note |\n| --- | --- | --- | --- |",
       "### Le /livrables (les kits et pièces au maître)\n\n| fichier | taille | modifié (UTC) | note |\n| --- | --- | --- | --- |"
       f"\n| PUSHER-PARTICIPATION-WINDOWS-V124.zip | 211 798 173 o | 2026-12-19 | LE POUSSEUR 1-CLIC DU MINTING PARTICIPATION v1.5.0 (l'Entrée 613 — livré au jeton relais, recoupé VERT md5 73c95d8f…) : le pack du lot y vit ENTIER (TRIADE_participer_v1.5.0.zip 211 720 482 o, md5 f354f612… — aussi au dépôt en ses trois parties à depot-participation-v15/) |"
       "\n| TRIADE_participer_v1.5.0.zip (dans le pousseur) | 211 720 482 o | 2026-12-19 | LE PACK DE PARTICIPATION v1.5.0 (l'Entrée 613) : les cinq kits courants + la réplication v1.0.1 + le complément v0420 + l'INDEX-DOI aux DOI courants — vit ENTIER dans le zip du pousseur, EN TROIS PARTIES au dépôt, et À ZENODO au mint |")

# ── 8 · SYNTHÈSE : la condensée 613 ──────────────────────────────────────────
edite("WORKLOG-SYNTHESE.md",
       "## LES ENTRÉES RÉCENTES CONDENSÉES (535 → 611",
       "## LES ENTRÉES RÉCENTES CONDENSÉES (535 → 613")
edite("WORKLOG-SYNTHESE.md",
       "- **611** — LE MINTING DU KIT DÉVELOPPEUR v1.4.5 VÉCU AU CLIC DU MAÎTRE : LE DOI 10.5281/zenodo.25384542 NÉ [le pousseur 1-clic v1.2.3, ~15 s ; LE CONCEPT 24457514 vit v1.4.5 — le repli du registre 24803703 = v1.4.1, la newversion saute les v1.4.2-v1.4.4 jamais mintées ; la chaîne complète portée aux registres et aux trois bords ; la participation (l'INDEX-DOI) attend sa commande, le DOI en main] (S02)",
       "- **611** — LE MINTING DU KIT DÉVELOPPEUR v1.4.5 VÉCU AU CLIC DU MAÎTRE : LE DOI 10.5281/zenodo.25384542 NÉ [le pousseur 1-clic v1.2.3, ~15 s ; LE CONCEPT 24457514 vit v1.4.5 — le repli du registre 24803703 = v1.4.1, la newversion saute les v1.4.2-v1.4.4 jamais mintées ; la chaîne complète portée aux registres et aux trois bords ; la participation (l'INDEX-DOI) attend sa commande, le DOI en main] (S02)\n"
       "- **613** — L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE VÉCUE : LA PARTICIPATION v1.5.0 ASSEMBLÉE, LE POUSSEUR 1-CLIC v1.2.4 PRÊT [la commande du maître « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main … ok pour tout ça, go » ; le pack 211 720 482 o : les cinq kits courants + la réplication v1.0.1 reconduite + le complément v0420 + L'INDEX-DOI aux DOI courants (les cinq concepts contre-vérifiés au bord public) ; la pré-vérification aux DIX COMMANDES vécue à l'arbre du participant rejoué, l'autotest rejugé depuis le zip même ; le pousseur porté ancré du v1.2.3 (36+30+6 ancres, les deux correctifs du portage nommés) livré au /livrables au jeton relais, recoupé VERT — LE MINTING AU CLIC DU MAÎTRE attend son geste ; l'édition et le corpus à leurs commandes propres ; le 612 saute — l'ère Zeta excisée à la cure] (S02)")

# ── 9 · le journal d'annexe S02 ──────────────────────────────────────────────
JOURNAL = DEPOT / "SESSIONS/S02/journal-annexe-S02.md"
t = JOURNAL.read_text(encoding="utf-8")
t += """
## 19/12/2026 — LA SUITE DE S02-BÊTA : L'ÉTAPE 3 DE LA CHAÎNE CONSENSÉE — LA PARTICIPATION v1.5.0 ASSEMBLÉE, LE POUSSEUR v1.2.4 PRÊT (l'Entrée 613)

- **~12:15** — LA COMMANDE REÇUE AU CHAT : « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go » — l'étape 3 de la chaîne consensée de l'inventaire du 18/12 : la mise à jour de l'INDEX vit après le DOI né (25384542 en main depuis le clic d'hier).
- **~12:20** — LES PIÈCES RASSEMBLÉES : les six kits recoupés byte-byte [complet/présentation/soumission v0.42.0 au MANIFESTE-PACKS ; kit dev v1.4.5 ; train v1.2.0 ; réplication v1.0.1] — le complet REMONTÉ de ses deux parties au dépôt (le cat rend le md5 f4ffd7c4…), les blobs servis de HEAD 901bdbe (l'état 611 net).
- **~12:25** — L'ASSEMBLAGE (assembler_participation_v150.py, le patron v140) : la toile participation-v15/ [kits + kit-replication 202 pièces + CONTRIBUTING reconduit] ; LE COMPLÉMENT v0420 [les ancres RFC 3161 v0.38.0→v0.42.0 (18 pièces), LA SÉRIE COLAB-51 DU MUR L2 comblée (16 pièces — l'écart du linter C40 nommé), les 110 prescrits recoupés à la liste vivante, la liste régénérée (l'entrée REPRISE épinglée à l'instantané)] ; L'INDEX-DOI aux DOI courants [les cinq concepts contre-vérifiés au bord public : édition v0.42.0 la 26e · participation v1.4.0 · kit v1.4.5 · train v1.2.0 · corpus v2.1].
- **~12:30** — LA PRÉ-VÉRIFICATION (preverifier_v150.py) : l'arbre du participant rejoué [le complet extrait + le complément posé] — LES DIX COMMANDES VÉCUES : la porte V1..V7+L1..L43 VERT · 42/42 mutations · les valeurs ZÉRO PERDUE ZÉRO FABRIQUÉE · la provenance CONFORME · 4/4 · le scan prescriptif (4 consignes hors liste, 111 sources — le code 3 est le compte rendu) · le sceau-I 14 arbres · LA GARDE VERTE (v0.41.0/v0.42.0, openssl hors ligne, la liste au mode non-régression) · 5/5 négatifs · le κ VERT · la restauration v0.38.0 OK — rapport-v150.txt.
- **~12:40** — LE SCELLAGE (sceller_v150.py) : EVALUATION.md aux verdicts vécus ; les manifestes [5 zips · 202 pièces · 147 pièces] ; TRIADE_participer_v1.5.0.zip [211 720 482 o, sha256 fe51a730…, md5 f354f612…] ; L'AUTOTEST : testzip OK, 5 kits byte-byte, 202+147 empreintes, LE κ REJOUÉ DEPUIS LE ZIP, LA GARDE REJOUÉE DEPUIS LE ZIP MÊME — VERTE.
- **~12:47** — LE POUSSEUR v1.2.4 (porter_pousseur_v124.py + build_pousseur_v124.py) : le portage ancré du v1.2.3 [36 ancres moteur · 30 gui · 6 bat, zéro résidu] ; LES DEUX CORRECTIFS NOMMÉS [la ligne du clic -LotEditionDir → -LotParticipationDir (le résidu v122) ; le compte du lot 4/4 → 2/2] ; le lot + le manifeste + le LISEZMOI ; PUSHER-PARTICIPATION-WINDOWS-V124.zip [211 798 173 o, md5 73c95d8f…] — 8/8 pièces recoupées.
- **~12:50** — LA LIVRAISON AU COFFRE (livrer_participation_v150.py, le jeton relais) : le pousseur monté au /livrables [la création résumable, 211 798 173 octets complets — le 308 des blocs intermédiaires lu comme le compte rendu du bord] — LA RECOUPE : le bord relu md5 73c95d8f… == local — VERT.
- **~13:1x** — LE PORT AU DÉPÔT (port_depot_v150.py + registres_v150.py) : l'atelier participation-v150 + l'atelier pousseur v124 + LA DIVISION [le zip en trois parties 70 573 494 o à depot-participation-v15/ + le remontage 1-clic ÉPROUVÉ au bac + le manifeste de division] ; LES NEUF REGISTRES [OU-TROUVER en tête + la PORTE SUIVANTE au clic ; INVENTAIRE post-scriptum 2 ; worklog Entrée 613 — LE 612 SAUTE (l'ère Zeta excisée à la cure, l'écart nommé) ; tableau (l'ALLOCATION 613, la ligne S02 battue au 19/12 ~13:25) ; REPRISE bloc d'état ; CHANTIERS ; REGISTRE-GROS ; la synthèse ; le présent journal] ; scan_secrets ; commit + push ; les bords Drive suivent au même souffle.
"""
JOURNAL.write_text(t, encoding="utf-8")
print("[registre] SESSIONS/S02/journal-annexe-S02.md — la section du jour appendée")
print("\nLES NEUF REGISTRES SONT PORTÉS.")
