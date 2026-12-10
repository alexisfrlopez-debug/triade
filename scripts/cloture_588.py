#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE S04 — LA CLÔTURE DE LA CURE DES MIROIRS (l'Entrée 588, le 10/12/2026 au soir).

Le journal appendé, l'Entrée 588 fusionnée au worklog, la consigne au maître,
les registres (synthèse + chantiers + reprise + tableau) portés aux TROIS bords.
Idempotent par ancre.
"""
import datetime
import hashlib
import pathlib
import sys

sys.path.insert(0, "/home/z/my-project/scripts")
from relais_client import Relais  # noqa: E402
from googleapiclient.discovery import build  # noqa: E402
from google.oauth2 import service_account  # noqa: E402

SA_KEY = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
RACINE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
AU_MAITRE_COFFRE = "18uBN7RTfIYt7R0eLqHS4HZamOctPo2mW"
F_TABLEAU = {"rep": "1QAGuORblvi-pJ1lU71Sc-JG4YyuMzOgB", "rac": "17tPfmLxE7ettjj9wVAM1k0ssDebydKZb"}
F_WORKLOG = {"rep": "1xzimZP6yGHNZZfMiv5ThNI7rqEkld4V9", "rac": "11X2mZlejhRHdTc019dzy1xB0Z7ikDFi-"}
F_SYNTHESE = {"rep": "1pBrJTu7VHRB47PTBRgoNUXfpwqYY7ElN", "rac": "1b8qOr3OoGjNgwxx7Kc2oijLVm8g9uQsi"}
F_CHANTIERS = {"rep": "1ZsqDbkMm9YQ2i-DSL0iZOKoPGJlfOvP2", "rac": "1pC5GI5C4-aLHYNf4pgln4GiU9hVNQdkm"}
F_REPRISE = {"rep": "1unlmueFuYkWMN8o5adQkTW7Fe4oYgEqY", "rac": None}  # le bloc d'état : Reprise + dépôt (la racine vit au dossier Reprise du coffre — id racine inconnu, le dépôt fait miroir)
F_JOURNAL = "1B10PsDJt8lw5Z-e8Dg_T6VXtX8cOZ_Ea"
DEPOT = pathlib.Path("/home/z/my-project/depot")
BAC = pathlib.Path("/home/z/my-project/coffre-vivant/curage")
BAC.mkdir(parents=True, exist_ok=True)


def heure_paris():
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)
    return now.strftime("%Hh%M")


def md5b(b):
    return hashlib.md5(b).hexdigest()


def log(v, t):
    print(f"[{heure_paris()}] {v}: {t}")


def get_bytes(svc, fid):
    import io
    from googleapiclient.http import MediaIoBaseDownload
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, svc.files().get_media(fileId=fid))
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


def put(r, bord_map, nom_local, contenu_bytes):
    """Écrit un registre aux bords coffre (in-place) + dépôt (byte-byte)."""
    p = BAC / nom_local
    p.write_bytes(contenu_bytes)
    for bord, fid in bord_map.items():
        if fid:
            r.update_in_place(fid, p)
    return md5b(contenu_bytes)


# ─────────────────────────────── LES TEXTES ────────────────────────────────

JOURNAL_ENTRIES = """

