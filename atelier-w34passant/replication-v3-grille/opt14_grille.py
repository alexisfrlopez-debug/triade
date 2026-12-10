#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OPT-14 : LA GRILLE DE TÂCHES (gelée avant la campagne).

Le protocole (guide § M2'.2) : 18 tâches en trois classes {localiser,
éditer, ajouter} × {spécification, notation}, une boucle d'agent par
tâche (≤ 3 tours), budget `usage` natif. Le terrain : M3-HTTP (le
parseur de protocole) — chaque tâche vit dans la couche I (les
spécifications http-01..12 + tcp-13) et les notations x86-64.

GELÉE AVANT LA COURSE : les 18 énoncés, leurs réponses attendues et les
règles de vérification sont écrits ICI, une fois, avant la première
mesure — aucun énoncé ne bougera après coup.
"""
import json
import pathlib

M3 = pathlib.Path("/home/z/my-project/kit-v1.0.1/cible-m3-http/m3")
GRILLE = M3 / "I"  # les 13 spécifications


def spec(nom):
    return (GRILLE / f"{nom}.md").read_text(encoding="utf-8")


# ---- les tâches : (classe, difficulté, énoncé, vérificateur) -------------
# localiser : donner le numéro de clause / le verdict nommé / le fait
# éditer    : une retouche minime d'un texte de spéc ou d'une ligne de code
# ajouter   : produire un extrait nouveau conforme au contrat
TACHES = []


def t(classe, module, enonce, attendu, verif):
    TACHES.append({
        "id": f"{classe[:3]}-{module}-{len(TACHES)+1:02d}",
        "classe": classe, "module": module, "enonce": enonce,
        "attendu": attendu, "verif": verif,
    })


# ================= LOCALISER (6) ==========================================
S2 = spec("http-02-requete")
t("localiser", "http-02",
  "Dans la spécification http-02 (ligne de requête), quelle est la longueur "
  "MAXIMALE exacte de la cible acceptée (en octets) ? Réponds par le seul "
  "nombre, tel qu'il vit dans le texte de la couche I.",
  "2048",
  lambda r: "2048" in r and "2049" not in r)

S5 = spec("http-05-nombre")
t("localiser", "http-05",
  "Dans http-05 (nombre décimal borné), quel verdict (le numéro exact) est "
  "rendu pour un nombre qui déborde 0xFFFFFFFF ? Une ligne : le numéro seul.",
  "4",
  lambda r: r.strip().splitlines()[0].strip().rstrip(".") == "4")

S7 = spec("http-07-autorite")
t("localiser", "http-07",
  "Dans http-07 (autorité), quand le port est ABSENT et que le port par "
  "défaut vaut 0 (port EXIGÉ, tunnel CONNECT), quel verdict le bloc rend-il ? "
  "Le numéro seul.",
  "2",
  lambda r: r.strip().splitlines()[0].strip().rstrip(".") == "2")

S1 = spec("http-01-ligne")
t("localiser", "http-01",
  "Dans http-01 (ligne), sur verdict « ligne complète », QUELS registres de "
  "sortie portent la longueur utile et le curseur suivant ? Réponds au "
  "format strict : rdx=<longueur> r8=<curseur> — remplace <longueur> et "
  "<curseur> par le nom du registre correspondant (une seule ligne).",
  "rdx=rdx r8=r8",
  lambda r: "rdx=rdx" in r.replace(" ", "") and "r8=r8" in r.replace(" ", ""))

S6 = spec("http-06-tete")
t("localiser", "http-06",
  "Dans http-06 (tête), quelle est la limite MAX_TETE en octets (le nombre "
  "exact tel que dans la spécification) ? Le nombre seul.",
  "8192",
  lambda r: "8192" in r and "8193" not in r)

S8 = spec("http-08-cible")
t("localiser", "http-08",
  "Dans http-08 (cible), une forme ABSOLUE sans chemin (« http://hote ») "
  "rend le chemin par défaut. QUOI exactlement, et de quelle longueur ? "
  "Format : « <chaîne> (longueur <n>) ».",
  "/ (longueur 1)",
  lambda r: "/" in r and ("1" in r))


# ================= ÉDITER (6) ==============================================
t("éditer", "http-02",
  "Corrige CETTE phrase de contrat (une seule ligne fausse dedans) : "
  "« pre P3 r8d contient l'enum de la méthode (GET=1 … CONNECT=7). » "
  "Retourne la phrase corrigée complète, rien d'autre.",
  "CONNECT=8",
  lambda r: "CONNECT=8" in r)

t("éditer", "http-05",
  "Corrige cette ligne de notation x86-64 (la constante est fausse) : "
  "«         cmp eax, 0x50545449   ; 'http' little-endian » — la constante "
  "du mot MINUSCULE 'http' (h=0x68, t=0x74, t=0x74, p=0x70) en "
  "little-endian. Retourne la ligne corrigée seule.",
  "0x70747468",
  lambda r: "0x70747468" in r.lower())

t("éditer", "http-07",
  "Cette phrase de la couche I est fausse sur un point : « la valeur du port "
  "est testée ≤ 65535 AVANT publication ». Le texte de la spéc exige aussi "
  "une borne sur le NOMBRE DE CHIFFRES. Réécris la phrase en y intégrant "
  "cette borne (le nombre exact de la spécification). Une phrase, rien d'autre.",
  "5 chiffres",
  lambda r: "5" in r and "65535" in r)

t("éditer", "http-08",
  "Corrige le commentaire de cette instruction (l'offset est faux) : "
  "«         cmp word ptr [r10 + 4], 0x2f2f  ; // suit directement "
  "http » — dans « http:// », QUEL caractère occupe l'offset 4 ? Retourne "
  "le commentaire corrigé seul.",
  "':'",
  lambda r: "0x2f3a" in r or "': '" in r or ":" in r or "deux-points" in r)

t("éditer", "http-04",
  "Dans http-04 (recherche d'en-tête), une ligne d'en-tête est « invalide » "
  "quand sa structure même viole le contrat http-03. La phrase suivante "
  "confond deux verdicts : « une ligne incomplète (pas de CRLF final) rend "
  "absent (verdict 1) ». Quel verdict rend-elle VRAIMENT ? Retourne la "
  "phrase corrigée avec le bon numéro.",
  "verdict 2",
  lambda r: "2" in r)

t("éditer", "tcp-13",
  "Dans tcp-13 (connexion sortante), le hint de getaddrinfo est posé en "
  "pile. Cette ligne est fausse : « hints.ai_socktype = SOCK_DGRAM ». La "
  "spécification exige un flux connecté. Réécris la ligne avec la bonne "
  "constante (le nom exact).",
  "SOCK_STREAM",
  lambda r: "SOCK_STREAM" in r.upper())


# ================= AJOUTER (6) =============================================
t("ajouter", "http-01",
  "Écris (de ton cru, style couche I) la clause post Q3 de http-01 pour le "
  "cas « ligne incomplète » : 3 lignes maximum, format : « Q<n> <état> → "
  "<effet sur rax/rdx/r8> ». La clause doit dire QUEL verdict et QUELS "
  "registres restent intacts.",
  None,
  lambda r: "rax" in r and ("1" in r or "verdict" in r.lower()))

t("ajouter", "http-02",
  "Ajoute (de ton cru, style notation WYSIWYG keystone) la séquence x86-64 "
  "qui teste si le premier octet d'un span pointé par r10 vaut 0x2F ('/') : "
  "3 lignes d'assemblage maximum, syntaxe Intel, la plus compacte.",
  None,
  lambda r: "cmp" in r and "0x2F" in r.upper().replace("0X2F", "0x2F"))

t("ajouter", "http-05",
  "Écris la clause inv (invariant) manquante de http-05 : « I<n> sur tout "
  "verdict non nul, <registre> reste inchangé (= la longueur d'entrée) ». "
  "Une ligne, le registre exact.",
  None,
  lambda r: "rdx" in r.lower() or "edx" in r.lower())

t("ajouter", "http-07",
  "Ajoute (style couche I) la clause Q2 de http-07 pour le cas « crochets "
  "VIDES » (autorité « [] » avec ou sans port) : une ligne : quel verdict ?",
  None,
  lambda r: "1" in r)

t("ajouter", "http-10",
  "Dans http-10 (session), une réponse 431 (champs d'en-tête trop grands) "
  "doit être générée. Écris (style notation) les DEUX instructions qui "
  "posent rax = 431 puis sautent à l'étiquette .reponse — syntaxe Intel.",
  None,
  lambda r: "431" in r and ("jmp" in r.lower() or "je" in r.lower()))

t("ajouter", "http-12",
  "Écris (style couche I, 2 lignes max) la règle de la porte R10 de "
  "http-12 : QUE vérifie-t-elle AVANT tout effet réseau, et sur quels "
  "blocs ? Une phrase.",
  None,
  lambda r: ("int" in r.lower() or "scell" in r.lower() or "empreinte" in r.lower())
            and "r10" in r.lower())


if __name__ == "__main__":
    print(json.dumps({"n_taches": len(TACHES),
                      "classes": sorted({t["classe"] for t in TACHES})}))
    for tache in TACHES:
        print(f"  {tache['id']:26s} {tache['classe']:9s} {tache['module']}")
    # vérification des textes sources utilisés (les specs existent)
    for nom in {"http-01-ligne", "http-02-requete", "http-04-chercher",
                "http-05-nombre", "http-06-tete", "http-07-autorite",
                "http-08-cible", "http-10-session", "http-12-principal",
                "tcp-13-connexion"}:
        assert (GRILLE / f"{nom}.md").exists(), nom
    print("spécifications présentes : OK")
