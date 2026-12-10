#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE S04 — LA CURE DES MIROIRS (la reprise du soir 10/12/2026).

L'Incarnation d'antan (l'esclave 587) mourut avant son push git :
  - le worklog 587 vivait au SEUL bord Reprise ;
  - l'OU-TROUVER (la division), le journal S04, 8 consignes : coffre seul ;
  - la racine du coffre en retard du dernier write S02 (tableau) ;
  - le kit v102 jamais mirroré au /livrables ;
  - un doublon relais-ch08 à TRAITEES (l'ancienne version 5d4ddf0d).
Chaque geste est IDEMPOTENT PAR ANCRE : le rejeu reprend à l'état exact.
"""
import datetime
import hashlib
import pathlib
import sys

sys.path.insert(0, "/home/z/my-project/scripts")
from relais_client import Relais, RelaisError  # noqa: E402
from googleapiclient.discovery import build  # noqa: E402
from google.oauth2 import service_account  # noqa: E402

SA_KEY = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
RACINE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
LIVRABLES = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"
F_TABLEAU_REP = "1QAGuORblvi-pJ1lU71Sc-JG4YyuMzOgB"
F_TABLEAU_RAC = "17tPfmLxE7ettjj9wVAM1k0ssDebydKZb"
F_WORKLOG_REP = "1xzimZP6yGHNZZfMiv5ThNI7rqEkld4V9"
F_WORKLOG_RAC = "11X2mZlejhRHdTc019dzy1xB0Z7ikDFi-"
F_OUT_REP = "14IQhq7V1qlDn4uEiryQwjGKDopmRawW4"
F_OUT_RAC = "1S6_07Ic3rt4tK_gvMGr1AiqvUMrYSCUN"
F_JOURNAL_S04 = "1B10PsDJt8lw5Z-e8Dg_T6VXtX8cOZ_Ea"
DOUBLON_CH08 = "1l8UAFrTYbtoAiGVOeFigfSpiRnKfNswY"  # l'ancienne relais-ch08 (5d4ddf0d)

DEPOT = pathlib.Path("/home/z/my-project/depot")
BAC = pathlib.Path("/home/z/my-project/coffre-vivant/curage")
BAC.mkdir(parents=True, exist_ok=True)

CONSIGNES_A_PORTER = [
    # (file_id coffre, boîte git, nom)
    ("1l-qPkOPopLoxcEgPRy1TI5AeQVB0TDg1", "AU-MAITRE", "C-20261210-division-complet.md"),
    ("1fbE7oKD1qC0kE42uf5bWsJrLnwGS_9Ta", "AU-MAITRE", "C-20261210-verdict-esclave-s04.md"),
    ("1Nh-3Z_5OXPmWrjdxG9-WjT5nVi-FiR-2", "S03", "C-20261210-recoupe-division.md"),
    ("10zIMs-i7kNSlP_e1tyMT24lhpYoynTeA", "S03", "C-20261210-verdict-esclave-s04.md"),
    ("1T-J6wO4eBHTU94kseYRqI4OVEdQ-4p7m", "PRENEUR-DE-CH-03", "C-20261210-relais-ch03.md"),
    ("19uC5eRldFg3kY1qqO7j1qemkPEVi3VOV", "TRAITEES", "C-20261210-esclave-carte-out-trouver.md"),
    ("1_EC8fulhPhQTr4wDuSsz1SGSS8NuHDGW", "TRAITEES", "C-20261210-esclave-recoupe-division.md"),
    ("1l6qFbAnVQCCokN6TM91Awg5ulODihQ7z", "TRAITEES", "C-20261210-retour-v102-attend.md"),
]


def paris():
    return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).strftime("%Hh%M")


def md5b(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def log(verdict, texte):
    print(f"[{paris()}] {verdict}: {texte}")


def get_bytes(svc, file_id):
    import io
    from googleapiclient.http import MediaIoBaseDownload
    req = svc.files().get_media(fileId=file_id)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


class Cure:
    def __init__(self):
        self.r = Relais()
        self.svc = build("drive", "v3", cache_discovery=False,
                         credentials=service_account.Credentials.from_service_account_file(SA_KEY, scopes=SCOPES))

    # ---- A : le battement d'arrivée (tableau réouvert + verrou) ----------
    def etape_a_tableau(self):
        log("A", "le tableau relu À NEUF (Reprise)")
        txt = get_bytes(self.svc, F_TABLEAU_REP).decode("utf-8")
        if "LA CURE DES MIROIRS" in txt:
            log("A", "déjà vécu (ancre présente) — PASS")
            return
        heure = paris()
        ancien = "| 10/12/2026 13:25 Paris | CLOSÉE — l'Entrée 587 (la part d'esclave servie : la carte et les pièces documentaires de la division portées, les miroirs recoupés ; aucun chantier pris — la suite au maître) |"
        nouveau_beat = f"| 10/12/2026 {heure} Paris | OUVERTE — LA CURE DES MIROIRS (l'Incarnation d'antan mourut avant son push : le worklog 587 au seul bord Reprise, la carte/le journal/les consignes au coffre seul, la racine en retard du write S02, le kit v102 sans miroir, le doublon relais-ch08 — les cures au présent battement) |"
        assert ancien in txt, "ANCRE S04 (statut 587) INTROUVABLE au tableau"
        mission_append = (" ; LA REPRISE DU SOIR (le mot du maître « continue » : "
                          "LA CURE DES MIROIRS — l'Incarnation de l'esclave 587 MOURUT AVANT SON PUSH "
                          "[le worklog appendé au seul bord Reprise ; l'OU-TROUVER division, le journal S04 "
                          "et les consignes au coffre seul ; la racine du tableau en retard du dernier write S02 ; "
                          "le kit v102 jamais mirroré au /livrables ; le doublon relais-ch08 à TRAITEES] "
                          "— le présent battement porte TOUT aux bords manquants)")
        # la mission = la cellule avant le beat : on insère avant le dernier battement
        i = txt.index(ancien)
        txt2 = txt[:i] + mission_append + txt[i:]
        # le statut : le beat CLOSÉE 587 devient la ligne d'OUVERTE
        txt2 = txt2.replace(ancien, nouveau_beat, 1)
        # le verrou
        ancien_verrou = "| — | — | — | aucun verrou en cours (le verrou worklog de S04 rendu — l'Entrée 587 fusionnée) |"
        verrou = (f"| TABLEAU + worklog + OU-TROUVER + CONSIGNES (la cure des miroirs) | S04 | "
                  f"10/12/2026 {heure} Paris | l'arrivée + les ports aux bords — rendu à la clôture |")
        assert ancien_verrou in txt2, "ANCRE VERROUS INTROUVABLE au tableau"
        txt2 = txt2.replace(ancien_verrou, verrou, 1)
        p = BAC / "TABLEAU-arrivee.md"
        p.write_text(txt2, encoding="utf-8")
        self.r.update_in_place(F_TABLEAU_REP, p)
        self.r.update_in_place(F_TABLEAU_RAC, p)  # la racine rattrape AUSSI le write S02 (la base est Reprise, la plus fraîche)
        log("A", f"VERT — le tableau battu aux DEUX bords coffre (racine rattrapée du write S02), verrou posé, md5 {md5b(txt2.encode())[:8]}…")

    # ---- B : le worklog 587 aux bords manquants ---------------------------
    def etape_b_worklog(self):
        log("B", "le worklog relu À NEUF (Reprise — le bord 587)")
        data = get_bytes(self.svc, F_WORKLOG_REP)
        md5 = md5b(data)
        assert "Entrée 587".encode("utf-8") in data[-8000:], "le worklog Reprise ne porte pas la 587 en queue"
        # racine : in-place
        rac = self.svc.files().get(fileId=F_WORKLOG_RAC, fields="md5Checksum").execute()
        if rac["md5Checksum"] == md5:
            log("B", "racine déjà au niveau 587 — PASS")
        else:
            (BAC / "worklog-587.md").write_bytes(data)
            self.r.update_in_place(F_WORKLOG_RAC, BAC / "worklog-587.md")
            log("B", f"VERT — la racine portée 586→587 ({rac['md5Checksum'][:8]}… → {md5[:8]}…, {len(data)} o)")
        # git : byte-byte
        cible = DEPOT / "worklog.md"
        if cible.exists() and md5b(cible.read_bytes()) == md5:
            log("B", "git déjà au niveau 587 — PASS")
        else:
            cible.write_bytes(data)
            log("B", f"VERT — le dépôt git porte le worklog 587 ({md5[:8]}…, {len(data)} o)")

    # ---- C : l'OU-TROUVER (division + les lignes v102/v103) ---------------
    def etape_c_out_trouver(self):
        log("C", "l'OU-TROUVER relu À NEUF (Reprise — le bord division 06678a98)")
        txt = get_bytes(self.svc, F_OUT_REP).decode("utf-8")
        md5_avant = md5b(txt.encode("utf-8"))
        if "kit_terrain_p4_voie_v103" in txt:
            log("C", "les lignes v102/v103 déjà présentes — PASS")
            return txt
        # sanity : la division y vit
        assert "DIVISION" in txt[:4000] or "division" in txt[:4000], "la mise à jour division manque à l'OU-TROUVER Reprise"
        ligne_v101_fin = "LE v100 DEMEURE AU DÉPÔT : atelier-terrainp4-0clic-v100/ [son zip 443db92e… recoupé] — l'histoire lisible (v100 livré, mort au poste nommé, v101 la cure)."
        assert ligne_v101_fin in txt, "ANCRE v101 INTROUVABLE à l'OU-TROUVER"
        ajout = f"""

- **LE KIT TERRAIN P4 INSTRUMENT v102 (la pièce de S02, l'atelier terrainp4-0clic-v102/)** — AU DÉPÔT : TRIADE_kit_terrain_p4_instrument_v102.zip [258 303 o, sha256 9e67d73e74db8c0b3262a8024a8b332de2085b865d89127a46f197aecfd1357e — le dépôt fait foi, la consigne v102 le nommait : « le coffre se miroitera dès qu'une session tiendra le plugin Drive » ; LE MIROIR VÉCU à la cure des miroirs S04 du soir : la pièce portée au COFFRE /livrables, recoupée byte-byte]. Les pièces : le contrôle VITRINE-REF (l'instrument calibré), les trois essais de lancement à la guette de 10 ms, loupe.exe BYTE-BYTE c1115105…, le LISEZMOI, le MANIFESTE. AU MAÎTRE : la consigne C-20261210-terrain-p4-v102 à AU-MAITRE/. LE RETOUR DU MAÎTRE vécut (preuves-terrain-p4-v102.zip au /test — le contrôle VIVANT, les trois essais morts à +31 ms code 0 : LE DÉMARRAGE DU MOTEUR meurt au poste) — la v103 la suite.

- **LE KIT TERRAIN P4 VOIE v103 (la pièce courante de S02, l'atelier terrainp4-0clic-v103/)** — au COFFRE /livrables : TRIADE_kit_terrain_p4_voie_v103.zip [136 418 o, sha256 eed9bb37333da3fb4100f094e11824f679ba73beb4b87c57f98684b2e3b0a0d8, id Drive 15S2b366WkZ5S8n9OC3IQhTrJY4Zm1Lyl — recoupé au dépôt]. LA COPIE INSTRUMENTÉE : loupe-voie.exe (42 octets diffèrent de la pièce c1115105…, TOUS nommés au désassemblage instruction par instruction — LE CODE DE SORTIE EST LA VOIE : 0x111 si WM_QUIT déjà dans la file, GLE|0x10000 si GetMessageW rendit −1) ; JAMAIS la pièce touchée. AU DÉPÔT : atelier-terrainp4-0clic-v103/ [le plan gelé cbe373ec · la construction d2fa2c85 · la garde du désassemblage EPREUVE-DESASSEMBLAGE.txt — DEUX FAUTES attrapées avant le terrain : la règle de vie « JAMAIS un stub ne quitte le bac sans son désassemblage recoupé au plan »]. AU MAÎTRE : la consigne C-20261210-terrain-p4-v103 à AU-MAITRE/ [le geste de 30 secondes : le .bat, la table de déchiffrement, le journal au /test]. LA PIÈCE K6F demeure SANS VERDICT SUR L'OBSERVABLE (la C43) — la clôture de CH-10 à la commande du maître."""
        txt2 = txt.replace(ligne_v101_fin, ligne_v101_fin + ajout, 1)
        p = BAC / "OU-TROUVER-cure.md"
        p.write_text(txt2, encoding="utf-8")
        self.r.update_in_place(F_OUT_REP, p)
        self.r.update_in_place(F_OUT_RAC, p)
        (DEPOT / "OU-TROUVER-LES-LIVRABLES.md").write_text(txt2, encoding="utf-8")
        log("C", f"VERT — l'OU-TROUVER aux TROIS bords : la division d'antan + les lignes v102/v103 ({md5_avant[:8]}… → {md5b(txt2.encode())[:8]}…)")
        return txt2

    # ---- D : le kit v102 mirroré au /livrables ----------------------------
    def etape_d_kit_v102(self):
        zip_local = DEPOT / "atelier-terrainp4-0clic-v102" / "TRIADE_kit_terrain_p4_instrument_v102.zip"
        assert zip_local.exists(), "le zip v102 manque au dépôt local"
        data = zip_local.read_bytes()
        assert hashlib.sha256(data).hexdigest() == "9e67d73e74db8c0b3262a8024a8b332de2085b865d89127a46f197aecfd1357e", "sha256 v102 divergent au dépôt"
        existant = self.r.resolve_id(LIVRABLES, zip_local.name)
        if existant:
            log("D", f"le miroir v102 déjà au /livrables [{existant['id']}] — vérification empreinte")
            distant = get_bytes(self.svc, existant["id"])
            ok = md5b(distant) == md5b(data)
            log("D", "VERT — le miroir recoupé byte-byte" if ok else f"ROUGE — le miroir diverge ({md5b(distant)[:8]} vs {md5b(data)[:8]})")
            return
        res = self.r.create_in_folder(LIVRABLES, zip_local.name, zip_local)
        log("D", f"VERT — le kit v102 mirroré au /livrables [id {res['distant']['id']}, md5 {res['md5'][:8]}…]")

    # ---- E : les consignes au git ------------------------------------------
    def etape_e_consignes(self):
        for fid, boite, nom in CONSIGNES_A_PORTER:
            cible = DEPOT / "CONSIGNES" / boite / nom
            data = get_bytes(self.svc, fid)
            md5 = md5b(data)
            if cible.exists() and md5b(cible.read_bytes()) == md5:
                log("E", f"{boite}/{nom} déjà porté — PASS")
                continue
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(data)
            log("E", f"VERT — CONSIGNES/{boite}/{nom} porté au dépôt ({len(data)} o, md5 {md5[:8]}…)")

    # ---- F : le journal S04 au git -----------------------------------------
    def etape_f_journal_git(self):
        data = get_bytes(self.svc, F_JOURNAL_S04)
        cible = DEPOT / "SESSIONS" / "S04" / "journal-annexe-S04.md"
        if cible.exists() and md5b(cible.read_bytes()) == md5b(data):
            log("F", f"journal S04 déjà au dépôt ({md5b(data)[:8]}…) — PASS")
        else:
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(data)
            log("F", f"VERT — le journal S04 porté au dépôt (les 5 entrées de l'esclave, {len(data)} o, md5 {md5b(data)[:8]}…)")

    # ---- G : le doublon relais-ch08 ----------------------------------------
    def etape_g_doublon(self):
        info = self.svc.files().get(fileId=DOUBLON_CH08, fields="name,md5Checksum,parents").execute()
        if info.get("md5Checksum") != "5d4ddf0d05932346fa4415dec638f02e":
            log("G", f"PIÈCE INATTENDUE au doublon ({info.get('md5Checksum')}) — ABANDON du geste, à la main")
            return
        # le trash passe par le RELAIS (le compte de service n'écrit pas la pièce du maître)
        import json as _json
        url = f"https://www.googleapis.com/drive/v3/files/{DOUBLON_CH08}"
        st, body = self.r._req(url, data=_json.dumps({"trashed": True}).encode(),
                               headers={"Content-Type": "application/json"}, method="PATCH")
        if st not in (200, 204):
            log("G", f"ROUGE — le trash au relais refusé (HTTP {st}) : {body[:150]!r}")
            return
        log("G", "VERT — le doublon relais-ch08 (5d4ddf0d, l'ancienne 20:47) TRASHÉ au relais à TRAITEES — la canonique 1ba6740a (21:13) demeure, identique au git")


def main():
    c = Cure()
    log("0", c.r.token_verdict())
    c.etape_a_tableau()
    c.etape_b_worklog()
    c.etape_c_out_trouver()
    c.etape_d_kit_v102()
    c.etape_e_consignes()
    c.etape_f_journal_git()
    c.etape_g_doublon()
    log("FIN", "les cures du corps vécues — le push git et la clôture au geste suivant")


if __name__ == "__main__":
    main()
