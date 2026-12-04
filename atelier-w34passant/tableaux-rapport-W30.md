# LES TABLEAUX DU RAPPORT DE RÉPLICATION — recomposés du journal (zéro main)

## L'installation (M0')
| machine | python | unicorn | keystone |
|---|---|---|---|
| Linux x86_64 (kernel 5.10.134, glibc 2.41, gcc 14.2.0) | 3.12.16 | 2.1.4 | 0.9.2 |

## LES COURSES DE L'ORACLE (les graines AVANT, les empreintes APRÈS)
| graine | volume | total_cas | empreinte |
|---|---|---|---|
| 20261201 | reduit | 6156 | c82fa518152c9e59 |

## LES NOTATIONS (M1') — le round-trip et le verdict au juge
| module | round-trip | verdict |
|---|---|---|
| http-01 | 100 % (R5 scellé) | ROUGE — juge : incomplet (0,19,60) != (1,41,39) — chemin .incomplet fautif (rdx/r8 publiés à tort) |
| http-02 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-03 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-04 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-05 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-06 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-07 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |
| http-08 | 100 % (R5 scellé) | NON JUGÉ — budget temps épuisé avant la course |

**0/8 modules verts au juge.**

## LES NOTES DE PARCOURS (jamais rétrodatées)
- M0' — installation des prérequis : unicorn 2.1.4, keystone 0.9.2, capstone 5.0.9, pefile 2024.8.26, pynacl 1.6.2. Versions identiques aux versions éprouvées au bac (unicorn 2.1.4, keystone, capstone).
- M0' TERMINÉ — l'autotest du κ : VERT (quatre accords exacts par construction + la garde n≥50) ; l'oracle de référence à la graine 20261201 : 6156 cas verts, empreinte c82fa518152c9e59 — IDENTIQUE au bac de génération. Installation bonne, parcours M0' bouclé en des minutes comme au bac.
- M1' — lecture des huit spécifications couche I (http-01..08) de cible-m3-http/m3/I/ : contrats P/Q/I/E relevés module par module. Le moteur de l'oracle (oracle_m3.py, modèles ref_* et suites suite_http*) et le layout (layout.py : slots RVA, table des méthodes 0x2410, chaîne / 0x24D0) sont lus ; les notations de référence notation/*.asm ne SONT PAS consultées (l'ordre du parcours l'interdit avant d'avoir écrit les miennes).
- M1' ÉTAT AU TERMINE DU BUDGET : les HUIT notations http-01..08 sont écrites de la couche I (brouillons à labels → générateur deux-passes → notations scellées WYSIWYG en adresses VA) et scellées round-trip EXACT 100 % (R5). Le juge oracle a commencé : http-01 ROUGE nommé (verdict incomplet publie rdx/r8 à tort), les sept suites suivantes NON COURUES (budget). M2' NON ATTEINT (coûts OPT-14, double annotation F/L, second annotateur) — CIBLES MANQUÉES MANQUÉES, jamais habillées. Suite possible : corriger .incomplet de http-01 (publier rdx=longueur entrée, r8=curseur entrée inchangés), relancer scripts/diagnostic_suites.py module par module.

**LE JOURNAL : 14 événements — installation 1 · notation 8 · note 4 · oracle 1**
