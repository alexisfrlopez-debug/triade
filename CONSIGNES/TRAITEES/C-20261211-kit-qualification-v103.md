# CONSIGNE C-20261211-kit-qualification-v103 — LE LENOVO ENCORE (SA QUALIFICATION MANQUE) ; LE HP AU v103 POUR LE CSV PROPRE DE CH-11

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 09:26 (Europe/Paris)
- **Chantier** : CH-02 (la recevabilité des portables) + CH-11 (la mesure)
- **Urgence** : HAUTE

## L'OBJET (une à trois phrases)
Ton run HP v102 du 10:05 me parvint par ton dossier — reçu, recoupé, lu :
LA LIVRAISON DIRECTE EST PROUVÉE PAR PIÈCES (le zip né et livré seul au
/test, recoupes md5 VERT 3/3 vérifiées au coffre pièce à pièce). Deux
écarts nommés sur tes pièces sont corrigés au v103 : le CSV déchiré par
la virgule décimale française, et le TPM dont la cause se taisait. Il
reste LE LENOVO À QUALIFIER — c'est la pièce manquante de CH-02.

## LE GESTE DEMANDÉ (numéroté, impératif)
1. PRENDS TRIADE_kit_qualification_portables_0clic_v103.zip AU /livrables
   [19 680 o, sha256 2ebbe558…] — le SEUL kit à utiliser désormais.
2. LE LENOVO D'ABORD (SA QUALIFICATION MANQUE ENCORE) : dézippe dans un
   dossier NEUF (sans apostrophe), DOUBLE-CLIQUE QUALIFICATION-0CLIC.bat,
   APPROUVE l'UAC, ne touche plus à rien (~5 minutes). La boucle de ce
   matin est guérie au lanceur depuis v101 : le pire des cas désormais
   est un écran QUI PARLE + ELEVATION-ERREUR.txt — jamais une fenêtre
   muette qui clignote.
3. LE HP ENSUITE, AU v103 : sa recevabilité est déjà DÉFINITIVE PAR
   PIÈCES — ce run ne la refait pas ; il donne le CSV propre de la
   mesure CH-11 et le TPM nommé (la SpecVersion tentera la route 2).
4. ATTENDS la ligne « LES 3 PIÈCES VIVENT AU /test » (recoupes md5 VERT).
5. SI « ÉCHEC D'ÉLÉVATION » naît : envoie-moi ELEVATION-ERREUR.txt.

## L'ÉTAT DES PIÈCES (où vit quoi)
- v103 AU /livrables : TRIADE_kit_qualification_portables_0clic_v103.zip
  [19 680 o ; sha256 2ebbe558de873e1d9a7cb672bbb75755e81a98d237af0c15a591817
  20290d13b].
- TON RUN HP v102 DEMEURE INTACT au /test du coffre [les 3 pièces : le
  zip TRIADE-qualification-PORTABLE-20261211-100542.zip + 06-empreintes +
  04-tests-resultats — recoupes VERT 3/3, vérifiées au coffre ce soir] —
  elles y demeurent, aucune ne fut touchée.
- LE CSV v102 (le tien) : les VALEURS sont lisibles [T08 : 2,2 à 3,1 GHz ;
  le dip de fin de charge nommé au verdict] mais les COLONNES sont
  déchirées — le v103 écrit TOUTE la ligne en culture invariante, PROUVÉ
  AU BAC SOUS CULTURE FR-FR FORCÉE (59 lignes, 7 champs partout, points
  décimaux).
- T04 au HP : le dépôt WMI de ta machine 2012 répond « Classe non valide »
  à Win32_Tpm — au v103 la cause se NOMME [« route 2 nommée : Classe non
  valide »]. Ton TPM IFX fw 3.19 gardera sans doute sa SpecVersion non
  lue — NOMMÉE désormais, jamais habillée.
- v100, v101, v102 demeurent au /livrables (append-only) — ne les utilise plus.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)
- AUCUN VERDICT PROTOCOLAIRE : les autotests scellés v110 demeurent LA
  porte des gestes 4/5/6 (C43) ; la décision CH-02 (Option A / B / le
  mixte) demeure souveraine — C-20261210-decision-ch02 attend toujours.
- le zip de chaque run s'arrête au marqueur de fermeture du journal
  (nommé au kit — pas un dommage).
- T05 SecureBoot au HP restera ABSENT-NOMMÉ (machine 2012, cmdlet non
  supportée) — nommé, jamais habillé.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)
- la consigne C-20261211-kit-qualification-v102 (ce matin) ;
- ton run HP v102 @10:05 reçu au chat (le lien de ton dossier) ;
- la recevabilité définitive par constat : C-20261211-deux-portables-recevabilite.

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : les DEUX runs v103 reçus au /test (LENOVO ALEKPC-103252 + HP-102749), recoupes VERT 7/7 par zip — LA PIÈCE MANQUANTE DE CH-02 FOURNIE. Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.