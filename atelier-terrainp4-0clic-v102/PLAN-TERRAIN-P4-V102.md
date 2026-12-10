# LE PLAN DE LA v102 — LE KIT D'INSTRUMENT DU DÉMARRAGE (gelé avant la construction)

- **Chantier** : CH-10 P4 — la pièce de terrain de l'écriture à indice négatif (le RESTE (a))
- **Session** : S02 · **Date** : 10/12/2026 · **Ce plan précède la construction** (le précédent v100/v101 : le plan gelé avant la modification, la cause prénommée)

## LA DONNÉE QUI COMMANDE (le retour du maître au chat, après la consigne retour-v101)

« **la fenêtre Loupe ne s'ouvre pas** » — le geste qui discrimine vécut SA
BRANCHE 2 : la fenêtre ne s'ouvre pas NON PLUS HORS PILOTE (le .bat, le
double-clic). Ce n'est pas le contexte du pilote qui tue : c'est **LE DÉMARRAGE
DU MOTEUR** au vrai Windows 10.0.19045. La v102 naît donc **KIT
D'INSTRUMENT**, comme promis au diagnostic : « le site de la mort sera nommé
par les faits, pas deviné ».

## CE QUE LE SOURCE ÉTABlit (lu au bac avant de construire — la pièce jamais touchée, sha256 c1115105… demeuré)

1. **loupe-09 (WinMain) n'a que DEUX sorties** : la vitrine impossible
   (MessageBoxW + ExitProcess(1) — aucune fenêtre d'explication ne vécut au
   poste, le code lu fut 0) et **ExitProcess(0) APRÈS LE RETOUR DE LA BOUCLE
   win-03** — la seule sortie muette code 0.
2. **win-03 est sain** (l'héritage scellé démo) : MSG sur sa propre pile
   ([rsp+0x20..0x50] = 48 o exacts), hwnd NULL, filtre 0/0, alignement 16
   juste (5 pushes + 0x50 ≡ 0 mod 16 au call), `test eax,eax ; jle` couvrant
   0 (WM_QUIT) ET −1 (l'erreur).
3. **Personne ne poste WM_QUIT au démarrage** : loupe-18 (PostQuitMessage)
   n'est joint que par WM_CLOSE/WM_DESTROY, qu'aucun message de démarrage ne
   route.
4. **Le code de c1115105 est OCTET-IDENTIQUE à celui de dev.8 (054de960)** —
   le port 0.1.1 ne toucha que le qword version et les sommes R10 (« 0 octet
   ailleurs », la dette [R10-PÉRIMÉE] soldée) ; or dev.8 VÉCUT au poste d'antan
   (Windows 11 10.0.26300, la vitrine vivante, codes 0 et 0) → **la variable
   qui reste est LE POSTE**.
5. **Écart latéral nommé au source** : le parseur de ligne de commande de
   loupe-09 prend le chemin AVEC SON GUILLEMET OUVRANT quand l'argument est
   quoté (le .bat, le double-clic quotent) → CreateFileW échoue → le panneau
   « refus système » ; LA FENÊTRE S'OUVRE QUAND MÊME — ce n'est PAS la cause
   de la mort, mais c'est un écart du domaine à consigner (l'essai 3 le
   servira si la fenêtre vit).

## LE PÉRIMÈTRE DE LA v102 (rien d'autre ne bouge)

1. **LA CURE v101 RECONDUITE ENTIÈRE** : la ligne de commande au tampon
   inscriptible (la garde garde_createprocess.py VERTE sur la source), la
   ligne de vie du pid, le verdict écrit dans tous les chemins, le zip de
   retour, le patron GUI 0-clic.
2. **[1/7] LE CONTRÔLE** : VITRINE-REF.exe — une fenêtre minimale aux
   PARAMÈTRES MÊMES de loupe-09 (classe WNDCLASSEXW 80 o née memset-zéro,
   fond NULL, menu (LPCWSTR)5, style 0x00EF0000, CW_USEDEFAULT, 640×480,
   SW_SHOW, LA MÊME BOUCLE `while (GetMessageW(...) > 0)`) ; seul ajout
   délibéré : un WM_PAINT minimal (lisible à l'œil en 2 s). Si elle vit,
   l'instrument est calibré ; si elle meurt, **LE POSTE EST LE SITE**.
3. **LA GUETTE À 10 ms** (les 200 ms du v101 ne voyaient pas un éclair) :
   par passe — EnumWindows (la fenêtre du pid, sa classe, sa visibilité),
   WaitForSingleObject(proc, 10) ; les faits datés EN MILLISECONDES : la
   fenêtre vécut de +X ms à +Y ms ; la mort à +T ms, le code NOMMÉ.
4. **TROIS ESSAI×** : (1) la ligne du harnais `loupe.exe temoin-rejeu.bin`,
   (2) `loupe.exe` seul (la vitrine vide), (3) `loupe.exe "chemin absolu"`
   (la ligne du .bat). **SI la fenêtre vit au terme de l'essai 1, LA SÉQUENCE
   K6F COURT SUR ELLE** (les phases v101 : géométrie 640×440 → End →
   WM_VSCROLL SB_PAGEDOWN ×24 → WM_CHAR '4','d' → observation 2 s → double
   clôture → verdict de pilote) — la pièce serait SERVIE au même geste.
5. **[5/7] LA SYNTHÈSE + [6/7] LE VERDICT D'INSTRUMENT** : nommé par les
   faits (contrôle vivant/mort ; essais morts/vivants ; fenêtres vues un
   éclair ou jamais) — JAMAIS habillé (la C43) ; la pièce K6F demeure SANS
   VERDICT tant que la séquence n'a pas couru.
6. Le retour : preuves-terrain-p4-v102.zip (journal + constat) au dossier
   du kit → /test du coffre. LE REPLI .BAT DEMEURE (le texte porte la
   mention v102 et le renvoi à l'instrument si la fenêtre n'apparaît pas).

## LES ÉPREUVES AU BAC (la limitation nommée reconduite : pas de Windows ici)

- le cœur portable rééprouvé à la cible Linux (les vecteurs canoniques
  sha256, le témoin 125282f6… IDENTIQUE, crc32 cbf43926, l'assembleur zip) ;
- LA GARDE garde_createprocess.py sur la source (et sur VITRINE-REF.c) :
  VERT ;
- les deux exe recoupés par `file` (PE32+ GUI) et leurs sha256 au manifeste ;
- le zip du kit recoupé par testzip + les pièces scellées BYTE-BYTE.
