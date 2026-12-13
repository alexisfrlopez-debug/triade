# scripts/retex-vlmc — les huit propositions du retour d'expérience, implémentées

> Session S01 VoixLocale-MC (2026-12-14) : le premier recodage complet d'un
> moteur applicatif réel sous TRIADE (22 blocs `x86-64-linux-elf64`, ~7 500
> octets, différentielle 3 000+, fuzz 15 000 sans signal) a produit treize
> défauts attrapés et huit propositions — `voixlocale-mc/docs/RETOUR-EXPERIENCE-TRIADE.md`.
> Le développeur a commandé leur implémentation le 14/12/2026
> (« je veux que tu implémentes dans Triade les propositions d'amélioration ») :
> consignée D290–D297, spécification v0.16.0, manuel agent v0.4.1, kit v1.4.0.

## Le tableau de bord des huit propositions

| # | Proposition | Où elle vit | Contrôle exécutable |
|---|---|---|---|
| P1 | Tableau des pièges de convention x86-64 | manuel agent v0.4.1 § 7.6 | `pieges_convention.py --self-test` (6/6) |
| P2 | Disposition mémoire contractuelle unique | spécification v0.16.0 § 16 (9e livrable de la fiche) | la référence vécue : `voixlocale-mc/outils/manifeste.py` (audit de traçabilité) |
| P3 | Couverture de spécification mécanique | spécification v0.16.0 § 2.2 (refus de build) | `couverture_spec.py --self-test` (2/2) |
| P4 | « Le recodage comme audit » | manuel agent v0.4.1 § 6 | les trois défauts vitrine consignés au journal du projet-fils (la preuve par l'exemple) |
| P5 | Surface de la porte R10 | spécification v0.16.0 § 8.6 (a, b, c) | falsification de la porte (vécue 3× au recodage, refus nommés 71/72) |
| P6 | Complétude + déterminisme du round-trip | manuel agent v0.4.1 § 6 | `roundtrip_notation.py --self-test` (3/3) + `--self-test-live` |
| P7 | Traceur du kit de terrain du profil | spécification v0.16.0 § 13.6 | `cc traceur_profil.c -o traceur` (aucune dépendance) |
| P8 | Compteur de cristallisation persisté | spécification v0.16.0 § 9 (frag-prf) | `compteur_cristallisation.py --self-test` (5/5) |

## Les contrôles, un par un

### pieges_convention.py (P1)

```bash
python3 pieges_convention.py --self-test                    # 6/6
python3 pieges_convention.py notation/                       # liste les candidats
python3 pieges_convention.py notation/ --strict              # exit 1 si candidats
```

Détecte par motifs : prolongement par zéro (`mov eax, -1`), argument AL
détruit (`xor eax, eax` avant lecture de `al`), slot de pile de largeur
discordante (écrit dword, relu qword), échelle SIB hors {1,2,4,8}, aliasing
32/64 (écriture de `edx` sur un `rdx` vivant). C'est un linter à motifs sans
analyse de vivacité : sur un corpus réel il nomme des CANDIDATS à trier
(le corpus VoixLocale-MC — différentiellement vert — en produit une poignée
de coïncidences) ; le sixième piège (borne de boucle en registre
callee-saved) est une règle de revue, hors de portée du linter.

### roundtrip_notation.py (P6)

```bash
python3 roundtrip_notation.py verifier bloc.s
python3 roundtrip_notation.py tous-verifier notation/
python3 roundtrip_notation.py --self-test                    # 3/3, sans keystone
python3 roundtrip_notation.py --self-test-live               # avec keystone/capstone
```

Trois contrôles : **complétude de comptage** (le désassemblage rend autant
d'instructions que la notation en déclare — une ligne jetée en silence par
l'assembleur est un refus, le défaut ent-01 vécu) ; **complétude de
couverture** (la longueur est couverte exactement) ; **déterminisme** (deux
assemblages avec moteurs neufs, octets identiques — l'état fuyant de Keystone
est écarté). Sans keystone/capstone : SKIP honnête (exit 77), jamais un vert.

### couverture_spec.py (P3)

```bash
python3 couverture_spec.py --self-test                      # 2/2
python3 couverture_spec.py I/                                # la vraie couche I
```

Chaque post-condition (Qn), invariant (In), cas d'échec (En) doit être
référencé PAR IDENTIFIANT dans au moins un vecteur (Vn) — la liaison s'écrit
dans la spécification (« verrouille Q2 », « rejette E1 ») et le contrôle la
lit ; un vecteur qui ne référence rien est orphelin. Contre le corpus
VoixLocale-MC (rédigé sous la discipline v0.15, sans liaison explicite), il
nomme les trous — c'est exactement l'écart que le défaut 10 a révélé : le
fractionnement > 300 manquait à l'oracle ET au binaire, 15 000 cas verts.

### traceur_profil.c (P7)

```bash
cc traceur_profil.c -o traceur
./traceur <offset_hex> <binaire> [args...] [--hits N] [--peek rdx+8]
```

Breakpoint par offset depuis la base de l'image (PIE), dump des 16 registres
généralistes à chaque déclenchement, lectures de mémoire configurables
(`--peek REG+HEX`), pas-à-pas avec re-pose du piège. La variante « porte
neutre » se compile hors de l'artefact de production — tracer à travers R10
n'affaiblit jamais le livrable. Référence vécue :
`voixlocale-mc/outils/debug/traceur.c`.

### compteur_cristallisation.py (P8)

```bash
python3 compteur_cristallisation.py verifier b7f3a9,ae21c8 python3 carte.py verrou 10
python3 compteur_cristallisation.py etat
python3 compteur_cristallisation.py immutabiliser b7f3a9,ae21c8
python3 compteur_cristallisation.py --self-test               # 5/5
```

Un tour VERT incrémente, un tour ROUGE n'incrémente rien, le compteur
plafonne au seuil (10 par défaut) : cristallisé = immuable, il ne compte
plus. `immutabiliser` n'accorde l'état que par fait de compteur. Dans un
vrai projet, l'état vit dans frag-prf ; ici il vit dans un JSON autonome —
l'instrument est le même.

## Ce que la session a mesuré

- notation VoixLocale-MC : 22/22 round-trips verts avec les contrôles
  complétude + déterminisme activés (`roundtrip_notation.py tous-verifier`) ;
- différentielle 500/500 verts, conformité profil VERTE (porte + fuzz 2 000
  sans signal) — re-vérifié à l'implémentation ;
- reconstruction byte-exacte : `constructeur.py` redonne l'artefact scellé
  v0.1.0, sha256 `fbff035a4d6a5e4f…c460c`.