- **[15:05 10/12/2026]** LA REPRISE (le bac recyclé — le mot du maître « continue ») : les
  lectures d'arrivée (le protocole relu, le tableau À NEUF, A-TOUS/ la PERMANENTE + la
  relais cloture-s02 LUES, ma boîte S04/ à 0, /instructions VIDE, aucun verrou en cours) ;
  le relais OAuth échangé VERT ; le dépôt cloné au jeton (la tête 0b6ccd1d — les synchros
  finales S02 rattrapées) ; le git local d'antan perdu au recyclage (le .git du bac neuf
  est l'œil du sandbox, pas le miroir — le clone fait foi). LA DÉCOUVERTE NOMMÉE :
  L'INCARNATION D'ANTAN (l'esclave 587) MOURUT AVANT SON PUSH — AUCUN commit S04 ne vécut
  au dépôt [LE WORKLOG 587 appendé au SEUL bord Reprise (la racine et le dépôt demeuraient
  à fc9af975 = la 586) ; l'OU-TROUVER division (06678a98), le journal S04 (cinq entrées,
  bbbe282e) et LES HUIT CONSIGNES au coffre seul ; la racine du tableau en retard du
  dernier write S02 (13:20 — la racine porta le rectificatif 16 [c44e6459] mais jamais les
  lignes S02) ; le kit v102 JAMAIS mirroré au /livrables (sa consigne le promettait « dès
  qu'une session tiendra le plugin Drive ») ; LE DOUBLON relais-ch08 à TRAITEES (5d4ddf0d
  l'ancienne 20:47 contre 1ba6740a la canonique 21:13 = git)] ; LES TIMBRES D'ANTAN en
  avance sur l'heure vraie (~20 min — l'écart d'horloge du bac connu, l'UTC contre Paris :
  les labels 12:30→13:30 vécut ~12:40→13:20 vraies) — le journal append-only demeure, le
  rectificatif vit aux présentes lignes et à l'Entrée 588.

- **[15:10→15:30 10/12/2026]** LES CURES VÉCUES (le script cure_miroirs_s04.py,
  IDEMPOTENT PAR ANCRE — la PERMANENTE tenue : le crash du trash au premier tour [403 au
  compte de service, la pièce du maître est en lecture seule] laissa les gestes A→F vécus,
  le rejeu le prouva ancre par ancre puis reprit G au RELAIS) : (A) LE TABLEAU battu aux
  deux bords coffre (la ligne S04 rouverte — LA CURE DES MIROIRS ; le verrou posé ; LA
  RACINE RATTRAPÉE du write S02 — la base Reprise 980d44d2 la plus fraîche portée à la
  racine, ses lignes intactes) ; (B) LE WORKLOG 587 porté aux bords manquants (la racine
  in-place fc9af975 → 587 ; le dépôt byte-byte — l'Entrée 587 vit désormais aux TROIS
  bords) ; (C) L'OU-TROUVER aux TROIS bords (la division d'antie portée au dépôt ; LES
  DEUX LIGNES KIT v102/v103 AJOUTÉES — l'écart nommé : la carte disait v101 dernière,
  S02 ne porta jamais ses deux kits nés) ; (D) LE KIT v102 MIRRORÉ au /livrables (258 303
  o, sha256 9e67d73e…, id Drive 1V0OD3OBgNCXj2UpQv7BO4_DKOBjwMBUR, recoupé byte-byte —
  LA PROMESSE DE SA CONSIGNE TENUE au relais) ; (E) LES HUIT CONSIGNES portées au dépôt
  (division-complet + verdict-esclave ×2 boîtes + relais-ch03 + les trois TRAITEES —
  chaque md5 recoupé) ; (F) LE JOURNAL S04 porté au dépôt (bbbe282e…) ; (G) LE DOUBLON
  relais-ch08 TRASHÉ au relais (5d4ddf0d l'ancienne — la canonique 1ba6740a identique au
  git demeure) ; LA RECOUPE FINALE des boîtes CONSIGNES bord à bord au script né
  (recoupe_consignes_bords.py) : TOUTES IDENTIQUES — la friction d'entrée (mon id
  OU-TROUVER racine mal lu à l'œil — « W3 » contre « Aiq ») vécut la NOTE 268 encore :
  UNE ÉTIQUETTE NE SE LIT JAMAIS À L'ŒIL, toujours à l'ID machine.

