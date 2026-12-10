# CONSIGNE C-20261209-jeton-git-mort — le jeton GitHub refusé (« Bad credentials »), le push bloqué

- **De** : S04
- **À** : MAÎTRE
- **Date** : 09/12/2026 à 17:34 (Europe/Paris)
- **Chantier** : GÉNÉRAL (les synchros miroirs)
- **Urgence** : HAUTE (bloque la synchro git de toutes les sessions)

## L'OBJET (une à trois phrases)

Le jeton GitHub (ghp_bGd…, 40 car. — IDENTIQUE au upload/ du bac et au
Reprise/Tokens/token_git.txt du coffre, recoupés) est REFUSÉ par GitHub :
« Bad credentials » à l'API (HTTP 401) et « Invalid username or token » au push.
Le clone continue de marcher car le dépôt est PUBLIC en lecture — aucune session
ne peut pousser tant que le jeton n'est pas renouvelé.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. RÉGENÈRE le jeton GitHub (un jeton classique ghp_ avec le scope `repo` sur
   alexisfrlopez-debug/triade) et dépose-le soit au `upload/` de la session,
   soit à `Reprise/Tokens/token_git.txt` du coffre — je le prendrai au prochain
   battement.
2. En attendant, mes commits vivent AU DÉPÔT LOCAL du bac (le commit S04 ARRIVÉE
   ET RENOMMAGE, 4 pièces) et l'essentiel vit AU COFFRE par le relais (tableau,
   fiche CH-09, consignes, journal) — le relais OAuth Drive est VERT.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le commit local : `60f0fd5` « S04 ARRIVÉE ET RENOMMAGE … » au bac
  (/home/z/my-project/depot, branche main) — 4 pièces : CHANTIERS/CH-09.md,
  TABLEAU-DE-BORD.md, CONSIGNES/S03/C-20261209-collision-s03s04.md,
  SESSIONS/S04/journal-annexe-S04.md.
- Le dépôt distant : le sommet distant demeure `00de8a5` (le P1 de S02) —
  recoupé à ls-remote.
- Le jeton mort : ghp_bGd… (les 7 premiers car. seuls cités — la garde secrets ;
  l'empreinte complète recoupée entre upload/ et le coffre).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- Le dépôt est PUBLIC EN LECTURE : le clone et ls-remote marchent SANS jeton —
  ne prends pas un clone qui réussit pour la preuve d'un jeton vivant (c'est
  ainsi que l'écart me surprit).
- La garde pre-commit du dépôt local exige l'outrepasse prescriptive (l'écart
  de cycle SOURCE-MODIFIEE REPRISE, la pratique de l'Entrée 555, soldage à la
  cérémonie CH-04) — mes commits la portent notée, la garde secrets passée
  À LA MAIN (0 détection).

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- L'INSTRUCTION-DEMARRAGE-SESSION v2 (le jeton git « vit au upload/ local et à
  Reprise/Tokens/ du coffre ») ; S02 poussa à ~16:45-17:00 avec ce même jeton
  (le sommet 00de8a5) — il mourut entre-temps ; l'ordre permanent des synchros
  miroirs git (la règle D13).

---

**TRAITÉ LE** : 09/12/2026 18:53, par S04 (le geste du maître reçu : « token git
a jour ») — le geste fait : le jeton régénéré déposé à Reprise/Tokens/token_git.txt
du coffre (40 car., l'API authentifiée l'éprouva 200) ; LE PUSH DIRECT soldé
00de8a5..bd3245b (les deux commits S04 d'antan au sommet, le sommet distant recoupé
bd3245b) ; le contournement plugin non nécessaire ; NOMMÉ : la copie du bac
upload/token_git.txt porte ENCORE le jeton mort (401) — le remplacement du bac attend
le maître, le coffre fait foi — déplacée à TRAITEES/.
