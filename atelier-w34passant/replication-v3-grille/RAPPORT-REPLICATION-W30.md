# LE RAPPORT DE RÉPLICATION — APPEND-ONLY (W30REPLICATION, l'Axe 1)

## L'IDENTITÉ DE LA RÉPLICATION

- réplicateur : ZCode (agent autonome, indépendant du développeur original) ;
- machine : Linux x86_64 — kernel 5.10.134, glibc 2.41, gcc 14.2.0, Python 3.12.16 ;
- versions : unicorn 2.1.4 · keystone 0.9.2 · capstone 5.0.9 · pefile 2024.8.26 · pynacl 1.6.2 ;
- dates : M0' le 2026-12-04 · M1' le 2026-12-04 (interrompu au budget) · reprise M1'/M2' le 2026-12-04 (2e séance, kit v1.0.1) · OPT-14 + double annotation le 2026-12-04 (3e séance, séance dédiée) ;
- application cible : M3-HTTP (le parseur de protocole — l'AUTRE domaine) ;
- agent LLM : famille GLM (zgo/glm-5.3) — développement conduit en direct, le
  protocole OPT-14 de mesure de coûts n'a PAS pu être exécuté (cf. écarts).

## LES JALONS

- M0' (½ jour) : TERMINÉ — l'installation + la course de l'oracle de
  référence : **6 156 cas verts, empreinte c82fa518152c9e59** à la graine
  20261201 (IDENTIQUE au bac de génération — l'installation est bonne) ;
  l'autotest du κ de Cohen : **VERT** (quatre accords exacts par
  construction + la garde n ≥ 50). Bouclé en des minutes, comme au bac.
- M1' (2 jours) : TERMINÉ (2e séance) — les huit notations http-01..08
  écrites de la couche I seule, scellées round-trip EXACT 100 % (R5),
  régénérées par outils/auteur.py (route documentée en v1.0.1) et TOUTES
  VERTES au juge au volume complet ; 15+ fautes nommées et corrigées au
  fil du juge (offsets de table, ancre IMAGE, collisions de registres,
  pile déséquilibrée, lecture 4 octets sur 3, compactions D8).
- M2' (1-2 jours) : LE JUGE EST BOUCLÉ (2e séance) — les HUIT modules
  http-01..08 VERTS au volume complet (graine 1 : 20 000/20 000/20 000/
  15 000/20 000/20 000/15 000/15 000 cas) ; le build officiel
  build_m3.py --graine 20261201 --volume reduit : R5 100 % sur les 13
  blocs, 545 verrous structurels, oracle 6 156 cas verts, empreinte
  c82fa518152c9e59 — IDENTIQUE au bac de génération ; proxy.exe scellé
  (sha256 668c3b4478f4187f5e15987b9a5a848e1f5810bb1f70f5fccde0c182c51fc243).
  OPT-14 ET LA DOUBLE ANNOTATION ONT EU LEUR SÉANCE DÉDIÉE (3e séance) :
  - OPT-14 : grille de 18 tâches GELÉE avant mesure (sha256 9bc0ce30…,
    énoncés vérifiés contre les specs ; trois énoncés piégés corrigés
    AVANT le gel), une boucle ≤ 3 tours par tâche, budget `usage` natif.
    Première passe INVALIDÉE par écart nommé (pas de spec en contexte :
    l'agent répondait de mémoire) et rejouée avec le contexte. RÉSULTATS
    (16/18 verts) : localiser médiane 1558 tokens vs 627 publié (×2,5) ·
    éditer 2486 vs 674 (×3,7 ; 4/6 verts — deux échecs réels de l'agent) ·
    ajouter 1443 vs 2 200 (×0,66, SOUS le budget) ; total 38 026 tokens.
    L'ÉCART EST LA DONNÉE : le terrain M3-HTTP coûte plus cher à
    localiser/éditer que Loupe (specs longues, contrats verrouillés) mais
    MOINS à ajouter (clauses stéréotypées de couche I).
  - DOUBLE ANNOTATION F/L : registre de 35 défauts VÉCUS (D01-D35, extraits
    du journal, jamais reconstruits) ; codage laboratoire ann1.csv (loi du
    un, motivations en pièce séparée) ; second annotateur INDÉPENDANT
    (glm-4-plus : grille + consignes + registre SEULS, jamais ann1).
    κ = +0,3144 (po = 0,429, pe = 0,167) sur n = 35 : LA RÈGLE NE SE REND
    PAS (n < 50 — le calculateur le refuse, codé) : κ consigné, verdict
    en attente de n ≥ 50. Arbitrage des 20 litiges couru (pièce séparée) :
    8 suivent ann1, 9 ann2, 3 sans verdict ; frontière L1/L2 réellement
    ambiguë — motivation d'amendement RASSEMBLÉE mais suspendue à la passe
    complète (aucun κ recalculé sur annotations retouchées).

## LES TABLEAUX (générés — la commande exacte :
`python3 extraire_journal.py journal-replication.jsonl` — sortie collée TELLE QUELLE)

# LES TABLEAUX DU RAPPORT DE RÉPLICATION — recomposés du journal (zéro main)

## L'installation (M0')
| machine | python | unicorn | keystone |
|---|---|---|---|
| Linux x86_64 (kernel 5.10.134, glibc 2.41, gcc 14.2.0) | 3.12.16 | 2.1.4 | 0.9.2 |

## LES COURSES DE L'ORACLE (les graines AVANT, les empreintes APRÈS)
| graine | volume | total_cas | empreinte |
|---|---|---|---|
| 20261201 | reduit | 6156 | c82fa518152c9e59 |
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
| http-01 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-02 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-03 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-04 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-05 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-06 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-07 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |
| http-08 | 100 % (R5 scellé) | VERT au volume complet (graine 1) |

**8/16 modules verts au juge.**

## LES NOTES DE PARCOURS (jamais rétrodatées)
- M0' — installation des prérequis : unicorn 2.1.4, keystone 0.9.2, capstone 5.0.9, pefile 2024.8.26, pynacl 1.6.2. Versions identiques aux versions éprouvées au bac (unicorn 2.1.4, keystone, capstone).
- M0' TERMINÉ — l'autotest du κ : VERT (quatre accords exacts par construction + la garde n≥50) ; l'oracle de référence à la graine 20261201 : 6156 cas verts, empreinte c82fa518152c9e59 — IDENTIQUE au bac de génération. Installation bonne, parcours M0' bouclé en des minutes comme au bac.
- M1' — lecture des huit spécifications couche I (http-01..08) de cible-m3-http/m3/I/ : contrats P/Q/I/E relevés module par module. Le moteur de l'oracle (oracle_m3.py, modèles ref_* et suites suite_http*) et le layout (layout.py : slots RVA, table des méthodes 0x2410, chaîne / 0x24D0) sont lus ; les notations de référence notation/*.asm ne SONT PAS consultées (l'ordre du parcours l'interdit avant d'avoir écrit les miennes).
- M1' ÉTAT AU TERMINE DU BUDGET : les HUIT notations http-01..08 sont écrites de la couche I (brouillons à labels → générateur deux-passes → notations scellées WYSIWYG en adresses VA) et scellées round-trip EXACT 100 % (R5). Le juge oracle a commencé : http-01 ROUGE nommé (verdict incomplet publie rdx/r8 à tort), les sept suites suivantes NON COURUES (budget). M2' NON ATTEINT (coûts OPT-14, double annotation F/L, second annotateur) — CIBLES MANQUÉES MANQUÉES, jamais habillées. Suite possible : corriger .incomplet de http-01 (publier rdx=longueur entrée, r8=curseur entrée inchangés), relancer scripts/diagnostic_suites.py module par module.
- REPRISE DE SÉANCE (kit v1.0.1 reçu) — le sandbox a été recyclé : les paquets Python avaient disparu, réinstallation (unicorn 2.1.4, keystone-engine 0.9.2, capstone 5.0.7 — NB : 5.0.7 aujourd'hui contre 5.0.9 à la première séance, l'oracle rend identique —, pefile 2024.8.26, pynacl 1.6.2). Les deux témoins M0' rejoués sur le kit corrigé : autotest κ VERT ; oracle de référence graine 20261201 volume reduit : 6156 cas verts, empreinte c82fa518152c9e59 — IDENTIQUE au bac de génération, en 0,87 s (la machine du jour est rapide).
- Écart d'environnement NOMMÉ : capstone s'installe en bindings 5.0.7 (lib native 5.0) sur ce poste — pip annonce 5.0.9 mais import capstone rend 5.0.7 ; unicorn 2.1.4, keystone 0.9.2, pefile 2024.8.26, pynacl 1.6.2 identiques à la première séance. Vérification fonctionnelle : le round-trip R5 des notations LIVRÉES passe (385/385 instructions sur http-10) et l'oracle de référence rend l'empreinte EXACTE c82fa518152c9e59 (6156 cas verts) — la divergence de version capstone est sans effet sur le juge ; elle est nommée ici au rapport.
- M1'/M2' reprise — la révision des huit brouillons a nommé et corrigé des fautes que la première séance n'avait pas pu juger (le juge y fut coupé au budget) : http-01 fin de balayage = rdx utile (P2 : longueur UTILE absolue, l'ancienne version lisait « longueur restante » et balayait au-delà de la fin) + .incomplet laisse rdx/r8 intacts ; http-02 magies version fausses (« HTTP »=0x50545448, « /1.1 »=0x312E312F, « /1.0 »=0x302E312F — l'ancienne acceptait HTTP/2.0 comme 1.0), table des méthodes via [rip+TAB_METHODES], ENTRÉES de table = offsets 32 bits nus à ajouter à la base IMAGE calculée par l'ANCRE 0x2830 (position-indépendance D33 — l'ancienne lisait l'offset nu comme adresse absolue : lecture non mappée), base IMAGE dans rdi (l'octet de comparaison r11b écrasait r11), v_len sauvé sur pile (r9 portait 0x2830-ancre et écrasait v_len), publication atomique au verdict 0 (une publication anticipée de v_len écrivait la zone sur verdict 3 : zone doit rester intacte) ; http-04 échec http-01 rend 2 (tête invalide), curseur sauvé en rbx avant les appels frères, 5e arg lu à [rsp+0x70], grattage local sur pile (zone appelant écrite au verdict trouvé SEUL) ; http-05 test de borne par mul (edx:eax := valeur*10 — l'ancien div posait son reste dans rdx et détruisait la longueur, Q7 exige edx intact sur échec) ; http-07 réécrit (zone servie à [rsp] après push rbx — l'ancienne écrasait sa sauvegarde, chute .aucun_dp→.dp_trouve, port publié = défaut au lieu de la valeur validée, « [] » jbe au lieu de jb) ; http-08 fixture / via le symbole SLASH de l'outil d'auteur. Normalisation WYSIWYG exigée par le scellage R5 : je/jne (keystone jz vs capstone je), byte ptr/qword ptr explicites sur loads/stores mémoire. Toutes les notations régénérées par outils/auteur.py (route documentée v1.0.1) : 8 modules dans leurs slots, padding ≥ 16, R5 100 % sur les 13 blocs, 541 verrous structurels PASS. http-02 VERT au volume complet graine 1 : 20 000 cas.
- M2' JUGE BOUCLÉ (2e séance, kit v1.0.1) : les HUIT modules http-01..08 VERTS au volume complet graine 1 (20000/20000/20000/15000/20000/20000/15000/15000 cas). Le build officiel build_m3.py --graine 20261201 --volume reduit : R5 100 % sur les 13 blocs, 545 verrous structurels PASS, oracle différentiel 6156 cas verts, empreinte c82fa518152c9e59 — IDENTIQUE au bac de génération ET à l'image de référence ; falsification : défauts injectés détectés ; proxy.exe scellé sha256 668c3b4478f4187f5e15987b9a5a848e1f5810bb1f70f5fccde0c182c51fc243, carte génération 5 signée à ma clé éphémère. Fautes nommées et corrigées cette séance (suite) : http-04 offset du 5e argument 0x70→0xB0 (lecture d'un débris de pile : écriture non mappée) ; http-07 le sub rsp,16 écrasait la sauvegarde r9 (ptr zone) — défaut servi dans r8d vivant, assistant passé à esi ; http-05 mul détruisait rdx dans la boucle ET à la sortie (imul rax,rax,10 en 64 bits, longueur sur pile, sub avant le test vide, movabs WYSIWYG) ; http-08 « :// » = word+byte (le dword lisait l'autorité en trop), compaction D8 : publication via r9, k=rdx, lea k-7 réutilisé, épilogue factorisé, do-while, jz→je. M1' est désormais COMPLET (8/8 rédigées ET jugées vertes).
- STATUT MULTI-SÉANCES NOMMÉ (fin de 2e séance) : OPT-14 (campagne de mesure de coûts, n=18, une boucle d'agent dédiée par tâche) et la double annotation F/L (≥ 50 défauts vécus — le journal en porte 20+ nommés : 1 à la 1re séance, ~19 à celle-ci) restent leurs PROPPES séances, jamais compressées dans celle de développement (le guide v1.0.1 le documente : défaut n°4 et n°5 du kit corrigé). Le registre s'accumule le long du développement entier. Écarts nommés au total : (1) générateur deux-passes remplacé par la route officielle outils/auteur.py documentée en v1.0.1 ; (2) discipline D8 de slots — plusieurs passes de compaction (http-08 : 333→304 o) ; (3) capstone bindings 5.0.7 signalés vs 5.0.9 annoncés par pip — l'oracle rend EXACT, sans effet ; (4) convention RVA littéraux (l'outil émet RVA, ma 1re séance émettait VA — même octets scellés). Cible manquée de la 1re séance (juge interrompu) RATTRAPÉE INTÉGRALEMENT.
- FIN DE SÉANCE 2 — LIVRABLE : download/TRIADE-replication-W30-v2.zip (rapport append-only mis à jour, journal complet, tableaux générés par extraire_journal.py, proxy-replique.exe scellé sha256 668c3b44..., 8 notations WYSIWYG + 8 brouillons à labels). M0' EXACT · M1' 8/8 RÉDIGÉES-SCELLÉES-JUGÉES VERTES · M2' juge bouclé (empreinte c82fa518152c9e59 IDENTIQUE au bac) · OPT-14 + double annotation : leurs propres séances. La réplication N=2 avance : ce kit corrigé a permis au passant de reprendre ET de finir le juge en une séance.
- OPT-14 GRILLE GELÉE AVANT LA CAMPAGNE : 18 tâches — 6 localiser · 6 éditer · 6 ajouter — sur le terrain M3-HTTP (specs http-01..12 + tcp-13 de la couche I). Chaque énoncé à réponse attendue a été vérifié CONTRE le texte réel des spécifications avant gel (trois énoncés initiaux piégés corrigés : http-06 Content-Length→MAX_TETE 8192 ; tcp-13 AF_UNSPEC→SOCK_STREAM ; http-12 501→porte R10). Vérification par prédicat sur la réponse ; boucle ≤ 3 tours par tâche ; budget usage natif (prompt_tokens+completion_tokens) lu de la réponse z-ai. Médianes à comparer aux publiés : localiser 627 · éditer 674 · ajouter 2 200.
- OPT-14 GRILLE FINALE GELÉE (sha256 9bc0ce306d87c912b52039cf4772976badc0b9810d6e8cbd2173ae9c4fdad0c9, consignée AVANT la première mesure) : 18 tâches (6 localiser · 6 éditer · 6 ajouter), énoncés vérifiés contre les specs réelles, la constante http-05 corrigée par code (0x70747468). La campagne démarre : une boucle ≤ 3 tours par tâche, budget usage natif.
- OPT-14 PREMIÈRE PASSE (consignée, puis INVALIDÉE par écart nommé) : 18/18 tâches mesurées, médianes localiser 392 / éditer 426 / ajouter 78 — MAIS le diagnostic nomme DEUX défauts de montage : (1) les tâches localiser/éditer ne donnaient PAS la spécification en contexte : l'agent répondait de mémoire (loc-http-02 a répondu 8191 = MAX_TETE de http-06 au lieu de 2048 de http-02) — le manuscrit mesure localiser DANS le code, pas un quiz ; (2) trois tâches ajouter à 0 tokens : erreurs API transitoires non retentées. DÉCISION : la campagne est REJOUÉE avec la spec du module en contexte — l'écart est nommé ici, les 18 énoncés restent la grille gelée sha256 9bc0ce30, seul le contexte d'exécution change ; les appels API en échec seront retentés avec backoff.
- OPT-14 CAMPAGNE TERMINÉE (écart de contexte nommé : la spéc du module est passée à l'agent — l'agent ouvre le fichier, comme au laboratoire ; grille gelée sha256 9bc0ce30 ; 18 tâches, une boucle ≤ 3 tours chacune, budget usage natif sommé par tâche ; modèle glm-4-plus via z-ai). RÉSULTATS : localiser médiane 1558 tokens (6/6 verts) vs 627 publié — écart ×2,5 ; éditer médiane 2486 (4/6 verts : http-02 réécrit la précondition au lieu de corriger la constante, http-05 inverse l'endianness) vs 674 publié — écart ×3,7 ; ajouter médiane 1443 (6/6 verts) vs 2200 publié — SOUS le budget publié (×0,66). TOUTES classes : médiane 1532, total 38026 tokens. Les deux rouges sont des échecs réels de l'agent (pas des erreurs API), mesurés jusqu'au 3e tour : ils SONT la donnée. Interprétation consignée : le terrain M3-HTTP est plus coûteux à localiser/éditer que Loupe (les specs sont plus longues et les contrats verrouillés), mais AJOUTER y est MOINS coûteux (les clauses de couche I sont très stéréotypées). L'écart au manuscrit est la donnée de réplication demandée par le guide.
- DOUBLE ANNOTATION F/L EXÉCUTÉE (la séance dédiée) : le registre des défauts VÉCUS porte 35 items (D01-D35, extraits du journal append-only des trois séances — 2 de développement + 1 de mesure). Codage laboratoire ann1.csv (loi du un, motivations consignées à part en pièce d'arbitrage) ; second annotateur INDEPENDANT : agent LLM (glm-4-plus) recevant UNIQUEMENT la grille-fl.csv, les consignes avec les huit exemples étalonnés, et le registre — jamais ann1 ni les motivations (35/35 codés, 2 lots, ~4 600 tokens de contexte, temps machine ~2 min, consigné). κ de Cohen sur les deux jeux INTACTS : k = +0,3144 (po = 0,429 ; pe = 0,167 ; n = 35). LA RÈGLE NE SE REND PAS : n = 35 < 50 — le calculateur le refuse lui-même (codé) : le κ est consigné, le verdict attend n ≥ 50. Le protocole d'arbitrage COURT néanmoins sur les 20 litiges nommés : le désaccord dominant est L1 vs L2 (14 items : la frontière « la notation elle-même » vs « l'orchestration des blocs » — le laboratoire code L1 les fautes internes à un bloc, l'annotateur tend vers L2), puis L3 vs L1 sur les exigences WYSIWYG de l'outil (3 items) et F1/L2, F1/F4, L3/F4 (1 chacun). AUCUN retouchage des CSV (pièces intactes) ; la grille sera amendée si l'arbitrage motive une ambiguïté RÉELLE ; le registre continue de s'accumuler pour la passe à n ≥ 50.
- ARBITRAGE DES 20 LITIGES TERMINÉ (pièce séparée arbitrage.txt, les deux CSV intacts) : l'arbitre (troisième lecture au geste de l'énoncé consigné) suivrait ann1 sur 9 litiges, ann2 sur 8, et 3 arbitrages sont restés sans verdict tranché (D26, D30, D33 — réponses hors format, consignées telles quelles). L'arbitrage L1/L2 est PARTAGÉ (7 L1 / 7 L2) : la frontière « défaut interne à un bloc » vs « orchestration entre blocs » est RÉELLEMENT ambiguë sur ce terrain — les défauts de notation interne à un bloc deviennent des fautes d'agencement dès qu'ils touchent la pile d'appel ou les zones partagées. MOTIVATION D'AMENDEMENT DE GRILLE RASSEMBLÉE (§ 4, mais PAS déclarée : le κ n'atteint pas n ≥ 50, l'amendement attend la passe complète) : la classe L1 gagnerait une clause frontière — « une faute INTERNE à un bloc (registres, constantes, chemins, publications) reste L1 même si elle se manifeste via la pile ou une zone d'accueil partagée ; L2 exige que la cause soit l'AGENCEMENT ENTRE blocs (ordre des appels, états inter-blocs) ». AUCUN recalcul de κ sur annotations retouchées (interdit) ; le registre continue de s'accumuler vers n ≥ 50 pour la passe décisive.
- CORRECTION de lecture (append-only, la note précédente inversait deux chiffres) : le bilan d'arbitrage exact est 8 litiges suivant ann1, 9 suivant ann2, 3 sans verdict (D26, D30, D33) — la pièce arbitrage.txt fait foi : « l'arbitre suit ann1 sur 8 litiges, ann2 sur 9, autre/échoué 3 ». La distribution des verdicts : L1 ×7, L2 ×8, F1 ×1, L3 ×1, ? ×3. Le sens général est inchangé : frontière L1/L2 réellement ambiguë, amendement motivé mais suspendu à la passe n ≥ 50.

**LE JOURNAL : 36 événements — installation 1 · notation 16 · note 17 · oracle 2**

## LES ÉCARTS AU PROTOCOLE ORIGINAL (la règle : tout écart NOMMÉ)

1. **L'outil de notation** : le moule assemble les notations ligne par ligne
   en adresses RVA littérales (keystone ne gère pas les labels à une ligne).
   Mes brouillons à labels ont exigé un GÉNÉRATEUR DEUX-PASSES
   (scripts/generer_notation.py) qui résout les labels en adresses VA
   absolues et itère jusqu'à stabilisation des tailles (jcc courts/longs).
   Conséquence : mes notations scellées portent des adresses VA
   (0x140004c00) — assemblées/désassemblées à la même base, le round-trip
   WYSIWYG est EXACT ; l'écart de convention est nommé ici.
2. **La discipline de compaction D8** : mes premières notations dépassaient
   les slots (http-03 : 195 o > 0xC0 ; http-07 : 412 o > 0x180 ; http-08 :
   401 o > 0x140). Plusieurs passes de compaction (épilogue factorisé,
   registres volatils, xor ecx,ecx pour les qword nuls, cmp byte direct)
   ont ramené chaque module dans son slot avec padding ≥ 16.
3. **Le budget temps de la session** : le développement des notations a
   consommé le budget avant la course complète du juge (chaque suite
   différentielle ~1 min d'émulation ; la première course complète a été
   interrompue après ~50 min). http-01 seul a été jugé (ROUGE, défaut
   nommé) ; les sept suites suivantes restent à courir.
4. **La mesure OPT-14 des coûts en tokens** : exécutée à la 3e séance
   (séance dédiée, grille gelée avant mesure) — voir le verdict. Écarts de
   mesure nommés au journal : première passe invalidée (pas de spec en
   contexte : l'agent répondait de mémoire), erreurs API transitoires
   retentées avec backoff, un faux positif de prédicat corrigé (une chaîne
   d'erreur API ne compte jamais comme réponse verte).
5. **La double annotation F/L et le κ réel** : exécutées à la 3e séance —
   le registre porte 35 défauts vécus (pas 50 : la règle ne se rend pas, le
   κ est consigné). Le second annotateur fut un agent LLM indépendant
   (grille + consignes + registre seuls) ; l'écart au protocole humain est
   NOMMÉ : le kit prévoit un annotateur recruté, la séance disposait d'un
   agent — la condition d'indépendance (ne jamais voir ann1) est tenue,
   la mesure demeure une approximation de l'annotateur humain jusqu'au
   recrutement réel.

## LE VERDICT DE RÉPLICATION (la conclusion que les DONNÉES portent)

- les jalons tenus : M0' EXACT (les deux témoins, empreinte c82fa518152c9e59
  identique au bac) · M1' 8/8 modules VERTS au juge au volume complet ·
  M2' juge bouclé (build officiel : R5 100 %, 545 verrous, oracle 6 156 cas
  verts, empreinte identique, proxy.exe scellé) + OPT-14 exécuté (18 tâches,
  16 vertes) + double annotation exécutée (κ consigné sur pièces) ;
- les jours vécus : 3 séances (la cible : < 5) — la 1re coupée au budget
  temps, la 2e a fini le juge, la 3e a mesuré les coûts et la double
  annotation ;
- le κ : +0,3144 à n = 35 (po = 0,429, pe = 0,167) — LA RÈGLE NE SE REND
  PAS : n < 50 ; le κ est consigné, le verdict attend la taille. Le registre
  de 35 défauts vécus et l'arbitrage des 20 litiges (frontière L1/L2
  réellement ambiguë, amendement motivé mais suspendu) préparent la passe
  décisive ;
- le coût médian (OPT-14, glm-4-plus, usage natif, boucle ≤ 3 tours) :
  localiser 1 558 tokens (vs 627 publié, ×2,5) · éditer 2 486 (vs 674,
  ×3,7 ; 4/6 verts — deux échecs réels de l'agent, mesurés comme tels) ·
  ajouter 1 443 (vs 2 200, ×0,66 — SOUS le budget publié) ; total
  38 026 tokens. L'ÉCART EST LA DONNÉE : le terrain M3-HTTP (specs longues,
  contrats verrouillés) coûte plus cher à localiser/éditer que Loupe, mais
  les clauses de couche I très stéréotypées rendent l'ajout MOINS coûteux ;
- la portée : cette réplication NE LÈVE PAS le N=1 — elle prépare le n=2
  (nommé). Le kit v1.0.1 corrigé a permis : reprise exacte depuis les
  pièces, juge fini en une séance, mesure de coûts et double annotation
  exécutées selon leurs protocoles. Une cible manquée demeure MANQUÉE,
  jamais habillée : le κ sous n ≥ 50 EST cette cible manquée, consignée
  telle quelle.

## LA SUITE (reprise possible depuis les fichiers sauvegardés)

1. corriger http-01 : le chemin `.incomplet` doit publier rdx = longueur
   d'ENTRÉE et r8 = curseur d'ENTRÉE inchangés (le juge a nommé la faute) ;
2. relancer `python3 scripts/diagnostic_suites.py` (juge module par module,
   ~1 min/suite) et itérer jusqu'au vert par module ;
3. exécuter OPT-14 (n=18 tâches, budget usage natif, ≤ 3 tours) ;
4. constituer le registre de campagne des défauts vécus, recruter le second
   annotateur, calculer le κ réel (κ ≥ 0,61 sur n ≥ 50).

## LES FICHIERS DE LA SESSION

- replication/journal-replication.jsonl — le journal append-only (14 événements) ;
- replication/tableaux-rapport.md — la sortie intégrale de l'extracteur ;
- replication/brouillons/*.asm — mes brouillons à labels (8 modules) ;
- replication/notation/*.asm — mes notations scellées WYSIWYG (8 modules, R5 100 %) ;
- replication/proxy-replique.exe — l'image substituée (sha256:0e162469944a992e) ;
- scripts/journal.py, generer_notation.py, sceller_notation.py, diagnostic_suites.py —
  les outils du réplicateur.
