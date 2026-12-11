# CONSIGNE C-20261211-kit-qualification-v102 — LE KIT GUÉRI DU VERROU : LANCE LE LENOVO (SA QUALIFICATION MANQUE), PUIS LE HP POUR LA PREUVE DE LIVRAISON

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 09:03 (Europe/Paris)
- **Chantier** : CH-02 (la recevabilité des portables) + CH-11 (la mesure)
- **Urgence** : HAUTE

## L'OBJET (une à trois phrases)

Tes deux runs du HP (v100 puis v101) me parvinrent par ton dossier partagé —
reçus, recoupés, lus : MERCI, le geste du repli vécut. Le HP est QUALIFIÉ
RECEVABLE par ses pièces ; il reste LE LENOVO À QUALIFIER, et le kit porte
maintenant le correctif du verrou qui tua les deux livraisons.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. PRENDS TRIADE_kit_qualification_portables_0clic_v102.zip AU /livrables
   [18 379 o, sha256 06d09356…].
2. LE LENOVO D'ABORD (SA QUALIFICATION MANQUE ENCORE) : dézippe dans un
   dossier NEUF (sans apostrophe), DOUBLE-CLIQUE QUALIFICATION-0CLIC.bat,
   APPROUVE l'UAC, ne touche plus à rien (~5 minutes).
3. LE HP ENSUITE (pour la preuve de livraison directe) : le même geste —
   sa qualification est déjà définitive par tes pièces, ce run éprouve
   la route réparée.
4. ATTENDS la ligne « LES 3 PIECES VIVENT AU /test » (recoupes md5 VERT) —
   cette fois le zip doit naître : le verrou de transcription est guéri.
5. SI l'écran rouge « REPLI » apparaît malgré tout : les sorties vivent dans
   sorties\ — dépose-les comme tu le fis (ton dossier convient) et
   dis-le-moi. SI « ÉCHEC D'ÉLÉVATION » naît : envoie-moi
   ELEVATION-ERREUR.txt.

## L'ÉTAT DES PIÈCES (où vit quoi)

- v102 AU /livrables : TRIADE_kit_qualification_portables_0clic_v102.zip
  [18 379 o ; sha256 06d09356775ebe535f4f71bbcdbc3a6ad3c8ec62cb79e7da42cf03b22f7aef26].
- LA CAUSE NOMMÉE (ton journal HP la porte en entier) : sous Windows
  PowerShell 5.1, la transcription verrouille 05-journal-execution.log EN
  EXCLUSIF — l'empesage et le zip mouraient (« en cours d'utilisation »,
  « Erreur de terminaison (ZipArchiveHelper) ») : le zip échouait, la
  livraison devenait IMPOSSIBLE bien que le jeton fût échangé (T10 VERT,
  0,7 s). v102 : LA TRANSCRIPTION FERME AVANT L'EMPESAGE ; la suite du
  journal vit par une file, flushée en fin de run ; garde sur les
  empreintes (l'écart du v100 — un hash périmé réimprimé — nommé et guéri).
- LA RÉPÉTITION FINALE VÉCUE AU BAC (pwsh 7.4.6 officiel reposé) : le run
  complet aux octets exacts du kit — les 3 pièces livrées au /test,
  recoupes VERT 3/3, puis purgées au geste même (le /test est PROPRE, il
  attend tes runs). LIMITE NOMMÉE : le verrou n'existe pas au bac — la
  preuve définitive attend tes runs Windows.
- TES DEUX RUNS HP : reçus à ton dossier partagé (les deux dossiers
  qualification-PORTABLE-…), recoupés aux empreintes (6/7 — le 05-journal
  ROUGE s'explique et se nomme : il continuait d'écrire après l'empesage),
  le verdict lu au complet.
- LE CONSTAT HP (EliteBook Folio 9470m) : T01 bits-64 RECEVABLE ; T02
  RAM 15,9 Gio RECEVABLE ; T03 DDR3 (2×8 Gio Hynix 1600 MT/s) INFO ;
  T04 TPM PRÉSENT ET PRÊT (IFX, fw 3.19 — SpecVersion non lue) INFO ;
  T05 SecureBoot ABSENT-NOMMÉ (cmdlet non supportée, machine 2012) ;
  T06 timer 10 MHz RECEVABLE ; T07 jitter AVERTI-NOMMÉ (7 préemptions /
  300 000) ; T08 charge INFO (2,1-3,1 GHz sous effort) ; T09 secteur
  RECEVABLE ; T10 route RECEVABLE ; T11 espace RECEVABLE.
- v100 et v101 demeurent au /livrables (append-only) — ne les utilise plus.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- le zip de chaque run contient le journal ARRÊTÉ AU MARQUEUR de fermeture
  (le journal local porte tout) — écart nommé dans le kit, pas un dommage.
- LE LENOVO N'A ENCORE AUCUN RUN : sa boucle v100 fut un artefact du test
  d'élévation (guéri au v101) ; v102 porte le même lanceur.
- AUCUN VERDICT PROTOCOLAIRE : les autotests scellés v110 demeurent LA porte
  des gestes 4/5/6 (C43) ; la décision CH-02 (Option A / B / le mixte)
  demeure souveraine — C-20261210-decision-ch02 attend toujours.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- la consigne C-20261211-kit-qualification-v101 (ce matin) ;
- ton retour au chat (11/12 ~09:55) : le lien de ton dossier aux deux runs ;
- la recevabilité définitive par constat : C-20261211-deux-portables-recevabilite.

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : le run HP PORTABLE-20261211-100542 reçu au /test, recoupes VERT 3/3 (LA LIVRAISON DIRECTE PROUVÉE PAR PIÈCES). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.