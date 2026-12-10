LE PROMPT 7 DE LA VAGUE 35 — LA GARDE DE RELEASE MÉCANISÉE (l'Entrée 539)
=========================================================================
La commande du maître « go prompt 7 » — la porte fail-closed vécue aux pièces,
au dépôt, la tâche 3 DÉPLOYÉE au labo, la tâche 2 livrée en kit (la cérémonie
demeure le geste du maître).

1. LA GARDE (scripts/vague35/garde_release.py — les SIX refus nommés)
   JETON-ABSENT · JETON-NON-VERIFIE (openssl hors ligne) · ANCRE-INCOHERENTE
   (le témoin recoupe les pièces du pack) · LISTE-NON-SIGNEE ·
   SOURCE-NON-PRESCRIPTIVE · DUMP-NON-ZEROISÉ.

   LA BATTERIE VÉCUE À LA PRÉSENTE SESSION :
   - la garde aux éditions vivantes (v0.38.0, v0.39.0) : les TROIS jetons
     VIVANTS chacune, openssl hors ligne OK, le témoin recoupé — VERT ×2 ;
   - LE FAIT NOMMÉ au premier passage : la garde REFUSA — SOURCE-NON-
     PRESCRIPTIVE, REPRISE_PROJET.md : l'empreinte diverge. La cause est
     nommée : le registre vivant avança des blocs 537/538 SANS la
     régénération de l'entrée correspondante de la liste blanche (la pose
     d'antan datait de l'Entrée 535). LA GARDE ATTRAPA LA DÉRIVE — c'est son
     office ; le remède (l'acte délibéré : la régénération de l'entrée) fut
     vécu AU GESTE DU MINTING (voir §4) et à la clôture de l'entrée ;
   - LES CINQ CONTRÔLES NÉGATIFS : 5/5 — RENFORCÉS à la présente : les
     contrôles 1, 3 et 4 n'étaient que simulés d'antan (les sorties imprimées
     sans appeler la garde) ; les fonctions furent paramétrées (sec/liste/
     etat/racine) et les contrôles courent désormais sur COPIES réelles —
     le jeton .tsr retiré d'une copie du sec → JETON-ABSENT ; le jeton muté →
     JETON-NON-VERIFIE (openssl refuse) ; la liste modifiée sur copie →
     LISTE-NON-SIGNEE (l'état consigné diverge) ; le prescrit à l'empreinte
     mutée sur copie → SOURCE-NON-PRESCRIPTIVE ; le dump non zéroïsé →
     DUMP-NON-ZEROISÉ ;
   - LE TEST DE RESTAURATION : les jetons v0.38.0 re-vérifiés hors ligne une
     vague plus tard — VERT (le remède de la vague 34 tient).

2. LA TÂCHE 3 — LE MODULE NATIF DE ZÉROÏSATION, DÉPLOYÉ AU LABO
   secure_zero.c + autotest_secure_zero.c + build_autotest.sh :
   - LE GESTE : mlock (la page verrouillée, aucun swap) ; LA ZÉROÏSATION au
     travers d'un POINTEUR VOLATILE vers memset (inélidable — la borne
     Python best-effort nommée depuis CF2) PUIS LA RELECTURE OCTET PAR OCTET
     (fail-closed : le retour rend l'index du premier octet survivant) ;
     dumpable cleared (prctl PR_SET_DUMPABLE, 0 — le noyau ne core-dump plus
     le processus) ;
   - L'AUTOTEST AUX VECTEURS PUBLICS : 19/19 VERT aux TROIS niveaux
     d'optimisation (-O0, -O2, -O3 — le compilateur ne peut ni élider ni
     réordonner) : la phrase publique (55 o) · le motif public 0xA5 (64 o) ·
     l'octet seul (1 o) · la page entière (4 096 o) · le franchissement de
     page (8 192 o, LCG public graine 20261206) · la taille non alignée
     (97 o) — mlock VERT au bac, dumpable 1 → 0, la relecture tout nul ;
   - LE CONTRÔLE NÉGATIF : le « dump non zéroïsé » (un octet vivant planté au
     dix-huitième) REFUSÉ à l'octet 18 — la porte attrape ;
   - LE LABO, JAMAIS LE COFFRE : le module n'ouvre AUCUN fichier ; les phrases
     de test sont PUBLIQUES et MARQUÉES ; aucune pièce du coffre réel n'est
     touchée (la sortie intégrale : autotest-sortie.txt).

