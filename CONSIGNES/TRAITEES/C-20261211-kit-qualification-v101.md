# CONSIGNE C-20261211-kit-qualification-v101 — LE CORRECTIF DU KIT : ARRÊTE LA BOUCLE WIN 11, REPRENDS AUX DEUX MACHINES

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 08:44 (Europe/Paris)
- **Chantier** : CH-02 (la recevabilité des portables) + CH-11 (la mesure)
- **Urgence** : HAUTE

## L'OBJET (une à trois phrases)

Tu lanças le kit v100 aux deux portables. Le Lenovo Win 11 fit clignoter la
fenêtre cmd en boucle ; le HP Win 10 parut courir sans souci MAIS le /test du
coffre demeure VIDE — aucune pièce ne s'y livra (constaté par la route relais
à 09:36 : le dossier porte zéro pièce).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. ARRÊTE LA BOUCLE au Lenovo : REDÉMARRE le PC (ou Gestionnaire des tâches →
   fin de tâche des cmd.exe). AUCUN DOMMAGE : la boucle vit AVANT le moteur —
   rien ne fut collecté ni envoyé depuis le Lenovo.
2. NE RELANCE PAS v100.
3. PRENDS TRIADE_kit_qualification_portables_0clic_v101.zip AU /livrables
   [16 906 o, sha256 90d97ae3…], dézippe-le dans un dossier NEUF (un chemin
   sans apostrophe, par prudence), DOUBLE-CLIQUE QUALIFICATION-0CLIC.bat,
   APPROUVE l'UAC, puis ne touche plus à rien — ~5 minutes.
4. REFAIS LE MÊME GESTE SUR LE HP : son run v100 courut mais sa livraison
   n'atteignit pas le /test — v101 relancera la route au complet. Si tu veux
   la cause exacte du premier run AVANT de relancer : le fichier
   sorties\…\07-rapport-livraison.txt sur le HP la porte, NOMMÉE.
5. SI UN ÉCRAN ROUGE « REPLI » APPARAÎT ENCORE : les sorties vivent dans
   sorties\ à côté du kit — DEPOSE le zip à la main au /test du coffre, et
   dis-moi ce que porte le 07-rapport-livraison.txt.
6. SI UN ÉCRAN « ÉCHEC D'ÉLÉVATION » APPARAÎT (la garde anti-boucle a
   travaillé) : ENVOIE-MOI ELEVATION-ERREUR.txt (à côté du kit) — il porte
   la cause complète, nommée.

## L'ÉTAT DES PIÈCES (où vit quoi)

- v101 AU /livrables : TRIADE_kit_qualification_portables_0clic_v101.zip
  [16 906 o ; sha256 90d97ae33ce310e96651eea45a1b6f3fd912df4ed5733a3446fd6659025088ff].
- LE CORRECTIF v101 : le test d'élévation « net session » (renvoie FAUX sur
  certaines Windows 11 MÊME EN ADMINISTRATEUR — la cause nommée de la boucle)
  remplacé par « fltmc » (le filtre du noyau) ; UNE GARDE ANTI-BOUCLE (arrêt
  net, l'écran parle, plus de fenêtre muette) ; le fichier ELEVATION-ERREUR.txt
  qui porte la cause ; les fins de ligne CRLF (les labels goto l'exigent).
- LE MOTEUR DEMEURE INCHANGÉ BYTE-BYTE (sha256 98d21c3d…) : les sept phases,
  la batterie T01-T11, l'empesage, la livraison — identiques au v100 éprouvé
  au bac (ses sorties portent l'étiquette interne « v100 », nommée pour qu'aucun
  écart ne se taise).
- v100 demeure au /livrables (append-only) — ne l'utilise plus.
- le /test du coffre : VIDE au constat de 09:36 (route relais, identité
  vérifiée alexis.fr.lopez@gmail.com).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- la boucle Win 11 n'ÉCRIVIT RIEN : elle vit avant le moteur — la machine est
  saine, aucun fichier créé, aucun envoi.
- le HP « sans souci » : sa fenêtre de fin put être close sans lire le
  message du repli — le 07-rapport-livraison.txt sur le HP porte la cause
  exacte de la non-livraison, nommée (jamais muette).
- AUCUN VERDICT PROTOCOLAIRE ne sortira du kit : les autotests scellés v110
  demeurent LA porte des gestes 4/5/6 (C43) ; la décision CH-02 (Option A /
  B / le mixte) demeure souveraine — le kit qualifie LA MACHINE, rien de plus.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- la consigne C-20261211-kit-qualification-portables (v100, ce matin) ;
- le retour du maître au chat le 11/12 : « je viens de lancer le kit sur
  l'ordi en win 10 et celui en win 11. pas de souci particulier pour win 10
  mais pour win 11 la fenêtre cmd n'arrête pas de s'ouvrir et se fermer » ;
- la recevabilité définitive par constat : C-20261211-deux-portables-recevabilite.

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : le run PORTABLE-20261211-094618 reçu (~2 min de saisie du correctif, le geste le plus rapide de la maison). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.