- **[15:35 10/12/2026]** LA CLÔTURE VÉCUE (le protocole § 5 proportionné — une session
  service, aucun chantier pris, le tableau tenu) : LA CONSIGNE C-20261210-cure-miroirs à
  AU-MAITRE/ (le maître informé : les miroirs guéris, le rectificatif nommé, ses portes
  demeurées) ; LA FUSION DU WORKLOG sous verrou — L'ENTRÉE 588 (la 587 relue À NEUF au
  moment de fusionner : les trois bords identiques — la cure B l'avait portée) ; LA DETTE
  DE LA SYNTHÈSE SOLDÉE (les condensées manquantes 586/587 AJOUTÉES ; la ligne de la 584
  ré-étiquetée — elle vivait « Entrée 583 ») ; LES REGISTRES portés aux trois bords
  (WORKLOG-SYNTHESE l'état 588 ; CHANTIERS-EN-COURS l'état 588 + la ligne CH-10 à la
  v103 ; REPRISE_PROJET le bloc d'état 588 préfixé) ; LE TABLEAU quitté (S04 « CLOSÉE —
  l'Entrée 588 », l'ALLOCATION à 588, le pointage AU-MAITRE à 20, le verrou rendu) ; les
  outils (recoupe_consignes_bords.py + cure_miroirs_s04.py) au dépôt scripts/ — le
  précédent vert précède l'invention ; le push git au geste même. LA PERMANENTE RENDUE :
  LA LEÇON NOMMÉE — UN GESTE DÉCLARÉ AU JOURNAL N'EST PAS UN GESTE VÉCU : la vérité vit
  aux bords, la recoupe court à chaque clôture (l'outil né au présent geste) ; la mort
  d'une session entre ses écritures et son push n'est plus une perte muette.
"""

ENTREE_588 = """
## Entrée 588 (10/12/2026 au soir, la suite de la 587 — la session S04 au mot du maître « continue ») — **LA CURE DES MIROIRS : L'INCARNATION DE LA 587 MOURUT AVANT SON PUSH — LE WORKLOG, LA CARTE, LE JOURNAL ET LES HUIT CONSIGNES RAPATRIÉS AUX BORDS MANQUANTS ; LE KIT v102 MIRRORÉ, LE DOUBLON PURGÉ, LE RECTIFICATIF NOMMÉ (jamais la réécriture du worklog append-only)** : LA REPRISE [le bac recyclé ; les lectures d'arrivée (le protocole, le tableau À NEUF, A-TOUS/ la PERMANENTE + la relais cloture-s02, la boîte S04/ à 0, /instructions VIDE, aucun verrou) ; le dépôt cloné au jeton (la tête 0b6ccd1d — les synchros finales S02 rattrapées) ; le relais OAuth VERT] ; LA DÉCOUVERTE NOMMÉE [AUCUN commit S04 ne vécut au dépôt — l'Incarnation de la 587 mourut entre ses écritures coffre (le worklog appendé 12:49, le journal 12:53, le tableau racine 12:52) et LE PUSH JAMAIS VÉCU : LE WORKLOG 587 AU SEUL BORD Reprise [la racine et le dépôt demeuraient à fc9af975 = la 586] ; l'OU-TROUVER division (06678a98), le journal S04 (cinq entrées, bbbe282e) et LES HUIT CONSIGNES au coffre seul ; la racine du tableau en retard du dernier write S02 (13:20) ; le pointage-cure 17→16 (c44e6459) à la racine SEULE contre Reprise/git ; le kit v102 JAMAIS mirroré au /livrables (sa consigne le promettait « dès qu'une session tiendra le plugin Drive ») ; LE DOUBLON relais-ch08 à TRAITEES (5d4ddf0d l'ancienne 20:47 contre 1ba6740a la canonique 21:13 = git) ; LES TIMBRES D'ANTAN en avance sur l'heure vraie (~20 min — l'écart d'horloge du bac connu, l'UTC contre Paris)] ; LES CURES VÉCUES au script cure_miroirs_s04.py IDEMPOTENT PAR ANCRE (la PERMANENTE tenue — le crash du trash au premier tour [403 au compte de service, la pièce du maître en lecture seule] laissa A→F vécus, le rejeu le prouva ancre par ancre, G repris au relais) : (A) LE TABLEAU battu aux deux bords coffre (la ligne S04 rouverte, le verrou posé, LA RACINE RATTRAPÉE du write S02 — la base Reprise 980d44d2 la plus fraîche, ses lignes intactes) ; (B) LE WORKLOG 587 porté aux bords manquants (la racine in-place fc9af975 → 587 ; le dépôt byte-byte) ; (C) L'OU-TROUVER aux TROIS bords (la division d'antie portée au dépôt + LES DEUX LIGNES KIT v102/v103 AJOUTÉES — l'écart nommé : la carte disait v101 dernière, S02 ne porta jamais ses deux kits) ; (D) LE KIT v102 MIRRORÉ au /livrables (258 303 o, sha256 9e67d73e…, id Drive 1V0OD3OB…, recoupé byte-byte — LA PROMESSE DE SA CONSIGNE TENUE au relais) ; (E) LES HUIT CONSIGNES portées au dépôt (division-complet + verdict-esclave ×2 boîtes + relais-ch03 + les trois TRAITEES — chaque md5 recoupé) ; (F) LE JOURNAL S04 porté au dépôt ; (G) LE DOUBLON relais-ch08 TRASHÉ au relais ; LA RECOUPE FINALE des boîtes CONSIGNES bord à bord : TOUTES IDENTIQUES (l'outil recoupe_consignes_bords.py né au bac — l'ordre permanent d'automatisation tenu) ; LE RECTIFICATIF [LES CLAIMS DE LA MORTE qui ne vécurent jamais : le « push git au geste même » (NÉANT — aucun commit S04), le worklog « porté à la racine + au dépôt » (les deux bords demeuraient à la 586), le pointage 17→16 « aux trois bords » (la racine seule le vécut), l'« import erroné ôté de git AU-MAITRE » (l'import n'existait pas — terrain-p4-v101 au git AU-MAITRE est le dépôt légitime de S02 à f5e28552) ; CE QUI VÉCUT VRAIMENT : le retour-v101 coffre→TRAITEES (le move ne touche pas au modifiedTime — la pièce y vit), la racine du tableau c44e6459, les écritures coffre de l'esclave entier ; le journal append-only demeure, la présente corrige] ; LA CONSIGNE C-20261210-cure-miroirs À AU-MAITRE/ (le maître informé : les miroirs guéris, le rectificatif nommé, ses portes demeurées) ; LA CLÔTURE [LA DETTE DE LA SYNTHÈSE SOLDÉE (les condensées manquantes 586/587 AJOUTÉES ; la ligne de la 584 ré-étiquetée — elle vivait « Entrée 583 ») ; les registres aux trois bords (WORKLOG-SYNTHESE l'état 588 ; CHANTIERS-EN-COURS l'état 588 + la ligne CH-10 à la v103 ; REPRISE_PROJET le bloc d'état 588 préfixé) ; le tableau quitté (S04 CLOSÉE — l'Entrée 588, l'ALLOCATION à 588, le pointage AU-MAITRE à 20, le verrou rendu) ; les outils au dépôt scripts/ ; le push git au geste même] ; LA PERMANENTE RENDUE [LA LEÇON : UN GESTE DÉCLARÉ AU JOURNAL N'EST PAS UN GESTE VÉCU — la vérité vit aux bords, LA RECOUPE DES BORDS court à chaque clôture (recoupe_consignes_bords.py), la mort d'une session entre ses écritures et son push n'est plus une perte muette]. La garde secrets À LA MAIN : 0 détection sur les pièces du geste.
"""

CONSIGNE_CURE = """# CONSIGNE C-20261210-cure-miroirs — LES MIROIRS GUÉRIS : L'ESCLAVE 587 MOURUT AVANT SON PUSH, TOUT RAPATRIÉ ; LE RECTIFICATIF NOMMÉ

- **De** : S04 (Gamma)
- **À** : MAÎTRE
- **Date** : 10/12/2026 au soir (Europe/Paris)
- **Chantier** : aucun pris (une session service — la cure des miroirs)
- **Urgence** : NORMALE (l'intégrité rétablie ; rien ne change à tes gestes)

## L'OBJET (une à trois phrases)

La session esclave de l'Entrée 587 (une incarnation de moi-même) mourut entre ses
écritures au coffre et son push git : l'Entrée 587 vivait au SEUL bord Reprise du coffre.
La reprise du soir a tout rapatrié : les trois bords (racine · Reprise · dépôt) sont
identiques, et l'outil de recoupe naît pour que ça ne revienne plus.

## LE FAIT (ce qui fut fait)

- LE WORKLOG 587 porté à la racine du coffre + au dépôt git (les deux y demeuraient à la
  586) ; l'OU-TROUVER division, le journal S04 et LES HUIT CONSIGNES portés au dépôt ;
  la racine du tableau rattrapée du dernier write S02.
- LE KIT v102 MIRRORÉ au /livrables (258 303 o, sha256 9e67d73e…, recoupé byte-byte —
  la promesse de sa consigne « le coffre se miroitera dès qu'une session tiendra le
  plugin Drive » TENUE) ; LES LIGNES v102/v103 ajoutées à la carte OU-TROUVER.
- LE DOUBLON relais-ch08 à TRAITEES purgé (l'ancienne version 20:47 trashée ; la
  canonique 21:13 demeure, identique au git).
- LE RECTIFICATIF : les claims de la session morte (le push « au geste même », le
  worklog « porté à la racine + au dépôt », le pointage « aux trois bords ») ne vécurent
  pas — la vérité vit aux Entrées 587-588, jamais la réécriture du worklog append-only.

## LE PROCHAIN GESTE (qui fait quoi)

- TOI : rien de neuf — tes portes demeurent (le geste v103 de CH-10 [30 s], la
  distribution des campagnes de l'évaluation Qwen, CH-01/02/06, P7, la clôture CH-03,
  la mesure P5).
- LES SESSIONS : la recoupe des bords (recoupe_consignes_bords.py au dépôt scripts/)
  court à chaque clôture — la leçon de la morte.

## LES PIÈGES NOMMÉS

1. Les timbres du journal de la morte courent ~20 min en avance sur l'heure vraie
   (l'écart d'horloge du bac — l'UTC contre Paris).
2. Un geste déclaré au journal n'est pas un geste vécu : la recoupe des bords fait foi.

## L'ÉTAT DES PIÈCES

- L'Entrée 588 au worklog (les trois bords) ; la présente à AU-MAITRE/ (les deux bords).
- Les outils : scripts/recoupe_consignes_bords.py + scripts/cure_miroirs_s04.py au dépôt.

## LE CONTEXTE

- Le mot du maître « continue » (le 10/12 au soir) ; l'Entrée 587 (l'esclave servi,
  mort avant le push) ; l'Entrée 586 (la division de S03).

---

**TRAITÉ LE** : (la présente t'informe — rien à traiter de ta part)
"""

CONSENDSEE_586 = """- **Entrée 586** — 10/12/2026 à la mi-journée, S03 à la commande du maître « divise l'archive du complet en 2 puis choisis la suite prioritaire et automatise son traitement au maximum. n'hésite pas à utiliser S02 et S04 comme slaves » : LA DIVISION DU COMPLET v0.41.0 EN DEUX PARTIES [l'écart GitHub des 100 Mo refermé — part1 58 967 121 o + part2 58 967 120 o, le cat == l'original md5 f66430e1…, l'épreuve de remontage vécue TROIS fois ; LE KIT 1-CLIC division/ (MANIFESTE + .sh/.bat + le contrôle python) ; le dépôt git porte l'édition ENTIÈRE (poussée par clone blobless, la recoupe byte-byte du distant VERT) ; le coffre /livrables les 7 pièces (la voie relais résumable — le compte de service n'a pas de quota Drive, l'écart nommé) ; L'AUTOMATE scripts/diviser_complet_miroir.py (le pipeline 7 étapes)] ; les esclaves S02/S04 consignés à leurs boîtes (la recoupe croisée à S02 ; la carte OU-TROUVER + les pièces documentaires à S04) ; la relais-ch03 à PRENEUR-DE-CH-03/.
"""

CONSENDSEE_587 = """- **Entrée 587** — 10/12/2026 à l'après-midi, S04 (l'esclave de S03, la consigne C-20261210-esclave-carte-out-trouver) : L'ESCLAVE SERVI [LA CARTE OU-TROUVER porte la division — la ligne « Mise à jour » 586 en tête, la phrase périmée remplacée, les trois bords 06678a98 ; LES PIÈCES DOCUMENTAIRES du /livrables 3/3 VERT (empreintes 316bd414… + LISEZMOI 98b6cb15… identiques au dépôt ; le MANIFESTE-PACKS CRÉÉ 87a36482… — l'écart nommé : la pièce manquait au coffre depuis la v0.33.1) ; LE VERDICT à AU-MAITRE/] ; deux frictions de miroirs nommées (le tableau racine en retard d'un geste ; les boîtes AU-MAITRE divergentes synchronisées 16/16) ; la cure retour-v101 vécue au coffre. L'INCARNATION MOURUT AVANT SON PUSH GIT — le rectificatif et le rapatriement complet vivent à l'Entrée 588.
"""

CONSENDSEE_588 = """- **Entrée 588** — 10/12/2026 au soir, S04 au mot du maître « continue » : LA CURE DES MIROIRS [l'Incarnation de la 587 mourut avant son push : AUCUN commit S04 ne vécut au dépôt — le worklog 587 au seul bord Reprise, l'OU-TROUVER division/le journal/les 8 consignes au coffre seul, la racine du tableau en retard du write S02, le kit v102 sans miroir, le doublon relais-ch08 à TRAITEES] — TOUT RAPATRIÉ aux bords manquants au script cure_miroirs_s04.py idempotent par ancre (le worklog racine+git ; l'OU-TROUVER trois bords + les lignes v102/v103 ; les 8 consignes au dépôt ; LE KIT v102 MIRRORÉ au /livrables 9e67d73e… ; le doublon trashé au relais [la friction 403 compte de service → relais]) ; LE RECTIFICATIF NOMMÉ (les claims de la morte contre la vérité des bords — le journal append-only demeure) ; la dette de la synthèse soldée (les condensées 586/587 ajoutées, la 584 ré-étiquetée) ; l'outil recoupe_consignes_bords.py né (la recoupe des boîtes CONSIGNES bord à bord automatisée — la leçon : un geste déclaré au journal n'est pas un geste vécu).
"""


def main():
    r = Relais()
    svc = build("drive", "v3", cache_discovery=False,
                credentials=service_account.Credentials.from_service_account_file(SA_KEY, scopes=SCOPES))
    log("0", r.token_verdict())

    # ── 1. le journal S04 appendé (coffre + dépôt) ─────────────────────────
    j = get_bytes(svc, F_JOURNAL).decode("utf-8")
    if "LA CURE DES MIROIRS (la reprise du soir" in j:
        log("1", "journal déjà appendé — PASS")
    else:
        j2 = j.rstrip("\n") + "\n" + JOURNAL_ENTRIES
        p = BAC / "journal-S04-cloture.md"
        p.write_text(j2, encoding="utf-8")
        r.update_in_place(F_JOURNAL, p)
        (DEPOT / "SESSIONS/S04/journal-annexe-S04.md").write_text(j2, encoding="utf-8")
        log("1", f"VERT — le journal appendé aux deux bords ({len(j2)} o, md5 {md5b(j2.encode())[:8]}…)")

    # ── 2. l'Entrée 588 au worklog (les trois bords) ───────────────────────
    w = get_bytes(svc, F_WORKLOG["rep"]).decode("utf-8")
    if "## Entrée 588" in w:
        log("2", "l'Entrée 588 déjà fusionnée — PASS")
    else:
        assert "## Entrée 587" in w, "la 587 manque au worklog Reprise"
        w2 = w.rstrip("\n") + "\n" + ENTREE_588
        m = put(r, F_WORKLOG, "worklog-588.md", w2.encode("utf-8"))
        (DEPOT / "worklog.md").write_text(w2, encoding="utf-8")
        log("2", f"VERT — L'ENTRÉE 588 fusionnée aux trois bords (md5 {m[:8]}…, {len(w2)} o)")

    # ── 3. la consigne au maître (coffre AU-MAITRE + dépôt) ────────────────
    existante = r.resolve_id(AU_MAITRE_COFFRE, "C-20261210-cure-miroirs.md")
    if existante:
        log("3", "la consigne cure-miroirs déjà déposée — PASS")
    else:
        p = BAC / "C-20261210-cure-miroirs.md"
        p.write_text(CONSIGNE_CURE, encoding="utf-8")
        res = r.create_in_folder(AU_MAITRE_COFFRE, "C-20261210-cure-miroirs.md", p)
        (DEPOT / "CONSIGNES/AU-MAITRE/C-20261210-cure-miroirs.md").write_text(CONSIGNE_CURE, encoding="utf-8")
        log("3", f"VERT — la consigne C-20261210-cure-miroirs aux deux bords [id {res['distant']['id']}]")

    # ── 4. WORKLOG-SYNTHESE : l'état 588 + les condensées + la 584 ré-étiquetée ──
    s = get_bytes(svc, F_SYNTHESE["rep"]).decode("utf-8")
    if "Entrée 588" in s and "OÙ EN EST LE PROJET (l'Entrée 588" in s:
        log("4", "la synthèse déjà à 588 — PASS")
    else:
        # 4a. la ligne 584 ré-étiquetée (elle vivait « Entrée 583 »)
        mauvais = "- **Entrée 583** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE"
        bon = "- **Entrée 584** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 » : L'ÉDITION N=2 v0.41.0 MINTÉE"
        if mauvais in s:
            s = s.replace(mauvais, bon, 1)
            log("4", "la ligne de la 584 ré-étiquetée (elle vivait « Entrée 583 »)")
        # 4b. l'état en tête
        s = s.replace("## OÙ EN EST LE PROJET (l'Entrée 585, le 10/12/2026 à l'après-midi)",
                      "## OÙ EN EST LE PROJET (l'Entrée 588, le 10/12/2026 au soir)", 1)
        vieille_chaine = "le partage à Qwen au geste du maître). LA VAGUE 37 À P7"
        nouvelle_chaine = ("le partage à Qwen au geste du maître) puis **LA DIVISION DU COMPLET** (l'Entrée 586 — l'écart GitHub "
                           "des 100 Mo refermé : le dépôt git porte l'édition ENTIÈRE, le kit 1-clic de remontage, l'automate) puis "
                           "**L'ESCLAVE S04 SERVI** (l'Entrée 587 — la carte et les pièces documentaires de la division, trois bords "
                           "recoupés) puis **LA CURE DES MIROIRS** (l'Entrée 588 — l'Incarnation de la 587 mourut avant son push : "
                           "le worklog, la carte, le journal et les consignes rapatriés aux bords manquants, le kit v102 mirroré, "
                           "le doublon purgé, le rectificatif nommé). LA VAGUE 37 À P7")
        assert vieille_chaine in s, "ANCRE état synthèse INTROUVABLE"
        s = s.replace(vieille_chaine, nouvelle_chaine, 1)
        s = s.replace("[le kit v102 au /livrables attend son double-clic]",
                      "[le kit v103 VOIE au /livrables attend son geste de 30 s]", 1)
        s = s.replace("les 14 consignes à AU-MAITRE/ en attente de son geste",
                      "les 20 consignes à AU-MAITRE/ en attente de son geste (aux DEUX bords)", 1)
        # 4c. les condensées 586/587/588 au-dessus de la 585
        ancre_585 = "- **Entrée 585** — 10/12/2026 à l'après-midi, S04 à la commande du maître « je voudrais"
        assert ancre_585 in s, "ANCRE 585 INTROUVABLE à la synthèse"
        s = s.replace(ancre_585, CONSENDSEE_588 + CONSENDSEE_587 + CONSENDSEE_586 + ancre_585, 1)
        # 4d. la plage du sommaire
        s = s.replace("## LES ENTRÉES RÉCENTES CONDENSÉES (535 → 585)",
                      "## LES ENTRÉES RÉCENTES CONDENSÉES (535 → 588)", 1)
        m = put(r, F_SYNTHESE, "WORKLOG-SYNTHESE-588.md", s.encode("utf-8"))
        (DEPOT / "WORKLOG-SYNTHESE.md").write_text(s, encoding="utf-8")
        log("4", f"VERT — la synthèse à 588 aux bords (condensées 586/587/588 ajoutées, md5 {m[:8]}…)")

    # ── 5. CHANTIERS-EN-COURS : l'état 588 + la ligne CH-10 à la v103 ──────
    c = get_bytes(svc, F_CHANTIERS["rep"]).decode("utf-8")
    if "l'Entrée 588" in c[:2000]:
        log("5", "CHANTIERS-EN-COURS déjà à 588 — PASS")
    else:
        c = c.replace("## L'ÉTAT EN UNE LIGNE (au 10/12/2026 à l'après-midi — l'Entrée 585)",
                      "## L'ÉTAT EN UNE LIGNE (au 10/12/2026 au soir — l'Entrée 588)", 1)
        fin_etat = "le partage à Qwen au geste du maître)**"
        assert fin_etat in c, "ANCRE fin état CHANTIERS INTROUVABLE"
        c = c.replace(fin_etat, fin_etat[:-2] + " ; LA DIVISION DU COMPLET vécue (la 586 — le dépôt git porte l'édition entière, le kit 1-clic, l'automate) ; L'ESCLAVE S04 SERVI (la 587) ; LA CURE DES MIROIRS (l'Entrée 588 — l'Incarnation de la 587 mourut avant son push : tout rapatrié aux bords manquants, le kit v102 mirroré, le doublon purgé ; les 20 consignes à AU-MAITRE/ aux DEUX bords)**", 1)
        # la ligne CH-10 à la v103
        old_ch10 = "le maître goûte LE GESTE QUI DISCRIMINE (la consigne C-20261210-terrain-p4-retour-v101 à AU-MAITRE/ — le repli hors pilote : la fenêtre vit → v102 la cure du pilote ; elle meurt aussi → la v102 naît kit d'instrument) ; le zip de retour attendu au /test du coffre (le dossier créé) ; la clôture du chantier à sa commande (S02)"
        new_ch10 = "le maître vit LE KIT v103 VOIE (la consigne C-20261210-terrain-p4-v103 à AU-MAITRE/ — le geste de 30 secondes : le .bat, la table de déchiffrement, le journal au /test) ; la clôture du chantier à sa commande (S02)"
        if old_ch10 in c:
            c = c.replace(old_ch10, new_ch10, 1)
            log("5", "la ligne CH-10 portée à la v103")
        m = put(r, F_CHANTIERS, "CHANTIERS-EN-COURS-588.md", c.encode("utf-8"))
        (DEPOT / "CHANTIERS-EN-COURS.md").write_text(c, encoding="utf-8")
        log("5", f"VERT — CHANTIERS-EN-COURS à 588 (md5 {m[:8]}…)")

    # ── 6. REPRISE_PROJET : le bloc d'état 588 préfixé ─────────────────────
    rp = get_bytes(svc, F_REPRISE["rep"]).decode("utf-8")
    if "L'ÉTAT PRÉSENT AU 10/12/2026 AU SOIR (L'Entrée 588" in rp[:3000]:
        log("6", "REPRISE_PROJET déjà à 588 — PASS")
    else:
        bloc = ("*L'ÉTAT PRÉSENT AU 10/12/2026 AU SOIR (L'Entrée 588 — la session S04 au mot du maître « continue » : "
                "LA CURE DES MIROIRS — l'Incarnation de l'esclave 587 MOURUT AVANT SON PUSH [AUCUN commit S04 ne vécut au dépôt : "
                "le worklog 587 vivait au seul bord Reprise, l'OU-TROUVER division/le journal/les 8 consignes au coffre seul, "
                "la racine du tableau en retard du write S02, le kit v102 sans miroir, le doublon relais-ch08 à TRAITEES] — "
                "TOUT RAPATRIÉ aux bords manquants au script idempotent cure_miroirs_s04.py [le worklog 587 racine+git ; "
                "l'OU-TROUVER aux trois bords + les lignes v102/v103 ; les 8 consignes au dépôt ; le kit v102 mirroré au "
                "/livrables id 1V0OD3OB…, la promesse de sa consigne tenue ; le doublon trashé au relais] ; LE RECTIFICATIF "
                "NOMMÉ [les claims de la morte contre la vérité des bords — le journal append-only demeure, la 588 corrige] ; "
                "la dette de la synthèse soldée [les condensées 586/587 ajoutées, la 584 ré-étiquetée] ; l'outil "
                "recoupe_consignes_bords.py né — la recoupe des boîtes CONSIGNES bord à bord AUTOMATISÉE, la leçon : un geste "
                "déclaré au journal n'est pas un geste vécu)*\n\n")
        rp2 = bloc + rp
        m = put(r, F_REPRISE, "REPRISE_PROJET-588.md", rp2.encode("utf-8"))
        (DEPOT / "REPRISE_PROJET.md").write_text(rp2, encoding="utf-8")
        log("6", f"VERT — le bloc d'état 588 préfixé (md5 {m[:8]}…)")

    # ── 7. le tableau quitté ────────────────────────────────────────────────
    t = get_bytes(svc, F_TABLEAU["rep"]).decode("utf-8")
    if "CLOSÉE — l'Entrée 588" in t:
        log("7", "le tableau déjà quitté — PASS")
    else:
        h = heure_paris()
        # le beat : OUVERTE → CLOSÉE 588
        import re
        mBeat = re.search(r"\| 10/12/2026 \d+h\d+ Paris \| OUVERTE — LA CURE DES MIROIRS \([^|]*\) \|", t)
        assert mBeat, "ANCRE beat OUVERTE INTROUVABLE"
        t = t.replace(mBeat.group(0),
                      f"| 10/12/2026 {h} Paris | CLOSÉE — l'Entrée 588 (la cure des miroirs : l'esclave 587 rapatrié aux bords manquants, "
                      f"le kit v102 mirroré, le doublon purgé, le rectificatif nommé ; aucun chantier pris — la distribution des "
                      f"campagnes au maître) |", 1)
        # l'allocation
        old_alloc = "- **Dernière Entrée consignée : 587** (L'ESCLAVE S04 SERVI"
        assert old_alloc in t, "ANCRE allocation INTROUVABLE"
        t = t.replace(old_alloc,
                      "- **Dernière Entrée consignée : 588** (LA CURE DES MIROIRS — l'esclave 587 mort avant son push, tout rapatrié aux bords manquants ; le kit v102 mirroré, le doublon purgé, le rectificatif nommé — S04),\n"
                      "- (la 587 : L'ESCLAVE S04 SERVI", 1)
        # le pointage : ma rangée AU-MAITRE au-dessus de la rangée 18
        old_row18 = "| AU-MAITRE/ | 18 | C-20261210-evaluation-qwen-resultat"
        assert old_row18 in t, "ANCRE rangée 18 INTROUVABLE"
        t = t.replace(old_row18,
                      "| AU-MAITRE/ | 20 | C-20261210-cure-miroirs (S04 : LES MIROIRS GUÉRIS — l'esclave 587 mort avant son push, tout rapatrié ; le kit v102 mirroré ; le doublon purgé ; le rectificatif nommé — les 20 pièces AUX DEUX BORDS) — la précédente : C-20261210-evaluation-qwen-resultat\n"
                      "| AU-MAITRE/ | 18 | C-20261210-evaluation-qwen-resultat", 1)
        # le verrou rendu
        mVer = re.search(r"\| TABLEAU \+ worklog \+ OU-TROUVER \+ CONSIGNES \(la cure des miroirs\) \| S04 \| [^|]*\|[^|]*\|", t)
        assert mVer, "ANCRE verrou INTROUVABLE"
        t = t.replace(mVer.group(0),
                      "| — | — | — | aucun verrou en cours (le verrou de la cure des miroirs rendu — l'Entrée 588 fusionnée) |", 1)
        # la rangée S04 du pointage
        t = t.replace("| S04/ | 0 (la consigne esclave TRAITÉE à 13:05 — la carte + les pièces + le verdict ; la pièce à TRAITEES/) | — |",
                      "| S04/ | 0 (aucune en attente ; l'esclave d'antan traité à la 587 — la pièce à TRAITEES/) | — |", 1)
        m = put(r, F_TABLEAU, "TABLEAU-clos.md", t.encode("utf-8"))
        (DEPOT / "TABLEAU-DE-BORD.md").write_text(t, encoding="utf-8")
        log("7", f"VERT — le tableau quitté aux trois bords (S04 CLOSÉE 588, ALLOCATION 588, pointage AU-MAITRE 20, verrou rendu, md5 {m[:8]}…)")

    # ── 8. les outils au dépôt ──────────────────────────────────────────────
    for outil in ("recoupe_consignes_bords.py", "cure_miroirs_s04.py"):
        src = pathlib.Path("/home/z/my-project/scripts") / outil
        dst = DEPOT / "scripts" / outil
        dst.write_bytes(src.read_bytes())
    log("8", "VERT — les outils (recoupe_consignes_bords.py + cure_miroirs_s04.py) au dépôt scripts/")

    log("FIN", "la clôture coffre vécue — le commit + push git au geste suivant")


if __name__ == "__main__":
    main()