3. LA TÂCHE 2 — LA CÉRÉMONIE D'ÈRE ED25519 : LE KIT LIVRÉ, LA DETTE NOMMÉE
   CEREMONIE-ERE-ED25519.md : les règles gravées (la clé privée naît et vit
     hors ligne chez le maître, seuls .sig et .pub.pem quittent sa machine,
     le geste daté consigné au journal) et LE GESTE EXACT (genpkey · pkeyutl
     -sign -rawin · la vérification) ;
   LA VOIE MÉCANISÉE ET PROUVÉE (l'épreuve ad hoc, clé de LABORATOIRE
   jetable — jamais la clé d'ère) : epreuve-adhoc-ed25519.txt — 3/3 : la
   signature vérifiée VERT À LA COMMANDE EXACTE DE LA GARDE ; la liste mutée
   REFUSÉE (Signature Verification Failure) ; la signature mutée REFUSÉE.
   LA CORRECTION DE LA GARDE (nommée) : la vérification Ed25519 exige
   -pubin -rawin sous openssl 3.x (PureEdDSA, le message brut, la clé
   publique seule) — la commande fut corrigée et prouvée à l'épreuve. Le
   jour de la cérémonie, seul le changement de clé reste.
   LA DETTE DEMEURE NOMMÉE : tant que la cérémonie n'est pas vécue, la liste
   tient le mode non-régression (l'empreinte consignée — toute modification
   refuse).

4. LA MÉCANISATION AU GESTE DE RELEASE — VÉCUE AU MINTING DE LA PARTICIPATION
   v1.4.0 (atelier-participation-v140/mint_v140.py) : l'étape 5 du minting
   EST la garde — le publish REFUSE si elle refuse. VÉCU : la garde refusa
   (la dérive du registre vivant, §1) → l'acte délibéré (la régénération de
   l'entrée REPRISE) → LA GARDE VERTE → le publish 202. LE RECORD 24871564,
   DOI 10.5281/zenodo.24871564 — la première release du projet PASSÉE PAR LA
   PORTE.

5. LE C26 (le statut d'ancrage dérivé du journal) : ZÉRO ROUGE — la porte de
   génération relue aux deux arbres : au dépôt vivant, aucune classe C26 ne
   refuse (les refus y sont C2/C25/C37/C38/V4 — LES REGISTRES DEVANCENT
   L'ÉDITION SCELLÉE [D277 et les lignes de cibles de la 537] : le signal
   conçu de la prochaine édition, jamais un défaut de la garde) ; à l'arbre
   du pack (le complet v0.39.0 extrait + le complément), LA PORTE ENTIÈRE
   VERTE : V1..V7 + L1..L39 zéro résidu.

6. LA MISE À JOUR DES AUTRES PACKS ZENODO (la seconde commande du maître)
   - participation v1.4.0 — LA MISE À JOUR NÉCESSAIRE, VÉCUE : l'INDEX-DOI de
     la v1.3.0 pointait l'édition v0.34.0 et le kit dev v1.4.0 (supersédés) ;
     le pack portait le kit de réplication v1.0.0 d'antan. La v1.4.0 : les
     cinq kits aux versions courantes (complet/présentation/soumission
     v0.39.0 · kit dev v1.4.1 · train v1.1.0), le kit de réplication v1.0.1
     (202 pièces), LE COMPLÉMENT v0.390 (114 pièces : les jetons RFC 3161
     v0.38.0/v0.39.0, la garde, les 95 plans prescrits, la liste régénérée à
     l'arbre du pack), LES HUIT COMMANDES VÉCUES (rapport-v140.txt) —
     86 419 363 o, sha256 c32c85c5…, md5 7d0b719e…, autotest VERT ;
   - corpus v2.1 (24479882) — AUCUNE MISE À JOUR NÉCESSAIRE : les données
     scellées (splits à la graine 20261126, dix rebuilds bit-identiques, le
     canari) sont immuables par construction, aucune pièce neuve ne les
     touche — vérifié au bord ce jour (9 fichiers aux empreintes tenues) ;
   - train v1.1.0 (24701223) — AUCUNE MISE À JOUR NÉCESSAIRE : le contenu
     (les cinq scripts épinglés, les deux notebooks, le vécu des treize
     terrains T4, les dépôts HuggingFace) est inchangé depuis son geste ; les
     cibles manquées qu'il consigne décrivent SES propres runs (demeurées
     telles quelles — jamais habillées) ; l'entraînement RL du prompt 8 est
     au compute du maître, aucune pièce publiée ne le précède ;
   - kit dev v1.4.1 (24803703) — AUCUNE MISE À JOUR NÉCESSAIRE : l'unique
     pièce divergente de la v1.4.1 (la batterie au témoin inéliminable W31)
     demeure la dernière du kit ; les références des pièces du kit pointent
     les CONCEPTS (immuables — le concept résout toujours la dernière
     version), la prose « la séparation des publics » demeure vraie à
     quelque version que ce soit.

LA LOI TENUE : aucune valeur mesurée touchée ; aucun secret affiché ni
commis (le jeton Zenodo lu au fichier, jamais imprimé) ; la dérive du
registre nommée et remédiée à l'acte délibéré, jamais habillée ; les quatre
éditions d'antan aux records publiés INTACTS ; INCOMPLETE demeure
INCOMPLETE.
