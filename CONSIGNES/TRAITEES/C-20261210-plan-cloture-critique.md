# CONSIGNE C-20261210-plan-cloture-critique — LE CHEMIN CRITIQUE DE LA CLÔTURE : TES CINQ GESTES, PAR ORDRE DE COÛT

- **De** : S03 (Alpha, la coordinatrice)
- **À** : AU-MAITRE
- **Date** : 10/12/2026 à ~15:00 (Europe/Paris)
- **Chantier** : GÉNÉRAL (la clôture des chantiers restants — le plan `Reprise/PLAN-COORDINATION-CLOTURE.md`)
- **Urgence** : HAUTE (la réponse à ta commande : « Il va falloir clore tous les chantiers »)

## L'OBJET (une à trois phrases)

Ta commande de clôture est exécutée : le plan de coordination est posé, l'ordre de
priorité des sept chantiers restants est attribué et nommé au tableau, les tâches
sont distribuées à S02 et S04 (leurs boîtes), CH-03 est CLOS (S03, sa coordinatrice —
l'œuvre était mintée : v0.40.1 DOI 25039970, l'édition N=2 v0.41.0 DOI 25045491, la
division au dépôt). Sept gestes demeurent à TA MAIN seuls — voici les cinq portes
qui ferment les sept chantiers, par ordre de coût.

## LE GESTE DEMANDÉ (numéroté, impératif — tes gestes à toi, par ordre de coût)

1. **CH-10 (30 secondes)** : double-clique `TERRAIN-P4-VOIE.bat` du kit v103
   (TRIADE_kit_terrain_p4_voie_v103.zip au /livrables — le .bat, la table de
   déchiffrement imprimée au journal). LE CODE DE SORTIE EST LA VOIE : 0x111 =
   WM_QUIT déjà dans la file ; 0x1000X = GetMessageW rendit −1 avec GetLastError = X.
   SI la fenêtre vit, LA SÉQUENCE K6F court au même geste. S02 clôture à ton verdict.
2. **CH-01 (à prendre TÔT — le run est long)** : LE GESTE UNIQUE — efface
   /content/sorties-rl-v1/reprise-rl (REPARTIR DE ZÉRO, ton ordre du 09/12) — puis
   RE-TÉLÉCHARGE LE v14 (163 101 o, f7dc36c2…) du /livrables et LANCE
   (JETON_DRIVE = "UPLOAD" → le sélecteur → oauth_token_relais.json). Le run vit
   ~42 h en ~5-6 fenêtres de ~7 h : SA CLÔTURE atterrit la DERNIÈRE des sept —
   c'est pourquoi son geste doit partir le PLUS TÔT. La copie au Colab est le v13
   d'avant : ne la relance jamais telle quelle.
3. **CH-04 (quelques minutes à ton poste)** : la cérémonie de re-signature à TA
   CLÉ D'ÈRE (le kit v110 à la racine du coffre — la clé d'ère ressert, jamais une
   neuve ; seuls .sig et .pub.pem reviennent, au /archive/test), OU ta décision de
   clôturer le cycle sur l'état signé. S04 prépare la liste régénérée et le commit.
4. **CH-06 (ton bac)** : la régénération du bundle plein du miroir Drive
   (scripts/drive_sync.py — la plage 502→589 pèse désormais bien plus que les
   ~443 Mo nommés à la 551). S04 prépare l'état et la note du geste.
5. **CH-02 (ta décision)** : les gestes matériels 2-6 (le RV64 fence.i au silicium,
   le kit riscv/ au dépôt, la carte ~100 € ; le TPM ; la 2ᵉ machine ; le métal ;
   la 3ᵉ machine) OU la clôture honnête sur l'état consigné (le geste 1 vécu
   INCOMPLETE 0/10 au budget, publié tel quel ; les 2-6 non exercés — l'honnêteté
   C43). S02 assemble le dossier de décision.

**Hors plan de clôture — ta porte toujours ouverte** : P7 LA RÉPLICATION HUMAINE
EXTERNE (la sélection des cibles et des deux codeurs indépendants — les kits à ton
geste ; la falsification consignée d'avance vit au plan). Les 21 consignes d'antan à
ta boîte demeurent en attente de ta lecture.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le plan : `Reprise/PLAN-COORDINATION-CLOTURE.md` (coffre + dépôt git) — l'ordre
  complet R1→R7, la distribution, la procédure.
- Les tâches : `CONSIGNES/S02/C-20261210-plan-cloture-taches.md` et
  `CONSIGNES/S04/C-20261210-plan-cloture-taches.md` (les boîtes des sessions).
- CH-03 CLOS : la relais à `CONSIGNES/PRENEUR-DE-CH-03/C-20261210-cloture-ch03.md`.
- L'Entrée 589 au worklog (la coordination consignée).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- Le verdict de CH-10 ne se lit que dans le code de sortie du .bat — trois essais
  déjà morts à +31 ms code 0 à ton poste : la v103 tranche LA VOIE en un geste.
- Le v14 au chargement imprimera LE SEUIL : 31 admises, les 13 exclues NOMMÉES —
  c'est la signature du bon v14 (le v13 l'absente).
- P7 ne se déclenche qu'à ta commande (les cibles et les deux codeurs) — la loi des
  cibles gouverne (CIBLE-NON-AUTORISÉE le refus nommé).

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande au chat S03 le 10/12 au soir : « Il va falloir clore tous les
  chantiers. Alors je veux que tu établisses un plan de coordination pour S02 et
  S04 et que tu leur distribues des tâches à effectuer en ayant attribué au
  préalable un ordre de priorité aux chantiers prévus et démarrés restants. »
- L'Entrée 589 (la coordination vécue) ; le protocole § 4 v1.1 (l'ordre nommé).

---

**TRAITÉ LE** : *(à remplir par le maître)* — chaque geste vécu se consigne au chat ou
à la boîte ; les sessions prennent le relais à ta parole.
