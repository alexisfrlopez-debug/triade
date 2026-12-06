# PLAN-GESTE1-0CLIC — L'EXE 0 CLIC AUTONOME DU GESTE MACHINE (la commande du maître du 06/12/2026 au soir)

**Gelé par hash avant toute construction, avant tout test, avant toute
donnée. La commande du maître : « d'abord la re-signature et un exe 0 clic
autonome pour le geste machine sur la mienne » — le présent plan couvre LA
SECONDE MOITIÉ : le GESTE 1 du kit atelier-w35p5murs (la machine 25,5 Go du
maître : les DIX PAIRES CF3-v3e-paire-12..45 puis la composition L1a au
CF3-v3d.spthy). La première moitié (la re-signature) vit au kit v110 de la
cérémonie d'ère — un atelier séparé.**

## 1. L'objectif

Le maître lance UN exe sur SA machine (Windows + WSL) : TOUT LE RESTE EST
AUTONOME — aucun clic, aucune question, aucun choix, aucun mot de passe
pendant le run. Le moteur :

1. CONSTATE le kit (le MANIFESTE-KIT.txt recoupé pièce à pièce — fail-closed
   avant toute installation) ;
2. MESURE l'emprise (la RAM visible, l'OS, le noyau, la RAM de l'hôte Windows
   par interop au mieux — l'écart WSL/hôte NOMMÉ avec son remède .wslconfig) ;
3. BÂTIT LA CHAÎNE en espace utilisateur (ZÉRO sudo, zéro interaction) :
   tamarin-prover 1.12.0 (le tarball statique officiel, sha256 ÉPINGLÉ
   201be06f…) + maude en cascade (apt-get download des paquets Ubuntu →
   debs Debian trixie 3.4 épinglés → l'échec NOMMÉ fail-closed), extraits
   par dpkg-deb -x, PATH + LD_LIBRARY_PATH + MAUDE_LIB posés — LA PROCÉDURE
   DU BAC (§ 3.5 du REPRISE), jamais le root ;
4. COURT LES DIX PAIRES (l'ordre du CONSIGNE-MAITRE.txt byte-byte :
   `ulimit -v` = RAM − 1,5 Gio ; `timeout 600` ;
   `--prove --lemma=l1e_paire_<ij>` — le lecteur de verdicts est celui du
   notebook 0-clic W33, éprouvé au A100 : VERIFIED / FALSIFIED / INCOMPLETE —
   MUR MÉMOIRE / ÉCHEC D'OUTIL / ERREUR LEMME) ;
5. SI LES DIX VÉRIFIENT : court LA COMPOSITION (le lemme L1a original
   `l1a_connaissance_par_reconstitution` au CF3-v3d.spthy — le nom exact du
   modèle, recoupé : line 322 du CF3-v3d.spthy byte-byte du kit w33
   [f00b039d…] et du kit w35p5 ; la faute « LEMME INTROUVABLE » est nommée
   au projet, le lecteur la détecte), même ulimit, budget 14 400 s — le
   budget mur-L1a du notebook W33 ; si une paire bute : la frontière gagne
   son point — publié tel quel (la doctrine v0.39.0) ;
6. SCELLE : preuves-geste1-<horodatage>/ — les sorties brutes, le journal
   (chaque commande, chaque empreinte, chaque durée, chaque exit), les
   empreintes sha256 de chaque pièce, synthese-geste1.json + rapport.txt
   (les verdicts LUS DES PIÈCES, jamais un statut tapé) ;
7. RETOURNE : preuves-geste1-<horodatage>.zip au dossier du kit + la copie
   au répertoire personnel WSL — LE GESTE DU RETOUR AU COFFRE /archive/test
   DEMEURE CELUI DU MAÎTRE (aucun jeton ne vit au kit — D87/D183).

## 2. Les frontières nommées (jamais habillées)

- LE SEUIL RAM : si le WSL voit moins de 11 Gio (le budget Colab 12,7 Go −
  1,5 Gio), le moteur REFUSE AVANT TOUT (le bac 4 Go buta à la paire 12 —
  un run sous le seuil produirait un mur FAUX, jamais un verdict) et nomme
  le remède : le `.wslconfig` (`[wsl2]` `memory=24GB`) + `wsl --shutdown`.
- L'ÉCART WSL/HÔTE : si l'hôte Windows porte nettement plus de RAM que le
  WSL n'en voit, le moteur COURT QUAND MÊME (les paires sont valides à tout
  budget ≥ 11 Gio) MAIS L'ÉCART EST NOMMÉ au journal, au rapport et à la
  console — la composition à 24 Gio exige le .wslconfig, le moteur ne
  l'écrit JAMAIS lui-même (la machine du maître ne se configure pas seule).
- LES GESTES 2 À 6 NE SONT PAS COUVERTS : le RV64 physique, le compteur NV,
  dudect multi-machines, la bascule métal nu et la loupe exigent du matériel
  réel qu'aucun exe n'autonome — le CONSIGNE-MAITRE.txt reste LA référence.
- L'EXE N'EST PAS EXÉCUTÉ AU BAC (pas de Windows au bac — la limitation
  nommée du v200, reconduite) : la logique est celle du .bat éprouvé, le
  .bat DEMEURE LE REPLI.
- LE MOTEUR EST ÉPROUVÉ AU BAC AU MÉCANISME SEUL (la loi : un autotest
  n'éprouve que le mécanisme, jamais la machine) : l'installation, la boucle,
  le lecteur de verdicts, l'empaquetage — le bac 4 Go donnera son mur NOMMÉ
  (exit 251 attendu, le précédent w35p5), jamais un verdict de machine.

## 3. Les pièces livrées

`PLAN-GESTE1-0CLIC.md` (gelé) · `moteur_geste1.py` (l'autonome) ·
`GESTE1-0CLIC.bat` (le clic Windows — le repli éprouvé) · `GESTE1-0CLIC.sh`
(le clic du labo) · `sources-exe/GESTE1-0CLIC.c` + `GESTE1-0CLIC.exe` (zig cc
0.17.1, x86_64-windows-gnu — le patron v200) + `NOTE-COMPILATION.txt` ·
`modele/` (CF3-v3d.spthy + les DIX paires — byte-byte du kit w35p5, recoupés
sha256) · `CONSIGNE-MAITRE.txt` (byte-byte) · `LISEZMOI-GESTE1-0CLIC.txt` ·
`MANIFESTE-KIT.txt` · `TRIADE_kit_geste1_machine_0clic_v100.zip` (au coffre
/livrables) · `rapport-geste1-0clic.txt` (le vécu du bac, mécanisme seul).

## 4. Les budgets (gelés)

- Les paires : 600 s chacune (le CONSIGNE), ulimit -v = RAM − 1,5 Gio ;
- La composition : 14 400 s (le budget mur-L1a du notebook W33 — le
  précédent A100 : le mur trancha à 805 s à 82 Gio, 618-1 054 s à 22 Gio) ;
- L'installation : 1 800 s par téléchargement, l'échec nommé à l'expiration ;
- Le seuil : 11 Gio visibles, sinon REFUS nommé avant tout geste.

## 5. La livraison

Le zip au coffre /livrables (TRIADE_kit_geste1_machine_0clic_v100.zip), le
geste du maître : déziper → double-cliquer GESTE1-0CLIC.exe → attendre la
fin (le journal défile, les dix paires puis la composition) → rapporter
preuves-geste1-<horodatage>.zip au coffre /archive/test (la route du
06/12/2026). Le labo lira les pièces, dérivera PREUVES-STATUTS.json depuis
elles, consignera l'Entrée.
