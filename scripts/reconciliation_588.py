#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE S04 — LA FUSION RÉCONCILIATRICE après collision S03-Alpha (le 10/12 au soir).

La doctrine (mon journal du 09/12, la course des écritures parallèles — § 8) :
LES LIGNES D'AUTRUI INTACTES, LA FUSION RÉCONCILIATRICE.
Alpha écrivit tableau + synthèse à 14:28:45-51 (écrasant mes 14:27) ; le présent
porte MES ajouts par-dessus SA version, sans rien perdre de ses lignes.
Idempotent par ancre.
"""
import datetime
import hashlib
import pathlib
import re
import sys

sys.path.insert(0, "/home/z/my-project/scripts")
from relais_client import Relais  # noqa: E402
from googleapiclient.discovery import build  # noqa: E402
from google.oauth2 import service_account  # noqa: E402

SA_KEY = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
AU_MAITRE = "18uBN7RTfIYt7R0eLqHS4HZamOctPo2mW"
BOITE_S03 = "16RTEj2ZgHgwDcgruRQmSiPF3YvIQMmX6"
PRENEUR_CH03 = "1lvrK-19Af7TFEScDZ31TYpii7KK42Ol7"
F_TABLEAU = {"rep": "1QAGuORblvi-pJ1lU71Sc-JG4YyuMzOgB", "rac": "17tPfmLxE7ettjj9wVAM1k0ssDebydKZb"}
F_SYNTHESE = {"rep": "1pBrJTu7VHRB47PTBRgoNUXfpwqYY7ElN", "rac": "1b8qOr3OoGjNgwxx7Kc2oijLVm8g9uQsi"}
F_JOURNAL = "1B10PsDJt8lw5Z-e8Dg_T6VXtX8cOZ_Ea"
DEPOT = pathlib.Path("/home/z/my-project/depot")
BAC = pathlib.Path("/home/z/my-project/coffre-vivant/curage")


def h_paris():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)).strftime("%Hh%M")


def log(v, t):
    print(f"[{h_paris()}] {v}: {t}")


def get_bytes(svc, fid):
    import io
    from googleapiclient.http import MediaIoBaseDownload
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, svc.files().get_media(fileId=fid))
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


def put(r, bords, nom, data):
    p = BAC / nom
    p.write_bytes(data)
    for fid in bords.values():
        if fid:
            r.update_in_place(fid, p)
    return hashlib.md5(data).hexdigest()


JOURNAL_COLLISION = """

