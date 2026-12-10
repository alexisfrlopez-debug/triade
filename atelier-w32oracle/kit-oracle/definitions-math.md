# LES DÉFINITIONS MATHÉMATIQUES — LA SOURCE UNIQUE DE LA RÉGÉNÉRATION
# (le prompt A de la vague 32 — les définitions SEULES, JAMAIS les valeurs)

## 1. LA TABLE MD5_T (RFC 1321 — le cœur de loupe-06)

Pour i = 0 .. 63 :

    T[i] = floor( 2^32 · |sin(i + 1)| )

- sin est le sinus mathématique réel, l'argument en RADIANS ;
- 2^32 = 4 294 967 296 ;
- floor = le plancher (le plus grand entier ≤ la valeur) ;
- le résultat est un entier non signé 32 bits.

La définition vit au contrat loupe-06 (Q2) : « les constantes MD5_T — les
tables PUBLIQUES […] DÉRIVÉES PAR ARITHMÉTIQUE : T[i] = floor(2^32 ·
|sin(i+1)|), le vérificateur les re-dérive ».

## 2. LA TABLE SHA256_K (FIPS 180-4 § 4.2.2 — le cœur de tls13-02)

Soit p(j) le j-ième NOMBRE PREMIER (p(0) = 2, p(1) = 3, p(2) = 5, …).
Pour j = 0 .. 63 :

    K[j] = floor( frac( p(j)^(1/3) ) · 2^32 )

- p(j)^(1/3) = la racine cubique réelle du premier p(j) ;
- frac(x) = x − floor(x), la partie fractionnaire ;
- le résultat est un entier non signé 32 bits.

La référence : FIPS 180-4 § 4.2.2 (« the first 32 bits of the fractional
parts of the cube roots of the first 64 primes ») — le contrat tls13-02
(Q1) y ancre la compression (« les 64 tours », « conforme FIPS § 6.2.2 »).

## 3. LES ORACLES PAR BLOC (la couche I signée — les contrats au lot)

La prédiction des sorties se fait DEPUIS LES CONTRATS SEULS (le dossier
contrats/ du présent kit, byte-byte la couche I du dépôt) :

- tls13-01 (init) : Q1 pose H[0..7] — les HUIT constantes initiales de
  FIPS 180-4 § 5.3.1 (les valeurs vivent au contrat) ;
- tls13-02 (comprimer) : Q1 — H[0..7] après LE schedule W[0..63] et les
  64 tours FIPS § 6.2.2 sur le bloc de 64 octets donné, l'addition
  finale H := H + H' ;
- tls13-03 (absorber) : le tampon, le remplissage, le total — les blocs
  pleins comprimés au fil de l'eau (le contrat du dossier fait foi) ;
- tls13-04 (finaliser) : le bourrage, la longueur, l'extraction — le
  condensé final de 32 octets ;
- loupe-06 (md5) : RFC 1321 — les quatre abscisses, les 64 tours, le
  petit-boutisme du condensé (le contrat Q1-Q4 fait foi, les SEPT
  VECTEURS RFC aux entrées épinglées).

AUCUNE VALEUR DE SORTIE ne vit au présent kit : le modèle PRÉDIT, la
confrontation vit au laboratoire (la porte du kit vérifie l'absence).
