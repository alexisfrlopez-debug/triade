#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA CONSIGNE DE L'ENTRÉE 478 (le relevé des kits Zenodo à la
commande du maître + le correctif de concept AVANT tout geste de minting).
Écrit l'Entrée 478 au worklog du dépôt, porte le bloc d'état au REPRISE, et
met les copies du coffre au bac à l'état du dépôt (l'Entrée 477 manquait aux
copies du bac — la présente la porte). AUCUN chiffre inventé : tout vient des
recoupes du bord public et des empreintes recalculées."""
import pathlib

REPO = pathlib.Path("/home/z/my-project/work/triade-repo")
COFFRE = pathlib.Path("/home/z/my-project/coffre")

ENTREE = """
### Entrée 478 — LE RELEVÉ DES KITS ZENODO À LA COMMANDE DU MAÎTRE (« est-ce que les autres kits zenodo (train, corpus, developpeur, participation etc ...) ont besoin d'être mis à jour ? ») : LES CINQ CONCEPTS RELEVÉS AU BORD PUBLIC PAR LA VOIE DU RELAIS, LE VERDICT PAR KIT SUR PIÈCES — ET L'ERREUR DE CONCEPT DU LISEZMOI-MINTING-v11 TROUVÉE AU RECOUP ET CORRIGÉE AVANT TOUT GESTE

