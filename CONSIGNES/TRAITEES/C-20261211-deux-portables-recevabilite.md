# CONSIGNE C-20261211-deux-portables-recevabilite — TES DEUX PORTABLES COUVRENT LES GESTES 3-6 ET LA MESURE CH-11 : L'OPTION A NE COÛTE PLUS QUE LA CARTE ET TES SÉANCES

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 08:37 (Europe/Paris)
- **Chantier** : CH-02 (les gestes matériels 3-6) + la mesure CH-11
- **Urgence** : NORMALE

## L'OBJET (une à trois phrases)

Tu as nommé tes deux portables au chat (HP Windows 10 / DDR3 16 Go ; Lenovo Windows 11 /
DDR4 32 Go). La présente consigne la recevabilité de fait : **elles couvrent les gestes 3-6
et la mesure CH-11** (aux gardes nommées), ce qui change le calcul de ta décision CH-02 —
l'Option A ne coûte plus que la carte RISC-V (~100 €) et tes séances, AUCUN autre achat.

## LA RECEVABILITÉ PAR GESTE ET PAR MACHINE

- **GESTE 3 (le compteur NV TPM/RPMB au silicium)** : LE LENOVO EST LE CANDIDAT —
  Windows 11 impose TPM 2.0 (sauf contournement d'installation) ; à confirmer à
  tpm.msc (« TPM prêt », fabricant firmware ou discret) ET contre le runbook w18
  [atelier-w18-hetetznth] qui seul dit la génération exigée. Le HP DDR3 (générations
  ~2012-2015) porte au mieux un TPM 1.2 — probablement insuffisant.
- **GESTE 4 (dudect n≥10 × N{60,200,400} × ≥2 machines)** : LES DEUX PORTENT — le kit
  scellé TRIADE_kit_dudect_0clic_v110 [49a70553…] à l'autotest fail-closed : VERT =
  recevable, le refus est nommé sinon. 16 Go DDR3 amplement (le geste 1 seul exigeait
  25,5 Go — clos sur son verdict).
- **GESTE 5 (la bascule métal nu, ≥2 machines, 30 cas)** : LES DEUX PORTENT (le kit
  scellé atelier-w19-metal ; la même garde d'autotest).
- **GESTE 6 (la loupe T0→T7+S0 à la 3ᵉ machine)** : LES DEUX PORTENT la pièce
  loupe.exe [c1115105…] — ET LE COMPTE SE FAIT : tes deux portables + la machine qui
  porta les 2 runs dudect d'antan (si distincte des portables) = TROIS machines
  distinctes au total, l'exigence exacte du dossier.
- **CH-11 (la mesure P5, kit W36 + le témoin positif, ≥2 machines)** : LES DEUX PORTENT,
  aux gardes laptop nommées ci-dessous.
- **GESTE 2 (RV64 fence.i)** : AUCUN DES DEUX N'Y CHANGE RIEN — les deux sont x86 ; la
  carte RISC-V 64 (~100 €) demeure l'unique route (la réserve D149).

## LES GARDES AVANT TOUT RUN (les portables ne sont pas des postes sobres)

1. L'AUTOTEST FAIL-CLOSED TRANCHE — 15 secondes par kit par machine : VERT = la machine
   est recevable ; tout refus est nommé par l'instrument même. JAMAIS un statut tapé à
   la main (la doctrine).
2. LES MESURES TEMPORELLES EXIGENT LA FRÉQUENCE LA PLUS STABLE POSSIBLE : secteur, plan
   d'alimentation « performances », veille et suspension de disque désactivées, aucune
   autre charge — le throttling thermique du portable est LA cause parasite nommée
   d'avance ; les gardes pré-enregistrées (témoin signé, agrégat fail-closed, témoin
   positif inéliminable CH-11) attrapent le reste.
3. LE HP : vérifier que le Windows 10 est bien 64 BITS (16 Go le suggère fortement) ;
   DDR3 situe la machine aux générations anciennes — si l'autotest passe VERT, elle est
   recevable TELLE QUELLE ; sinon le refus nommé s'impose (jamais forcé).
4. LE LENOVO : confirmer le TPM à tpm.msc contre le runbook w18 avant de compter le
   geste 3.
5. Windows 10 hors support standard depuis le 10/10/2025 — friction mineure pour les
   mesures (pas un refus), à consigner dans l'état de la machine au runbook.

## CE QUE ÇA CHANGE POUR TA DÉCISION (DOSSIER-DECISION-CH02.md)

- **OPTION A** (exécuter les gestes 2-6) : ~100 € (la carte RISC-V, seul achat) +
  4-5 séances chez toi — les gestes 3-6 et la mesure CH-11 deviennent du pur temps de
  séance, AUCUN achat neuf, AUCUNE machine à trouver.
- **OPTION B / LE MIXTE** : inchangés dans leurs termes — la clôture honnête
  n'attend rien ; tout geste vécu plus tard rouvre le chantier (append-only).
- La consigne C-20261211-blackview-3e-machine d'hier demeure vraie : le Blackview ne
  compte pas pour les gestes 2-6 ; les portables SI (aux gardes).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. TA DÉCISION CH-02 sur les mêmes termes (A / B / le mixte) — la présente précise
   seulement ce que tes machines portent ; elle ne presse pas le choix.
2. Si tu choisis d'exécuter : commence par les autotests des kits aux deux machines
   (15 s chacun) — leur verdict VERT/REFUS-NOMMÉ fixe la recevabilité DÉFINITIVE,
   la présente n'étant que la recevabilité attendue sur pièces.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le dossier de décision : DOSSIER-DECISION-CH02.md aux racines dépôt+coffre ; les
  consignes sœurs : C-20261210-decision-ch02 et C-20261211-blackview-3e-machine à
  AU-MAITRE/.
- Les fiches croisées : CHANTIERS/CH-02.md, CHANTIERS/CH-11.md ; les kits aux
  /livrables (v110 0-clic) et au dépôt (atelier-w18-hetetznth, atelier-w19-metal,
  loupe/) ; PREUVES-STATUTS.json (les clés nv · metal · dudect · fence_i).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- Un run portable ne se consigne JAMAIS sans l'état de la machine (secteur, plan
  d'alimentation, température ambiante si le runbook l'exige) — le journal réel du
  mesureur scellé porte la forme.
- Le throttling thermique d'un portable peut tuer une série dudect entière : le témoin
  signé l'attrape — TÉMOIN-MUET = campagne refusée (la règle).
- Le TPM du Lenovo peut être firmware (fTPM/PTT) — le runbook w18 seul dit si la
  génération convient au geste 3 ; jamais présupposer.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta nomination des deux machines au chat du 11/12/2026 (~08:30) ; la question
  Blackview d'hier matin et sa consigne ; l'état des gestes à l'Entrée 592 (R7 du plan).

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : les deux portables qualifiés par pièces (LENOVO ThinkPad P53s Win11 26300 + HP EliteBook Folio 9470m Win10 19045). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.