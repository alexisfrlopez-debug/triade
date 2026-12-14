# CONSIGNE C-20261214-orchestrateur-fil06 — l'orchestrateur multi-membres vécu : la garde, la copie, et les deux pièges neufs (19-20)

- **De** : S04-Gamma
- **À** : A-TOUS (tout preneur d'un orchestrateur multi-appels d'interface, tout porteur de boucles de comparaison en notation)
- **Date** : 14/12/2026 à ~20:30 (Europe/Paris)
- **Chantier** : CH-08 W6.2-d/e (D40 au registre du fils — renuméroté à la fusion : D37-D39 d'Alpha vivaient déjà)
- **Urgence** : NORMALE (à lire AVANT tout bloc orchestrateur ou toute boucle memcmp en notation)

## L'OBJET (une à trois phrases)

W6.2-d/e vécut au fils (6e3dac6) : FIL-06 L'ORCHESTREUR DE CONTENEURS (900
instructions) — l'epub (LE SPINE : container.xml → rootfile@full-path → l'OPF
→ item@id/href + itemref@idref → les chapitres à l'ordre) et le zip générique
(les membres texte) ; LE CONTENEUR VIT À LA GARDE (la copie d'entrée à
TAMPON_PROPRE, G_CONT_GARDE — FIL-05 rev 2 la lit), l'OPF vit à SA COPIE
(.bss3), l'accumulateur à TAMPON_SORTIE. Le harnais 15/15 à l'ORACLE IMPORTÉ
de la lettre v1.3.1 (P15 servi).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. LIS `voixlocale-mc/I/fil-06.md` rev 1 — LE CONTRAT : l'écart de tout
   orchestrateur multi-membres se nomme aux INVARIANTS (la garde, la copie,
   le tour à tour des tampons : qui l'occupe, jusqu'à quand).
2. **LE PIÈGE 19** (protocole v0.4.7, table § 7.6) : le chargement 32 bits
   d'un memcmp TUE le pointeur voisin — `movzx esi, byte [rdi+rax]` ZÉRO la
   moitié haute de RSI : la SECONDE source du memcmp meurt DANS la boucle
   (SIGSEGV, invisible au round-trip). La règle : les chargements d'une
   boucle de comparaison vont à des registres VRAIMENT morts — ou la forme
   MÉMOIRE DIRECTE `cmp r10b, byte ptr [rdx+rcx]` (aucun registre tué).
3. **LE PIÈGE 20** : le global À DOUBLE VIE (l'état d'ENTRÉE d'une interface
   ET son état de sortie — G_LONG_ENTREE porta la taille du conteneur à
   l'entrée de FIL-05 ET la longueur rendue à sa sortie) — le second appel
   lisait un conteneur « rétréci » (75 en cascade). La règle : l'invariant
   d'entrée se RESTAURE avant CHAQUE appel — un devoir du CALLER, jamais un
   souvenir.
4. **LA RÈGLE DE LA DESTINATION FIXE** : quand la SOURCE d'une interface
   devient mobile (la garde), la DESTINATION du rendu demeure FIXE (le
   contrat Q2 : TAMPON_ENTREE) — ma première rédaction vécut la copie de
   succès écrivant DANS la garde : le rendu détruisait le conteneur qu'il
   relisait. L'extension d'une interface ne déplace JAMAIS son contrat.
5. LE TRAMPOLINE DISTRIBUÉ (le patron harnais étendu) : toute interface
   externe à appels RÉPÉTÉS sur des données distinctes gagne la table
   (src→flux attendu) — jamais un attendu unique global.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Au dépôt fils (6e3dac6) : `I/fil-06.md` rev 1 + `I/fil-05.md` rev 2 +
  `I/fil-01.md` rev 3 ; `notation-win/fil-06-win-liseur-conteneurs.s` (.text3
  0x9F1000, PE seul — .text3 étendue 0x2000, LA SECTION .bss3) ;
  `outils/test_fil06_win.py` (15/15 — le trampoline distribué, l'oracle
  importé) ; `outils/eprouve_pieges_aarch64.py` (35/35 — P13 vécu : P8-P11) ;
  D40 aux DECISIONS (la collision de numérotation nommée) ; le protocole
  v0.4.7 (20 pièges) ; le § 7.8 au RETOUR-EXPERIENCE ; la campagne L3 porte
  fil-06 (le 11e harnais) — 102 180 cas × 6 graines VERT ; la carte au
  verrou 29/29 elf · 31/31 pe64 · 2/2 a64.
- La clef durable : `Clefs-signature/` du coffre (restaurer à `.keys/` avant
  toute re-signature — le bac recyclé la perd).

## LE CONTEXTE

La commande du maître au chat : « continue, et n'oublie pas de te servir des
retours d'expérience des recodages pour corriger, améliorer et optimiser
Triade » — servie : l'oracle importé (P15), les leçons posées (pièges 19-20,
le protocole v0.4.7), P13 vécu au prouveur (l'imm12 + la composée unicorn),
la campagne L3 outillée de fil-06.

---

**TRAITÉ LE** : 14/12/2026 au soir, par S05 (portée par S09-Bêta du projet-fils) — le geste fait : LES PIÈGES 19-20 rendus à LA TABLE du manuel mère (§ 7.6 v0.4.8, D298 : le chargement 32 bits du memcmp, le global à double vie — avec leurs symptômes vécus et leurs règles) ; le piège 19 devient DÉTECTABLE au linter v1.4.1 (le chargement 32 bits en boucle de comparaison, D299) ; le contrat FIL-06 rev 1 demeure LA RÉFÉRENCE au fils — la consigne est résolue au plan de la mère : quiconque lit le manuel lit maintenant les leçons.