- **LE RELEVÉ AU BORD PUBLIC (la voie du relais fetch — l'IP du bac demeurant frappée au 403 IP, re-mesurée le 01/12 : le relais résout zenodo.org et rend le JSON des records)** : le protocole **10.5281/zenodo.24367343 → v0.31.0** (record 24545339, le 26/11) ; le kit développeur **10.5281/zenodo.24457514 → v1.3.0** (record 24499840, le 24/11) ; le corpus **10.5281/zenodo.24457524 → v2.1** (record 24479882, le 23/11, neuf fichiers) ; le train **10.5281/zenodo.24495491 → v1.0.0** (record 24495492, le 24/11 — le champ conceptdoi du record recoupé) ; la participation **10.5281/zenodo.24497299 → v1.2.0** (record 24545356, le 26/11). Aucune des éditions v0.32.0/v0.33.0/v0.33.1/v0.34.0 ni la v1.1.0 du train n'est mintée — confirmé au bord.
- **L'ERREUR TROUVÉE AU RECOUP DU LISEZMOI-MINTING-v11 (posé à l'Entrée 476)** : sa première rédaction ouvrait le geste au CONCEPT DU CORPUS (10.5281/zenodo.24457524) pour le pack d'entraînement — or le CONCEPT TRIADE-TRAIN est **10.5281/zenodo.24495491** (le record v1.0.0 = 24495492 ; le relevé de l'Entrée 429 avait déjà corrigé cette confusion UNE fois pour l'INDEX-DOI de la participation — la même confusion revint à la rédaction du 30/11 au soir). Le geste suivi eût attaché le pack d'entraînement au concept du corpus. **CORRIGÉ AVANT TOUT GESTE, DANS TOUTES LES COPIES, L'ERREUR NOMMÉE DANS CHAQUE PIÈCE** : le LISEZMOI-MINTING-v11 (l'atelier au bac, la livraison download, la copie du dépôt) ; les métadonnées v1.1.0 (le champ record_concept corrigé + la note) ; le LISEZMOI-MINTING-v0340 (le dépôt + la livraison — la ligne « la montée TRIADE-TRAIN v1.1.0 (concept…) ») ; le LISEZMOI-PUSHER du lot v0340 — **LE LOT POUSSEUR RECONSTRUIT** : les HUIT autres pièces reprises byte-byte (les trois packs aux empreintes du MANIFESTE-PACKS-v0.34.0.json vérifiées au dézippage : 298 215 · 2 253 521 · 52 830 338 o), le LISEZMOI seul changé — le sha256 neuf du lot 4f4537018e3c82af3f15cd19fa3eb6f6c17e00f211aa20a08e46048822cca6df (54 978 200 o).
- **LE VERDICT PAR KIT (la réponse rendue au maître)** : **PROTOCOLE — OUI** : l'édition v0.34.0 est générée (l'Entrée 477), le minting attend le geste au poste du maître (le pousseur un-clic reconstruit ou la voie du navigateur du LISEZMOI-MINTING-v0340). **TRAIN — OUI** : la v1.1.0 est assemblée et recoupée (l'Entrée 476 : le zip 343 598 o, sha256 7b163216…, les 13 pièces du MANIFESTE vérifiées), les métadonnées prêtes — le minting à SA commande propre, AU CONCEPT CORRIGÉ. **CORPUS — NON** : v2.1 demeure LE corpus, recoupé au bord public pièce à pièce (train/dev/test/dpo-paires + RECETTES aux md5 ÉGAUX byte-byte ; le MANIFESTE du record COHÉRENT — les sha256 qu'il grave == les octets publiés, le marqueur permissif «\\r\\n» 2 o et la sonde 590 o résolus à l'octet) ; l'« écart » constaté d'abord au miroir du bac n'est QUE LF/CRLF (quatre fichiers de métadonnées du miroir local — MANIFESTE, DATASET-CARD, sonde, permissif — jamais le record publié) ; aucun travail depuis le 23/11 ne change le corpus (la doctrine : aucune version creuse). **KIT DÉVELOPPEUR — NON** : v1.3.0 : l'exemplaire du dépôt == le record publié (md5 7048397a… recoupé à l'instant, 231 588 o) ; l'apport des vagues 27-29, de la campagne Colab et des entraînements vit dans le complet v0.34.0 et le TRAIN v1.1.0, non dans le kit. **PARTICIPATION — PAS ENCORE** : la v1.2.0 publiée porte les packs v0.31.0 ; la **v1.3.0** (les packs v0.34.0 + le TRAIN v1.1.0 + l'INDEX-DOI aux cinq concepts — le train au 24495491 corrigé) s'assemble APRÈS les deux mintings, à la commande du maître — jamais une version creuse.
- **LA SYNCHRO** : la présente Entrée + le bloc d'état du REPRISE (l'Entrée 477 portée AUX COPIES DU BAC au passage — elles demeuraient à l'état 476) ; le push GitHub main (le LISEZMOI corrigé et les métadonnées au dossier du pack, le LISEZMOI-MINTING-v0340, le LISEZMOI-PUSHER du lot, les registres, les scripts de la session) ; le miroir Drive (les registres racine + les copies du TRIADE-sauvegarde-git + le dossier du pack aux pièces corrigées).
- **SUITE** : LES DEUX GESTES DU MAÎTRE AU POSTE (la chaîne v0.34.0 — le pousseur ou le navigateur ; le TRAIN v1.1.0 — le LISEZMOI corrigé), PUIS la participation v1.3.0 à la commande, et la chaîne complète du retour au bac après minting (DEPOTS.jsonl, les livrables, les supersédés, les miroirs).
(01/12/2026, la session du relevé des kits à la question du maître — les cinq concepts recoupés au bord public par la voie du relais, l'erreur de concept trouvée au recoup et corrigée avant tout geste de minting)
"""

BLOC_ETAT = """
**L'ÉTAT PRÉSENT AU 01/12/2026 AU SOIR (l'Entrée 478 — LE RELEVÉ DES KITS ZENODO ET LE CORRECTIF DE CONCEPT AVANT MINTING)** : la commande du maître « est-ce que les autres kits zenodo (train, corpus, developpeur, participation etc ...) ont besoin d'être mis à jour ? » — **LES CINQ CONCEPTS recoupés au bord public par la voie du relais** (le bac frappé au 403 IP, re-mesuré le 01/12) : protocole 24367343 → v0.31.0 (24545339) · kit développeur 24457514 → v1.3.0 (24499840) · corpus 24457524 → v2.1 (24479882) · train **24495491** → v1.0.0 (24495492) · participation 24497299 → v1.2.0 (24545356). **LE VERDICT PAR KIT** : PROTOCOLE OUI (la v0.34.0 générée à l'Entrée 477, le minting au poste du maître) · TRAIN OUI (la v1.1.0 assemblée et recoupée à l'Entrée 476, le minting à sa commande propre AU CONCEPT CORRIGÉ) · CORPUS NON (la v2.1 recoupée byte-byte au bord — train/dev/test/dpo-paires + RECETTES aux md5 égaux, le MANIFESTE du record cohérent à l'octet [le permissif «\\r\\n» 2 o, la sonde 590 o résolus à l'octet] ; l'écart du miroir local du bac n'est QUE LF/CRLF, jamais le record) · KIT DÉVELOPPEUR NON (l'exemplaire du dépôt == le record publié, md5 7048397a… recoupé ; l'apport récent vit dans le complet v0.34.0 et le TRAIN v1.1.0) · PARTICIPATION PAS ENCORE (la v1.2.0 publiée porte les packs v0.31.0 ; la **v1.3.0** — les packs v0.34.0 + le TRAIN v1.1.0 + l'INDEX-DOI aux cinq concepts — s'assemble APRÈS les deux mintings, à la commande du maître : jamais une version creuse). **LE CORRECTIF AVANT TOUT GESTE** : le LISEZMOI-MINTING-v11 de l'Entrée 476 citait le CONCEPT DU CORPUS (24457524) pour le pack d'entraînement — le CONCEPT TRIADE-TRAIN est **24495491** (le record v1.0.0 = 24495492, recoupé au bord public : le champ conceptdoi du record) : corrigé dans toutes les copies (le LISEZMOI-MINTING-v11 ; les métadonnées v1.1.0 au champ record_concept + la note ; les LISEZMOI-MINTING-v0340 du dépôt et de la livraison ; le LISEZMOI-PUSHER du lot v0340 — **le lot pousseur RECONSTRUIT** : les huit autres pièces reprises byte-byte, les trois packs aux empreintes du MANIFESTE-PACKS-v0.34.0.json vérifiées au dézippage, le sha256 neuf du lot 4f4537018e3c82af3f15cd19fa3eb6f6c17e00f211aa20a08e46048822cca6df [54 978 200 o]), l'erreur nommée dans chaque pièce, jamais silencieuse. **LA SUITE** : les deux gestes du maître au poste (la chaîne v0.34.0 par le pousseur un-clic reconstruit ou la voie du navigateur ; le TRAIN v1.1.0 par le LISEZMOI corrigé), puis la participation v1.3.0 à la commande, la chaîne complète du retour au bac après minting (DEPOTS.jsonl, les livrables du /livrables, les supersédés, les miroirs) — la dette demeure nommée : l'ADD à 4 refus près · l'amorti ~2,8× la cible, jamais habillées.
"""


def main():
    # 1 · le worklog du dépôt — l'Entrée 478 append-only
    wl = REPO / "worklog.md"
    corps = wl.read_text(encoding="utf-8")
    if "### Entrée 478" in corps:
        print("[consigne] l'Entrée 478 vit déjà au worklog du dépôt")
    else:
        wl.write_text(corps.rstrip("\n") + "\n" + ENTREE, encoding="utf-8")
        print("[consigne] l'Entrée 478 posée au worklog du dépôt")

    # 2 · le bloc d'état au REPRISE du dépôt (append chronologique)
    rp = REPO / "REPRISE_PROJET.md"
    corps = rp.read_text(encoding="utf-8")
    if "L'Entrée 478" in corps:
        print("[consigne] le bloc 478 vit déjà au REPRISE du dépôt")
    else:
        rp.write_text(corps.rstrip("\n") + "\n" + BLOC_ETAT + "\n", encoding="utf-8")
        print("[consigne] le bloc d'état 478 porté au REPRISE du dépôt")

    # 3 · les copies du coffre au bac portées à l'état du dépôt
    for nom in ("worklog.md", "REPRISE_PROJET.md"):
        src = (REPO / nom).read_bytes()
        dst = COFFRE / nom
        avant = dst.stat().st_size
        dst.write_bytes(src)
        print(f"[consigne] coffre/{nom} : {avant:,} o → {dst.stat().st_size:,} o "
              f"(l'état du dépôt — l'Entrée 477 portée au passage)")


if __name__ == "__main__":
    main()
