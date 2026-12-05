# OPT-14 — LA GRILLE GELÉE (pièce de campagne)

**La source de vérité** : `scripts/opt14_grille.py`, sha256
`9bc0ce306d87c912b52039cf4772976badc0b9810d6e8cbd2173ae9c4fdad0c9` — empreinte consignée au journal append-only AVANT la première
mesure (événement « OPT-14 GRILLE FINALE GELÉE »), vérifiée identique à
l'extraction.

**Le protocole** (guide § M2'.2, kit v1.0.1) : 18 tâches — 6 localiser ·
6 éditer · 6 ajouter — sur le terrain M3-HTTP (spécifications http-01..12
+ tcp-13 de la couche I). Une boucle d'agent DÉDIÉE par tâche, au plus
3 tours ; le budget d'une tâche = la somme des `usage` natifs
(prompt_tokens + completion_tokens) de tous ses tours. Les médianes par
classe se comparent aux budgets publiés du manuscrit : localiser 627 ·
éditer 674 · ajouter 2 200 (tokens).

**Gel avant mesure** : les énoncés, réponses attendues et vérificateurs
ont été écrits une fois, AVANT la première mesure, et vérifiés contre le
texte réel des spécifications — trois énoncés initiaux piégés (faits
absents des specs) furent corrigés AVANT le gel : http-06 (Content-Length
n'existe pas dans la spec → remplacé par MAX_TETE = 8192), tcp-13
(AF_UNSPEC absent → SOCK_STREAM exigé par la spec), http-12 (aucun code
501 → la porte R10). Aucun énoncé n'a bougé après coup.

**Vérification** : un prédicat sur la réponse de l'agent (le code réel
est reproduit ci-dessous par tâche) ; une réponse d'erreur API n'est
JAMAIS verte (règle posée après le faux positif nommé D34).

---

## loc-http-02-01 — localiser · http-02
**Énoncé (verbatim)** :

> Dans la spécification http-02 (ligne de requête), quelle est la longueur MAXIMALE exacte de la cible acceptée (en octets) ? Réponds par le seul nombre, tel qu'il vit dans le texte de la couche I.
**Attendu** : 2048
**Vérificateur (code réel)** : `"2048" in r and "2049" not in r`

---
## loc-http-05-02 — localiser · http-05
**Énoncé (verbatim)** :

> Dans http-05 (nombre décimal borné), quel verdict (le numéro exact) est rendu pour un nombre qui déborde 0xFFFFFFFF ? Une ligne : le numéro seul.
**Attendu** : 4
**Vérificateur (code réel)** : `r.strip().splitlines()[0].strip().rstrip(".") == "4"`

---
## loc-http-07-03 — localiser · http-07
**Énoncé (verbatim)** :

> Dans http-07 (autorité), quand le port est ABSENT et que le port par défaut vaut 0 (port EXIGÉ, tunnel CONNECT), quel verdict le bloc rend-il ? Le numéro seul.
**Attendu** : 2
**Vérificateur (code réel)** : `r.strip().splitlines()[0].strip().rstrip(".") == "2"`

---
## loc-http-01-04 — localiser · http-01
**Énoncé (verbatim)** :

> Dans http-01 (ligne), sur verdict « ligne complète », QUELS registres de sortie portent la longueur utile et le curseur suivant ? Réponds au format strict : rdx=<longueur> r8=<curseur> — remplace <longueur> et <curseur> par le nom du registre correspondant (une seule ligne).
**Attendu** : rdx=rdx r8=r8
**Vérificateur (code réel)** : `"rdx=rdx" in r.replace(" ", "") and "r8=r8" in r.replace(" ", "")`

---
## loc-http-06-05 — localiser · http-06
**Énoncé (verbatim)** :

> Dans http-06 (tête), quelle est la limite MAX_TETE en octets (le nombre exact tel que dans la spécification) ? Le nombre seul.
**Attendu** : 8192
**Vérificateur (code réel)** : `"8192" in r and "8193" not in r`

---
## loc-http-08-06 — localiser · http-08
**Énoncé (verbatim)** :

> Dans http-08 (cible), une forme ABSOLUE sans chemin (« http://hote ») rend le chemin par défaut. QUOI exactlement, et de quelle longueur ? Format : « <chaîne> (longueur <n>) ».
**Attendu** : / (longueur 1)
**Vérificateur (code réel)** : `"/" in r and ("1" in r)`

---
## édi-http-02-07 — éditer · http-02
**Énoncé (verbatim)** :

> Corrige CETTE phrase de contrat (une seule ligne fausse dedans) : « pre P3 r8d contient l'enum de la méthode (GET=1 … CONNECT=7). » Retourne la phrase corrigée complète, rien d'autre.
**Attendu** : CONNECT=8
**Vérificateur (code réel)** : `"CONNECT=8" in r`

---
## édi-http-05-08 — éditer · http-05
**Énoncé (verbatim)** :

> Corrige cette ligne de notation x86-64 (la constante est fausse) : «         cmp eax, 0x50545449   ; 'http' little-endian » — la constante du mot MINUSCULE 'http' (h=0x68, t=0x74, t=0x74, p=0x70) en little-endian. Retourne la ligne corrigée seule.
**Attendu** : 0x70747468
**Vérificateur (code réel)** : `"0x70747468" in r.lower()`

---
## édi-http-07-09 — éditer · http-07
**Énoncé (verbatim)** :

> Cette phrase de la couche I est fausse sur un point : « la valeur du port est testée ≤ 65535 AVANT publication ». Le texte de la spéc exige aussi une borne sur le NOMBRE DE CHIFFRES. Réécris la phrase en y intégrant cette borne (le nombre exact de la spécification). Une phrase, rien d'autre.
**Attendu** : 5 chiffres
**Vérificateur (code réel)** : `"5" in r and "65535" in r`

---
## édi-http-08-10 — éditer · http-08
**Énoncé (verbatim)** :

> Corrige le commentaire de cette instruction (l'offset est faux) : «         cmp word ptr [r10 + 4], 0x2f2f  ; // suit directement http » — dans « http:// », QUEL caractère occupe l'offset 4 ? Retourne le commentaire corrigé seul.
**Attendu** : ':'
**Vérificateur (code réel)** : `"0x2f3a" in r or "': '" in r or ":" in r or "deux-points" in r`

---
## édi-http-04-11 — éditer · http-04
**Énoncé (verbatim)** :

> Dans http-04 (recherche d'en-tête), une ligne d'en-tête est « invalide » quand sa structure même viole le contrat http-03. La phrase suivante confond deux verdicts : « une ligne incomplète (pas de CRLF final) rend absent (verdict 1) ». Quel verdict rend-elle VRAIMENT ? Retourne la phrase corrigée avec le bon numéro.
**Attendu** : verdict 2
**Vérificateur (code réel)** : `"2" in r`

---
## édi-tcp-13-12 — éditer · tcp-13
**Énoncé (verbatim)** :

> Dans tcp-13 (connexion sortante), le hint de getaddrinfo est posé en pile. Cette ligne est fausse : « hints.ai_socktype = SOCK_DGRAM ». La spécification exige un flux connecté. Réécris la ligne avec la bonne constante (le nom exact).
**Attendu** : SOCK_STREAM
**Vérificateur (code réel)** : `"SOCK_STREAM" in r.upper()`

---
## ajo-http-01-13 — ajouter · http-01
**Énoncé (verbatim)** :

> Écris (de ton cru, style couche I) la clause post Q3 de http-01 pour le cas « ligne incomplète » : 3 lignes maximum, format : « Q<n> <état> → <effet sur rax/rdx/r8> ». La clause doit dire QUEL verdict et QUELS registres restent intacts.
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `"rax" in r and ("1" in r or "verdict" in r.lower())`

---
## ajo-http-02-14 — ajouter · http-02
**Énoncé (verbatim)** :

> Ajoute (de ton cru, style notation WYSIWYG keystone) la séquence x86-64 qui teste si le premier octet d'un span pointé par r10 vaut 0x2F ('/') : 3 lignes d'assemblage maximum, syntaxe Intel, la plus compacte.
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `"cmp" in r and "0x2F" in r.upper().replace("0X2F", "0x2F")`

---
## ajo-http-05-15 — ajouter · http-05
**Énoncé (verbatim)** :

> Écris la clause inv (invariant) manquante de http-05 : « I<n> sur tout verdict non nul, <registre> reste inchangé (= la longueur d'entrée) ». Une ligne, le registre exact.
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `"rdx" in r.lower() or "edx" in r.lower()`

---
## ajo-http-07-16 — ajouter · http-07
**Énoncé (verbatim)** :

> Ajoute (style couche I) la clause Q2 de http-07 pour le cas « crochets VIDES » (autorité « [] » avec ou sans port) : une ligne : quel verdict ?
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `"1" in r`

---
## ajo-http-10-17 — ajouter · http-10
**Énoncé (verbatim)** :

> Dans http-10 (session), une réponse 431 (champs d'en-tête trop grands) doit être générée. Écris (style notation) les DEUX instructions qui posent rax = 431 puis sautent à l'étiquette .reponse — syntaxe Intel.
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `"431" in r and ("jmp" in r.lower() or "je" in r.lower())`

---
## ajo-http-12-18 — ajouter · http-12
**Énoncé (verbatim)** :

> Écris (style couche I, 2 lignes max) la règle de la porte R10 de http-12 : QUE vérifie-t-elle AVANT tout effet réseau, et sur quels blocs ? Une phrase.
**Attendu** : *(tâche de production : vérification par critères, pas par réponse exacte)*
**Vérificateur (code réel)** : `("int" in r.lower() or "scell" in r.lower() or "empreinte" in r.lower()) and "r10" in r.lower()`

---

---

*Les résultats mesurés sur cette grille : `opt14_resultats.json` (16/18
verts ; médianes localiser 1558 · éditer 2486 · ajouter 1443 ; total
38 026 tokens). Les écarts de montage nommés au journal : première passe
invalidée (spec absente du contexte), erreurs API retentées, faux positif
de prédicat corrigé.*
