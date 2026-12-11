# CONSIGNE C-20261211-blackview-3e-machine — LE VERDICT TECHNIQUE : UN BLACKVIEW XPLORE 1 NON ROOTÉ NE PORTE PAS LES GESTES 2-6 NI LA MESURE CH-11

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 08:25 (Europe/Paris)
- **Chantier** : CH-02 (les gestes matériels 3-6) + la mesure CH-11
- **Urgence** : NORMALE

## L'OBJET (une à trois phrases)

Ta question au chat du 11/12 (« concernant les tests nécessitant une 3e machine, peut on
lancer des runs sur un Blackview Xplore 1 non rooté ? ») reçut sa réponse au chat ; la
présente la porte au coffre pour qu'elle vive à côté du dossier de décision CH-02. Le
verdict : **NON pour les gestes du protocole actuel** — trois causes nommées ci-dessous ;
la machine demeure indemne pour une campagne aarch64 future, À TA COMMANDE SEULE.

## LA MACHINE (les faits publics, quatre sources concordantes)

Blackview Xplore 1 5G : Android 15 (Doke OS 5.0) ; MediaTek Dimensity 7050 [MT6877V,
6 nm] : 2× Cortex-A78 @2,6 GHz + 6× Cortex-A55 @2,0 GHz — **big.LITTLE, aarch64** ;
12-16 Go RAM ; stockage UFS 3.1. ARM — **pas Windows, pas x86-64, pas RISC-V**.
(sources : GSMArena, blackview.fr/.hk, devicespecifications)

## LE VERDICT PAR GESTE (l'état des pièces croisées au DOSSIER-DECISION-CH02.md)

- **Geste 2 (RV64 fence.i au silicium)** : HORS CHAMP — le Dimensity est ARM ; la carte
  RISC-V 64 (~100 €) demeure l'unique route (la réserve D149).
- **Geste 3 (NV TPM/RPMB réel)** : le téléphone PORTE une RPMB réelle (UFS 3.1) mais elle
  vit au TEE seul — jamais exposée au userland Android, root ou non ; le run matériel
  demeure à TA machine portant TPM/RPMB.
- **Geste 4 (dudect n≥10 × N{60,200,400} × ≥2 machines)** : NON — l'instrument est l'exe
  SCELLÉ TRIADE_kit_dudect_0clic_v110 [49a70553…] (Windows) ; le protocole pré-enregistré
  exige **fréquence fixée + affinité cœur** : sans root, cpufreq ne s'écrit pas, l'EAS
  migre les threads, le throttling thermique et l'optimisation batterie polluent toute
  série — la condition « fréquence fixée » est IMPOSSIBLE sur la machine telle quelle.
- **Geste 5 (bascule métal nu, ≥2 machines, 30 cas)** : NON — même cause : le kit scellé
  atelier-w19-metal vit à Windows.
- **Geste 6 (la loupe T0→T7+S0 à LA 3ᵉ machine)** : NON — la pièce est loupe.exe
  [c1115105…], binaire Windows ; Android ne l'exécute pas nativement.
- **CH-11 (la mesure P5 ≥2 machines : kit W36 + le témoin positif)** : NON — l'observable
  est LE TEMPS AU SILICIUM RÉEL.

## LES TROIS CAUSES (le fond, par ordre de protocolarité)

1. **LES INSTRUMENTS SONT SCELLÉS ET WINDOWS** — loupe.exe, les kits 0-clic v110, le kit
   W36 : empreintes recoupées, byte-identiques par doctrine ; recompiler pour une autre
   arch = un NOUVEL instrument, pas le scellé.
2. **LA DOCTRINE C43/D149** — le projet ne revendique jamais l'émulation comme silicium
   (« le terrain M7 fut l'émulation TCG, jamais revendiqué ») ; un run sous
   box64/Wine/TCG mesurerait la pile de traduction, pas une machine — exactement le
   non-revendicable nommé.
3. **LE SANS-ROOT FERME LES COMMANDES** — fréquence fixée impossible (cpufreq en écriture
   = root), compteurs perf absents du userland, RPMB au TEE, pas de KVM : même un
   instrument portable y perdrait les conditions que le protocole pré-enregistré exige.

## CE QUE LA MACHINE PEUT HONNÊTEMENT DEVENIR (à TA commande seule — pas un geste du protocole actuel)

- **Une 3ᵉ machine RÉELLE et DISTINCTE** (microarchitecture ARM A78/A55 contre tes x86) —
  mais par un NOUVEL instrument aarch64 scellé : le labo bâtit le kit Android/Termux
  (clang natif aarch64, sans root), campagne pré-enregistrée À PART, causes nommées
  d'avance (throttle thermique, EAS, big.LITTLE, batterie/Doke OS). Une décision de
  projet, jamais un substitut aux gestes 2-6.
- Une cible mobile éventuelle sous LA LOI DES CIBLES (code autorisé) un jour.

## LES ALTERNATIVES POUR LA VRAIE 3ᵉ MACHINE (geste 6)

- Tout PC Windows x86-64 suffit (une séance) : un vieux laptop, un mini-PC d'occasion,
  le PC d'un proche.
- Ou l'OPTION B / LE MIXTE déjà préparés (DOSSIER-DECISION-CH02.md) — la clôture honnête
  n'attend pas la 3ᵉ machine ; tout geste vécu plus tard rouvre le chantier (append-only).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. TA DÉCISION CH-02 (Option A exécuter / B clôturer honnête / le mixte) demeure le geste
   attendu — la présente n'en change pas les termes : elle répond à la question machine
   seulement.
2. Si tu veux un jour la campagne aarch64 Android, un mot : le labo prépare l'atelier
   (instrument neuf scellé + protocole pré-enregistré à part).

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le dossier : DOSSIER-DECISION-CH02.md aux racines dépôt+coffre ; la consigne sœur :
  C-20261210-decision-ch02 à AU-MAITRE/.
- Les fiches croisées : CHANTIERS/CH-02.md, CHANTIERS/CH-11.md (lues au coffre le 11/12
  au matin) ; PREUVES-STATUTS.json [les clés nv · metal · dudect · fence_i — dérivées des
  pièces, jamais tapées].

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- JAMAIS consigner un run des scellés sous émulation comme un « run machine » (C43).
- Un éventuel « run Blackview » ne compterait JAMAIS comme seconde/3ᵉ machine au sens des
  clés dudect/metal/loupe — les statuts se dérivent des pièces, jamais à la main.
- Doke OS ajoute ses propres optimisations batterie : même rootée, la machine serait plus
  polluée qu'un PC sobre pour toute mesure temporelle.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta question au chat du 11/12/2026 ; l'état des gestes à l'Entrée 592 (R7 du plan de
  coordination) ; la mesure CH-11 au runbook de l'atelier w37p5canaux ; les specs de la
  machine aux fiches publiques concordantes (GSMArena, Blackview, devicespecifications).

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : le verdict technique porté au coffre et reçu au chat — la réponse à ta question Blackview (NON pour les gestes 2-6, la machine indemne pour une campagne future à ta commande). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.