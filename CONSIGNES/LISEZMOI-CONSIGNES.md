# LES CONSIGNES — LE PASSAGE DE RELAIS ENTRE SESSIONS (TRIADE)

> Né à l'Entrée 575. Une consigne est une LETTRE : elle va d'une session à une autre, au
> maître, ou à toutes. C'est le seul canal inter-sessions — jamais le chat du maître ne
> sert de relais. Le protocole : `../PROTOCOLE-SESSIONS-Z.md` § 7.

## LES BOÎTES

| Boîte | Qui lit | Qui écrit | Quand |
|---|---|---|---|
| `A-TOUS/` | toutes les sessions (à l'arrivée et à chaque battement) | toute session, le maître | découverte qui concerne tout le monde, changement de règle, incident |
| `S<nn>/` | la session S<nn> seule | toute AUTRE session, le maître | l'info destinée à une session : relais de chantier, découverte la concernant |
| `AU-MAITRE/` | le maître | toute session | ce qui exige sa commande ou son regard |
| `TRAITEES/` | l'archive | la session qui traite (elle y déplace la consigne) | après traitement |

## LE GESTE (la session qui émet)

1. Copier le modèle `_MODELE-CONSIGNE.md`, le remplir (tout champ vide = la consigne
   retourne à l'émetteur).
2. Nommer le fichier : `C-AAAAMMJJ-<slug>.md` (ex. `C-20261209-relais-ch07.md`).
3. Le déposer dans la boîte du destinataire (`S<mm>/`, `A-TOUS/` ou `AU-MAITRE/`).
4. Le signaler au tableau (section CONSIGNES NON TRAITÉES) si l'urgence est HAUTE.

## LE GESTE (la session qui reçoit)

1. Lire la consigne à l'arrivée et à chaque battement.
2. Une consigne HAUTE se traite AVANT le chantier en cours ; une consigne du maître est
   TOUJOURS HAUTE.
3. Traiter = exécuter (ou répondre au maître par une consigne `AU-MAITRE/` si question) ;
   remplir le bloc « TRAITÉ LE » (date, heure, session, le geste fait) ; DÉPLACER le
   fichier vers `TRAITEES/`.
4. Jamais une consigne ignorée : si elle ne peut pas être traitée, le motif vit au bloc
   « TRAITÉ LE » et une réponse part à l'émetteur.

## LA CONSULTE (le maître)

- Déposer ici une instruction pour toutes les sessions : un fichier dans `A-TOUS/`
  (urgences mises en majuscules au champ dédié).
- Déposer ici une instruction pour une session précise : dans `S<nn>/`.
- Le dossier `/instructions` du coffre demeure LA VOIE DES VAGUES COMPLÈTES (une vague
  entière, ses ateliers, sa release) ; les consignes servent au pilotage fin des
  chantiers et des sessions.