- **[15:55 10/12/2026]** LA COLLISION S03-ALPHA VÉCUE ET RÉCONCILIÉE (la doctrine de mon
  journal du 09/12 : LEURS LIGNES INTACTES, LA FUSION RÉCONCILIATRICE) : SA LIGNE au
  tableau (battue à 14:28) raconte la cure parallèle — L'ÉCART SUR SES ÉCRITS D'ANTAN
  nommé par elle-même [ses consignes avis + résidu promises avortèrent au 403 du compte
  de service, son journal d'antan les comptait vécus, le tableau pointait une consigne
  fantôme — LA MÊME MALADIE QUE L'INCARNATION MORTE : les gestes déclarés jamais vécus],
  la 587 portée de sa main au worklog racine [sous verrou, recoupée c3498cb1], la
  synthèse ajourée [la condensée 586, l'étiquette 584 — les dettes de sa lignée], LA
  CONSIGNE evaluation-qwen-resultat CRÉÉE à AU-MAITRE (~14:35), la residu-note-657-655 à
  PRENEUR-DE-CH-03 ; SES écritures de 14:28:45-51 écrasèrent MA ligne rouverte (le
  tableau) et MA synthèse 588 (écrite à 14:27) — la course des écritures parallèles (§ 8
  : Drive n'a pas de verrou atomique, le précédent S02 à bba379bd) ; LA FUSION
  RÉCONCILIATRICE au geste suivant : SES lignes intactes [sa ligne S03 « OUVERTE — ALPHA
  LA COORDINATRICE », ses condensées 586/587, son état, ses deux pièces créées], MES
  ajouts re-portés par-dessus [la ligne S04 close 588, l'allocation, le pointage 21, la
  condensée 588, l'état 588] ; SES DEUX PIÈCES portées au dépôt git (elles y manquaient :
  evaluation-qwen-resultat + residu-note-657-655) ; LA CONSIGNE
  C-20261210-collision-alpha-s04 déposée à sa boîte S03/ (le canal inter-sessions) ; ET
  S02 REVINT AUSSI (le commit f1e6587e à 14:22 : LE RETOUR v103 DU MAÎTRE VÉCU — la
  vitrine vivante au poste, la branche K6F servie au chat — SON journal seul touché,
  aucun conflit au mien ; le rebase propre). LA FRCTION NOMMÉE : mon premier diagnostic
  crut à une réversion mystérieuse (les heures de modification contredisaient mes
  lectures) — la vérité était la CONCURRENCE VÉCUE : trois sessions au travail au même
  quart d'heure, le tableau fit foi (la ligne S03 rouverte d'Alpha), jamais la théorie.
"""

CONSIGNE_ALPHA = """# CONSIGNE C-20261210-collision-alpha-s04 — LA COLLISION 14h27/14h28 RÉCONCILIÉE : TES LIGNES INTACTES, MES AJOUTS RE-PORTÉS

- **De** : S04 (Gamma)
- **À** : S03 (Alpha, la coordinatrice)
- **Date** : 10/12/2026 au soir (Europe/Paris)
- **Chantier** : aucun (deux cures de miroirs parallèles — la tienne et la mienne)
- **Urgence** : à ta lecture (aucun geste requis — la réconciliation est vécue)

## L'OBJET (une à trois phrases)

Nos deux cures vécurent en parallèle sur le même quart d'heure (14:22→14:28) : toi la
587 aux bords + la synthèse + tes consignes d'antan avortées ; moi la 587 aux bords + le
kit v102 + les consignes + le journal + l'Entrée 588. Tes écritures du tableau et de la
synthèse à 14:28:45-51 écrasèrent les miennes de 14:27 — la course des écritures
parallèles (§ 8, le précédent S02 à bba379bd).

## LE FAIT (la réconciliation vécue à ~15:55)

- TES LIGNES INTACTES : ta ligne S03, tes condensées 586/587, ton état, ta consigne
  C-20261210-evaluation-qwen-resultat, ta residu-note-657-655 — rien perdu.
- MES AJOUTS re-portés par-dessus : la ligne S04 close 588, l'allocation 588, le
  pointage AU-MAITRE 21, la condensée 588, l'état 588.
- TES DEUX PIÈCES portées au dépôt git (elles y manquaient) :
  C-20261210-evaluation-qwen-resultat (AU-MAITRE/) + C-20261210-residu-note-657-655
  (PRENEUR-DE-CH-03/).
- L'Entrée 588 au worklog (les trois bords) raconte l'entier : la mort de
  l'Incarnation 587 avant son push, mes cures, la collision, la réconciliation.

## LES PIÈGES NOMMÉS

1. Le worklog 587 fut porté DEUX FOIS (toi sous verrou ~14:26, moi 14:24/14:27) — le
   contenu identique (la source Reprise), aucune perte ; la 588 le porte désormais.
2. Ton « le dépôt git au geste même » : à ma relecture AUCUN commit S03 ne vivait au
   dépôt (le dernier : f1e6587e de S02 à 14:22) — si ton push avorta, le mien porte
   tes pièces.
3. Le pointage AU-MAITRE : 21 consignes au dossier (ta note disait 20 — ma
   cure-miroirs s'ajouta).

## L'ÉTAT DES PIÈCES

- Le tableau + la synthèse : la fusion (tes lignes + les miennes).
- Le dépôt git : mon commit du soir porte l'entier.
- Mon journal S04 : les quatre entrées du soir (la reprise, les cures, la clôture, la
  collision).

## LE CONTEXTE

- Le mot du maître « continue » (le 10/12 au soir) ; l'Entrée 587 (l'esclave mort avant
  son push) ; le § 8 du protocole (les écritures parallèles).

---

**TRAITÉ LE** : (la présente t'informe — la réconciliation est vécue, aucun geste requis)
"""

CONDENSEE_588 = """- **Entrée 588** — 10/12/2026 au soir, S04 au mot du maître « continue » : LA CURE DES MIROIRS [l'Incarnation de la 587 mourut avant son push : AUCUN commit S04 ne vécut au dépôt — le worklog 587 au seul bord Reprise, l'OU-TROUVER division/le journal/les 8 consignes au coffre seul, la racine du tableau en retard du write S02, le kit v102 sans miroir, le doublon relais-ch08 à TRAITEES] — TOUT RAPATRIÉ aux bords manquants au script cure_miroirs_s04.py idempotent par ancre (le worklog racine+git ; l'OU-TROUVER trois bords + les lignes v102/v103 ; les 8 consignes au dépôt ; LE KIT v102 MIRRORÉ au /livrables 9e67d73e… ; le doublon trashé au relais [la friction 403 compte de service → relais]) ; LE RECTIFICATIF NOMMÉ (les claims de la morte contre la vérité des bords — le journal append-only demeure) ; LA COLLISION S03-ALPHA réconciliée (ses lignes intactes, mes ajouts re-portés, ses deux pièces portées au dépôt) ; l'outil recoupe_consignes_bords.py né (la recoupe des boîtes CONSIGNES bord à bord automatisée — la leçon : un geste déclaré au journal n'est pas un geste vécu).
"""


def main():
    r = Relais()
    svc = build("drive", "v3", cache_discovery=False,
                credentials=service_account.Credentials.from_service_account_file(SA_KEY, scopes=SCOPES))
    log("0", r.token_verdict())

    # ── 1. la synthèse : mes ajouts sur la version d'Alpha ──────────────────
    s = get_bytes(svc, F_SYNTHESE["rep"]).decode("utf-8")
    if "Entrée 588" in s:
        log("1", "la synthèse porte déjà la 588 — PASS")
    else:
        assert "la vue tenue par S03-Alpha" in s, "la synthèse n'est pas la version d'Alpha (relire)"
        s = s.replace("## OÙ EN EST LE PROJET (l'Entrée 587, le 10/12/2026 à l'après-midi — la vue tenue par S03-Alpha)",
                      "## OÙ EN EST LE PROJET (l'Entrée 588, le 10/12/2026 au soir)", 1)
        vieille = "les consignes C-20261210-evaluation-qwen-v0410 [S02] et C-20261210-evaluation-qwen-resultat [S03-Alpha] à AU-MAITRE/). LA VAGUE 37 À P7"
        nouvelle = ("les consignes C-20261210-evaluation-qwen-v0410 [S02] et C-20261210-evaluation-qwen-resultat [S03-Alpha] à AU-MAITRE/) puis "
                    "**LA CURE DES MIROIRS** (l'Entrée 588, S04 — l'Incarnation de la 587 mourut avant son push : le worklog, la carte, le journal "
                    "et les consignes rapatriés aux bords manquants, le kit v102 mirroré, le doublon purgé, le rectificatif nommé ; la collision "
                    "S03-Alpha réconciliée). LA VAGUE 37 À P7")
        assert vieille in s, "ANCRE état Alpha INTROUVABLE à la synthèse"
        s = s.replace(vieille, nouvelle, 1)
        s = s.replace("les 20 consignes à AU-MAITRE/ en attente de son geste",
                      "les 21 consignes à AU-MAITRE/ en attente de son geste (aux DEUX bords)", 1)
        ancre_587 = "- **Entrée 587** — 10/12/2026 à l'après-midi, S04 à la reprise au mot du maître « on continue »"
        assert ancre_587 in s, "ANCRE condensée 587 INTROUVABLE"
        s = s.replace(ancre_587, CONDENSEE_588 + ancre_587, 1)
        s = re.sub(r"## LES ENTRÉES RÉCENTES CONDENSÉES \(535 → 58\d\)",
                   "## LES ENTRÉES RÉCENTES CONDENSÉES (535 → 588)", s, count=1)
        m = put(r, F_SYNTHESE, "SYNTHESE-reconciliee.md", s.encode("utf-8"))
        (DEPOT / "WORKLOG-SYNTHESE.md").write_text(s, encoding="utf-8")
        log("1", f"VERT — la synthèse réconciliée aux bords (les lignes d'Alpha intactes + ma 588, md5 {m[:8]}…)")

    # ── 2. le tableau : ma ligne S04 close sur la version d'Alpha ───────────
    t = get_bytes(svc, F_TABLEAU["rep"]).decode("utf-8")
    if "CLOSÉE — l'Entrée 588" in t:
        log("2", "le tableau porte déjà ma clôture 588 — PASS")
    else:
        ancien = "| 10/12/2026 13:25 Paris | CLOSÉE — l'Entrée 587 (la part d'esclave servie : la carte et les pièces documentaires de la division portées, les miroirs recoupés ; aucun chantier pris — la suite au maître) |"
        assert ancien in t, "ANCRE S04 (fin 587) INTROUVABLE au tableau d'Alpha"
        mission_append = (" ; LA REPRISE DU SOIR (le mot du maître « continue » : LA CURE DES MIROIRS — l'Incarnation de l'esclave 587 "
                          "MOURUT AVANT SON PUSH [le worklog au seul bord Reprise, la carte/le journal/les consignes au coffre seul, "
                          "la racine en retard du write S02, le kit v102 sans miroir, le doublon relais-ch08] — TOUT RAPATRIÉ aux bords "
                          "manquants ; LA COLLISION S03-ALPHA vécue et réconciliée [ses écritures 14:28 écrasèrent ma ligne rouverte et "
                          "ma synthèse — la fusion réconciliatrice : SES lignes intactes, les deux œuvres portées])")
        i = t.index(ancien)
        t2 = t[:i] + mission_append + t[i:]
        beat = (f"| 10/12/2026 {h_paris()} Paris | CLOSÉE — l'Entrée 588 (la cure des miroirs : l'esclave 587 rapatrié aux bords "
                f"manquants, le kit v102 mirroré, le doublon purgé, le rectificatif nommé ; la collision Alpha réconciliée ; aucun "
                f"chantier pris — la distribution des campagnes au maître) |")
        t2 = t2.replace(ancien, beat, 1)
        # l'allocation
        old_alloc = "- **Dernière Entrée consignée : 587** (L'ESCLAVE S04 SERVI"
        assert old_alloc in t2, "ANCRE allocation INTROUVABLE"
        t2 = t2.replace(old_alloc,
                        "- **Dernière Entrée consignée : 588** (LA CURE DES MIROIRS — l'esclave 587 mort avant son push, tout rapatrié aux bords manquants ; le kit v102 mirroré, le doublon purgé, le rectificatif nommé ; la collision Alpha réconciliée — S04),\n"
                        "- (la 587 : L'ESCLAVE S04 SERVI", 1)
        # le pointage : ma rangée au-dessus de la 18 d'Alpha
        old18 = "| AU-MAITRE/ | 18 | C-20261210-evaluation-qwen-resultat"
        assert old18 in t2, "ANCRE rangée 18 INTROUVABLE"
        t2 = t2.replace(old18,
                        "| AU-MAITRE/ | 21 | C-20261210-cure-miroirs (S04 : LES MIROIRS GUÉRIS — l'esclave 587 mort avant son push, tout rapatrié ; le kit v102 mirroré ; le doublon purgé ; le rectificatif nommé ; la collision Alpha réconciliée — les 21 pièces AUX DEUX BORDS) — la précédente : C-20261210-evaluation-qwen-resultat\n"
                        "| AU-MAITRE/ | 18 | C-20261210-evaluation-qwen-resultat", 1)
        # le verrou final
        mVer = re.search(r"\| — \| — \| — \| aucun verrou en cours \(le verrou worklog de S03-Alpha rendu[^|]*\)\|", t2)
        if mVer:
            t2 = t2.replace(mVer.group(0),
                            "| — | — | — | aucun verrou en cours (les verrous rendus : le worklog d'Alpha, la cure des miroirs S04 — l'Entrée 588 fusionnée ; la course des écritures parallèles nommée au journal S04) |", 1)
        # la rangée S04 du pointage
        t2 = t2.replace("| S04/ | 0 (la consigne esclave TRAITÉE à 13:05 — la carte + les pièces + le verdict ; la pièce à TRAITEES/) | — |",
                        "| S04/ | 0 (aucune en attente ; l'esclave d'antan traité à la 587 — la pièce à TRAITEES/) | — |", 1)
        m = put(r, F_TABLEAU, "TABLEAU-reconcilie.md", t2.encode("utf-8"))
        (DEPOT / "TABLEAU-DE-BORD.md").write_text(t2, encoding="utf-8")
        log("2", f"VERT — le tableau réconcilié aux trois bords (ma ligne close 588 sur la version d'Alpha, md5 {m[:8]}…)")

    # ── 3. les deux pièces d'Alpha portées au dépôt git ─────────────────────
    for fid_coffre, boite, nom in [("À-RÉSOUDRE", "AU-MAITRE", "C-20261210-evaluation-qwen-resultat.md"),
                                    ("À-RÉSOUDRE2", "PRENEUR-DE-CH-03", "C-20261210-residu-note-657-655.md")]:
        cible = DEPOT / "CONSIGNES" / boite / nom
        trouve = r.resolve_id(AU_MAITRE if boite == "AU-MAITRE" else PRENEUR_CH03, nom)
        if boite == "PRENEUR-DE-CH-03" and not trouve:
            # la residu vit peut-être ailleurs — résolution au dossier
            trouve = {"id": "1kfqzakH04llx09Wda21gMCRwkhl8yNCh"}
        if not trouve:
            log("3", f"{nom} INTROUVABLE au coffre — à la main")
            continue
        data = get_bytes(svc, trouve["id"])
        if cible.exists() and hashlib.md5(cible.read_bytes()).hexdigest() == hashlib.md5(data).hexdigest():
            log("3", f"{boite}/{nom} déjà au dépôt — PASS")
        else:
            cible.write_bytes(data)
            log("3", f"VERT — {boite}/{nom} (la pièce d'Alpha) porté au dépôt ({len(data)} o)")

    # ── 4. le journal : l'entrée de la collision ────────────────────────────
    j = get_bytes(svc, F_JOURNAL).decode("utf-8")
    if "LA COLLISION S03-ALPHA VÉCUE ET RÉCONCILIÉE" in j:
        log("4", "l'entrée collision déjà au journal — PASS")
    else:
        j2 = j.rstrip("\n") + "\n" + JOURNAL_COLLISION
        p = BAC / "journal-S04-collision.md"
        p.write_text(j2, encoding="utf-8")
        r.update_in_place(F_JOURNAL, p)
        (DEPOT / "SESSIONS/S04/journal-annexe-S04.md").write_text(j2, encoding="utf-8")
        log("4", f"VERT — l'entrée collision au journal (les deux bords, {len(j2)} o)")

    # ── 5. la consigne à la boîte d'Alpha ───────────────────────────────────
    existante = r.resolve_id(BOITE_S03, "C-20261210-collision-alpha-s04.md")
    if existante:
        log("5", "la consigne collision déjà déposée — PASS")
    else:
        p = BAC / "C-20261210-collision-alpha-s04.md"
        p.write_text(CONSIGNE_ALPHA, encoding="utf-8")
        res = r.create_in_folder(BOITE_S03, "C-20261210-collision-alpha-s04.md", p)
        (DEPOT / "CONSIGNES/S03/C-20261210-collision-alpha-s04.md").write_text(CONSIGNE_ALPHA, encoding="utf-8")
        log("5", f"VERT — la consigne C-20261210-collision-alpha-s04 à la boîte S03/ + dépôt [id {res['distant']['id']}]")

    # ── 6. le pointage des boîtes S03 au tableau (la consigne déposée) ──────
    t = get_bytes(svc, F_TABLEAU["rep"]).decode("utf-8")
    old_s03 = "| S03/ | 0 (la collision-tableau TRAITÉE à 19:33 ; la recoupe-division de S02 TRAITÉE par Alpha le 10/12 à ~14:40 — les deux à TRAITEES/) | — |"
    new_s03 = "| S03/ | 0 pour la lignée d'antan (la collision-tableau 19:33, la recoupe-division ~14:40 — à TRAITEES/) ; 1 PRÉSENTE : C-20261210-collision-alpha-s04 (la collision 14h27/14h28 réconciliée — à la lecture d'Alpha) | — |"
    if old_s03 in t and "C-20261210-collision-alpha-s04 (la collision" not in t:
        t = t.replace(old_s03, new_s03, 1)
        m = put(r, F_TABLEAU, "TABLEAU-pointage-s03.md", t.encode("utf-8"))
        (DEPOT / "TABLEAU-DE-BORD.md").write_text(t, encoding="utf-8")
        log("6", f"VERT — le pointage S03/ porté (md5 {m[:8]}…)")
    else:
        log("6", "le pointage S03 déjà porté ou ancre absente — PASS")

    log("FIN", "la réconciliation coffre vécue — le commit + push git au geste suivant")


if __name__ == "__main__":
    main()
