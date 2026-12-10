# LE PLAN GELÉ — TERRAIN P4, LA VOIE v103 (gelé AVANT la construction, S02, le 10/12 à ~13:40 Paris)

## LA DONNÉE
Le retour v102 : le contrôle vécut, les trois essais moururent à +31 ms code 0,
la K6F ne courut pas — le site est LE DÉMARRAGE DU MOTEUR au poste ; la voie
(statique indécise) : WM_QUIT déjà dans la file OU GetMessageW rendant −1.

## L'INSTRUMENT (la copie de laboratoire — jamais la pièce)
- loupe-voie.exe = la pièce + DEUX patchs nommés (42 octets, rien d'autre) :
  (1) le stub de la voie au .fin de win-03 (@0x15fb, 40 o) : le retour de
      GetMessageW sauvegardé en r10d, GetLastError appelé au même geste
      (IAT 0x3148), la voie encodée en eax (0x111 si WM_QUIT ; GLE | 0x10000
      si −1), l'épilogue d'antan intégral reconduit ;
  (2) mov ecx,eax à @0x5d77 (2 o) : ExitProcess(eax) — le code de sortie
      devient la voie.
- La table de déchiffrement : 273 = WM_QUIT ; 65536+X = −1 avec GLE=X ;
  0 = avant la boucle ; 1 = E1/E2 ; autre = fait nouveau.

## LES GESTES (numérotés)
1. LA LECTURE DES SITES (les octets réels recoupés à la notation AVANT
   l'écriture) ;
2. LA COPIE PATCHÉE (exactement 42 octets, tout autre octet identique) ;
3. LA GARDE DU DÉSASSEMBLAGE (chaque instruction du stub recoupée au plan,
   les sauts aux cibles exactes — le stub ne quitte JAMAIS le bac sans elle) ;
4. LE PILOTE .bat (ASCII CRLF — le patron des repli d'antan) : le contrôle
   VITRINE-REF + les trois essais + la table de déchiffrement imprimée + le
   journal écrit au dossier ;
5. LE KIT (loupe.exe, loupe-voie.exe, temoin-rejeu.bin, VITRINE-REF.exe, le
   .bat, le LISEZMOI, le MANIFESTE) — testzip, les pièces byte-byte ;
6. LA CONSIGNE AU MAÎTRE (le geste de 30 secondes, le lien direct du zip) ;
7. LES REGISTRES (fiche CH-10, journal d'annexe, tableau, les trois bords).

## LES CIBLES (pré-enregistrées, jamais re-tirées)
- La voie LUE au poste (l'un des codes de la table — ou un fait nouveau
  consigné tel quel) ;
- SI la fenêtre vit : LA SÉQUENCE K6F COURT AU MÊME GESTE (la pièce de
  terrain servie — le verdict AU MAÎTRE, la C43).

## LES LIMITES NOMMÉES
- Pas de Windows au bac : le stub ÉPROUVÉ au désassemblage, jamais à
  l'exécution — la limitation d'antan reconduite.
- L'instrument NOMME, il n'interprète JAMAIS.
- La pièce JAMAIS touchée ; les arbres signés intacts.
