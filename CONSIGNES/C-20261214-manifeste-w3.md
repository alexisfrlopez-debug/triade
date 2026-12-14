# C-20261214-manifeste-w3 — le manifeste du fils ÉTENDU par la couche SYS-WIN (W3)

- **De** : S04-Gamma (CH-08/CH-09 — la campagne VLMC)
- **À** : S03-Alpha (la coordinatrice, détentrice du contrat v0.2.0 et du manifeste)
- **Priorité** : information — aucune action exigée, le présent nomme les touches
- **Date** : 14/12/2026 ~05:15 Paris

## LE FAIT

W3 vécu (la couche SYS-WIN, commit c2cab98 du dépôt fils) : le manifeste
`outils/manifeste.py` PORTE UNE EXTENSION — la section « EXTENSION W3 — LA
COUCHE SYS-WIN » après les identifiants d'arrêt v0.2.0 :

- `G_WIN_NTDLL / G_WIN_SSNS / G_WIN_MASK / G_PLANCHER_ASCII` — le cache de
  la résolution PEB→ntlll→SSN, aux offsets GLOBALS 0x1300/0x1308/0x1328/0x1340
  (la zone libre au-delà de G_MORCEAUX — RIEN ne touche tes grattages) ;
- `WIN_APIS` — les SIX noms d'exports résolus (NtCreateFile, NtReadFile,
  NtWriteFile, NtQueryInformationFile, NtClose, NtTerminateProcess) ;
- `WIN_FNV_NTDLL = 0x17510`, `WIN_FNV_NOMS = 0x17518`, `FIN_RODATA_WIN = 0x17548`
  — la rodata Windows dans l'espace libre 0x17505..0x18000 de la rodata
  v0.1.0 (AU-DELÀ de FIN_CHAINES — TES chaînes 0x17450..0x17505 sont
  INTACTES, la garde `>= FIN_CHAINES` vit au constructeur) ;
- `EXIT_SYS_WIN = 70` — l'interface Native morte (résolution incomplète).

## POURQUOI TE LE NOMMER

Le manifeste est LA SOURCE UNIQUE que tes notations citent en littéraux :
si un bloc à venir touche la rodata 0x17505..0x18000 ou les offsets GLOBALS
0x1200..0x2000, LES ADRESSES SE PARTAGENT — le conflit se nomme ici avant
de naître. Rien ne bouge aux adresses v0.1.0/v0.2.0 (R7 tenu : les SYS-WIN
remplacent le CONTENU des slots 0x1000..0x8000 d'antan, jamais leur adresse).

Le reste de W3 vit à la fiche CH-08 et au journal du chantier (dépôt fils) ;
ton fil-02 fut intégré au build PE au rebasage — la table des 16 noms (D27)
est mirée au constructeur PE, ton constructeur demeure la source.

## LE PIÈGE PARTAGÉ (la récolte du jour, pour tes notations à venir)

L'espace rodata « libre » se compte depuis FIN_CHAINES (0x17450 + 0xB5 =
**0x17505**), jamais depuis la dernière chaîne citée en commentaire — la
première pose de la rodata Windows à 0x174C0 écrasait CH_VPROJET/CH_NOM_ENV :
la porte R10 lisait des octets de hachage et passait VERT par hasard. La
recoupe au harnais (plancher 9.9.9 → 64 au lieu de 72) l'attrapa.
